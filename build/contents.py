"""The "where to look" map, made from the archive, the chapters and the places found by build/locate.py. No model, no tokens.

data/contents/CONTENTS.md           start here: situations, books, how to read them
data/contents/situations/<label>.md for one situation: rules, book chapters with line ranges, examples, lines in EN / RU / PL
data/contents/books/<text>.md       for one book: chapters with line ranges, what each is good for, its main principles
Run after build/locate.py; needs the book layer. The result is in git, so the map also shows what exists where there are no books.
Usage: python3 build/contents.py
"""
import bisect, collections, json, math, pathlib, re, sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "build"), str(ROOT / "scripts")]
from book_map import chapters, load
from searchlib import jsonl, rules

NAMES = {
    "opening": "first line of a message", "greeting-signoff": "greeting and sign-off", "subject-line": "subject line", "thanks": "thanking",
    "observation": "stating a fact without blame", "worry": "saying that something worries you", "courteous-given": "stating an expectation as a given",
    "their-version": "asking for their side", "face-saving": "giving them a way out", "question": "asking so that they answer",
    "request": "asking for something", "assign-task": "giving a task", "shared-goal": "naming the common goal", "offer-help": "offering help",
    "deadline": "setting a date", "follow-up": "reminder, silence, skipped points", "complain": "complaining", "escalate": "going one step up",
    "money": "invoices, prices, refunds", "negotiate": "negotiating", "say-no": "refusing", "boundary": "setting a limit", "disagree": "disagreeing",
    "answer-rudeness": "answering rudeness or pressure", "bad-news": "giving bad news", "own-mistake": "own mistake, apology",
    "answer-complaint": "answering a complaint", "feedback": "feedback and praise", "chat": "Slack and other chats", "meeting-prep": "preparing a meeting",
    "meeting-recap": "recap after a call", "cold-message": "writing to strangers", "editing": "cutting and clearing a text"}
OUT = ROOT / "data/contents"
arch = {k: jsonl(ROOT / f"data/archive/{k}.jsonl") for k in ("principles", "phrasings", "examples")}
loc = json.loads((ROOT / "data/locations.json").read_text())
tags = lambda r: r.get("moments") or ([r["moment"]] if r.get("moment") else [])
flat = lambda t: re.sub(r"\s*\n\s*", " / ", (t or "").strip())
short = lambda t, n: t if len(t) <= n else t[:n].rsplit(" ", 1)[0] + " ..."
RULES = rules()
cj = ROOT / "data/canon/canon.json"
CANON = [e for e in json.loads(cj.read_text(encoding="utf-8")) if not e.get("same_as")] if cj.exists() else []
kj = ROOT / "data/cases/cases.json"
CASES = [c for c in json.loads(kj.read_text(encoding="utf-8")) if c["grade"] != "C"] if kj.exists() else []
TIER = {"core": 0, "standard": 1, "niche": 2}
cited = collections.Counter(i for r in RULES for i in r["cites"])

# every located entry -> its chapter
books = {}
for p in sorted((ROOT / "data/books").glob("*.md")):
    ch = [c for c in chapters(p) if c["title"] or len(chapters(p)) == 1]
    meta = load(p)[1]
    books[p.stem] = {"title": meta.get("title") or p.stem, "author": meta.get("author", ""), "ch": ch, "starts": [c["l0"] for c in ch]}
    for c in ch:
        c.update(p=[], l=[], e=[], tags=collections.Counter())
for kind, key in (("principles", "p"), ("phrasings", "l"), ("examples", "e")):
    for r in arch[kind]:
        if r["id"] not in loc or loc[r["id"]][0] not in books:
            continue
        b, n = books[loc[r["id"]][0]], loc[r["id"]][1]
        i = bisect.bisect_right(b["starts"], n) - 1
        if i >= 0 and b["ch"][i]["l1"] >= n:
            b["ch"][i][key].append(r)
            for t in tags(r):
                b["ch"][i]["tags"][t] += 1 if key == "l" else 1.5
total = collections.Counter()
for b in books.values():
    for c in b["ch"]:
        total.update(c["tags"])
grand = sum(total.values())

(OUT / "situations").mkdir(parents=True, exist_ok=True)
(OUT / "books").mkdir(parents=True, exist_ok=True)


def spot(stem, c):
    return f"`data/books/{stem}.md` lines {c['l0']}-{c['l1']}"


def good_for(c, n=4):
    """Labels that are more frequent in this chapter than in the whole library."""
    s = sum(c["tags"].values())
    lift = {t: x * math.log((x / s) / (total[t] / grand) + 1) for t, x in c["tags"].items() if x >= 2}
    return sorted(lift, key=lambda t: -lift[t])[:n]


sit_rows = []
for t, name in NAMES.items():
    P = sorted((r for r in arch["principles"] if t in tags(r)), key=lambda r: (-cited[r["id"]], tags(r).index(t), r["evidence"] != "research", r["id"]))
    E = sorted((r for r in arch["examples"] if t in tags(r)), key=lambda r: (-cited[r["id"]], tags(r).index(t), r["kind"] != "before-after", r["id"]))
    L = [r for r in arch["phrasings"] if r["moment"] == t]
    ids = {r["id"] for r in P} | {r["id"] for r in E} | {r["id"] for r in L}
    R = sorted(((sum(i in ids for i in r["cites"]) / max(3, len(r["cites"])), r) for r in RULES), key=lambda x: -x[0])
    R = [r for s, r in R if s >= 0.5][:9]
    C = []
    for stem, b in books.items():
        for c in b["ch"]:
            x = c["tags"][t]
            if x >= 3:
                C.append((x * math.log(1 + (x / sum(c["tags"].values())) / (total[t] / grand)), stem, b, c))
    C.sort(key=lambda x: -x[0])
    per, top = collections.Counter(), []
    for x in C:  # at most three chapters of one book, so that one long book does not take the whole list
        if per[x[1]] < 3:
            per[x[1]] += 1
            top.append(x)
    f = [f"# {t}: {name}", "", f"{len(P)} principles, {len(L)} lines, {len(E)} examples. Full entry: `python3 scripts/search.py P0123`. "
         f"More: `uv run scripts/search.py \"the situation\" --moment {t}`", ""]
    f += ["## Rules (read these first)", ""] + [f"- **{r['id']}** {short(re.sub(r'^[0-9]+[.] ', '', r['text']), 170)} - `{r['file']}` lines {r['l0']}-{r['l1']}" for r in R] + [""]
    K = sorted((e for e in CANON if t in e["moments"]), key=lambda e: (TIER[e["tier"]], e["moments"].index(t), -len(e["members"])))
    core = [e for e in K if e["moments"].index(t) < 2]
    f += [f"## Canon ({len(K)} entries touch this situation; the most important)", ""]
    f += [f"- **{e['id']}** {e['title']}{' (core)' if e['tier'] == 'core' else ''}: {short(e['claim'], 190)}" for e in core[:24]] + [""]
    own = {e["id"] for e in core}
    X = sorted((c for c in CASES if any(i in own for i in c["entries"])), key=lambda c: (c["grade"], min(k for k, i in enumerate(c["entries"]) if i in own)))
    if X:
        f += ["## Cases", ""] + [f"- {c['id']} {c['title']} ({c['grade']}): {short(c['move'], 170)} - `{c['file']}` lines {c['l0']}-{c['l1']}" for c in X[:12]] + [""]
    f += ["## Where in the books", ""]
    for _, stem, b, c in top[:12]:
        mine = [r for r in c["p"] if t in tags(r)]
        f.append(f"- *{b['title']}*, {c['title'] or 'whole text'}: {spot(stem, c)}" + (f"\n  - {short(mine[0]['claim'], 170)} ({mine[0]['id']}, line {loc[mine[0]['id']][1]})" if mine else ""))
    f += ["", "## Short examples", ""] + [f"- {r['id']} ({r['kind']}; {r['title']}) {short(r['situation'], 170)} Lesson: {short(r['lesson'], 170)}" for r in E[:14]]
    if not K:
        f += ["", "## Principles", ""] + [f"- {r['id']} ({r['title']}) {r['claim']}" for r in P[:30]]
    f += ["", "## Lines"]
    for lang, label in (("en", "English"), ("ru", "Russian"), ("pl", "Polish")):
        X = sorted((r for r in L if r["lang"] == lang and not r["line"].startswith("[long")), key=lambda r: (r["avoid"], -cited[r["id"]], r["line_src"] != "v", len(r["line"])))
        good, bad = [r for r in X if not r["avoid"]], [r for r in X if r["avoid"] and r.get("instead")]
        if X:
            f += ["", f"### {label} ({len(X)})", ""] + [f"- {r['id']} {flat(r['line'])}" + (f" ({short(r['use_when'], 80)})" if r.get("use_when") else "") for r in good[:14]]
            f += [f"- {r['id']} AVOID: {flat(r['line'])} => {flat(r['instead'])}" for r in bad[:6]]
    (OUT / f"situations/{t}.md").write_text("\n".join(f) + "\n", encoding="utf-8")
    best = "; ".join(f"*{b['title']}* ({short(c['title'], 45)})" for _, stem, b, c in top[:3])
    sit_rows.append(f"| [{t}](situations/{t}.md) | {name} | {', '.join(sorted({r['id'][:2] for r in R[:5]})) or '-'} | {best} |")

book_rows = []
for stem, b in books.items():
    n = sum(len(c["p"]) + len(c["l"]) + len(c["e"]) for c in b["ch"])
    if not n:
        continue
    f = [f"# {b['title']}", "", f"{b['author']}. `data/books/{stem}.md`, {n} entries in the archive come from here.", ""]
    for c in b["ch"]:
        k = len(c["p"]) + len(c["l"]) + len(c["e"])
        f.append(f"- **{c['title'] or 'Whole text'}** lines {c['l0']}-{c['l1']}" + (f" - good for: {', '.join(good_for(c))} ({k} entries)" if k and good_for(c) else ""))
        for r in sorted(c["p"], key=lambda r: (-cited[r["id"]], r["evidence"] != "research"))[:3]:
            f.append(f"  - line {loc[r['id']][1]}: {short(r['claim'], 150)} ({r['id']})")
    (OUT / f"books/{stem}.md").write_text("\n".join(f) + "\n", encoding="utf-8")
    whole = {"tags": sum((c["tags"] for c in b["ch"]), collections.Counter())}
    book_rows.append(f"| [{b['title']}](books/{stem}.md) | {b['author']} | {len(b['ch'])} | {n} | {', '.join(good_for(whole, 5))} |")

(OUT / "CONTENTS.md").write_text("\n".join([
    "# Where to look", "",
    "Made by `build/contents.py`. Two ways in: by **situation** (what you're writing) or by **book**. Every situation page lists the rules, the exact",
    "book chapters with line numbers, examples and ready lines. Search (`scripts/search.py`) finds things by meaning; this map shows what there is.", "",
    "Line numbers point into `data/books/`, the private book layer. Without it the pages still show rules, principles, examples and lines.", "",
    "## By topic: the canon", "", "| Topic | Entries | Core | File | Cases |", "|---|---|---|---|---|",
    *[f"| {p.stem[:3]} {p.read_text(encoding='utf-8').splitlines()[0][6:]} | {sum(e['topic'] == p.stem[:3] for e in CANON)} | {sum(e['topic'] == p.stem[:3] and e['tier'] == 'core' for e in CANON)} "
      f"| `data/canon/{p.name}` | " + (f"`data/cases/{p.stem[:3]}.md` |" if (ROOT / f"data/cases/{p.stem[:3]}.md").exists() else "- |") for p in sorted((ROOT / "data/canon").glob("T??-*.md"))], "",
    "Contradictions between the authors and how to choose: `data/canon/RECONCILIATION.md`.", "",
    "## By situation", "", "| Label | What it is | Chapters | Best book chapters |", "|---|---|---|---|", *sit_rows, "",
    "## By book", "", "| Text | Author | Chapters | Entries | Good for |", "|---|---|---|---|---|", *book_rows]) + "\n", encoding="utf-8")
placed = sum(len(c["p"]) + len(c["l"]) + len(c["e"]) for b in books.values() for c in b["ch"])
print(f"{len(NAMES)} situations, {len(book_rows)} texts, {placed} of {len(loc)} located entries sit in a chapter")
