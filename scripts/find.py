#!/usr/bin/env python3
"""Search the writr archive: lines, principles and examples from the sources, and the books themselves if installed.

usage: find.py [--kind lines|principles|examples|books] [--moment M] [--lang en|ru|pl] [--n 12] [words ...]
       find.py P0123 L0456 E0789        show these items in full
Words are matched by their beginnings, best matches first. Give several words, also synonyms. Moments: greeting-signoff
subject-line opening thanks observation worry courteous-given their-version face-saving question request assign-task
shared-goal offer-help deadline follow-up complain escalate money negotiate say-no boundary disagree answer-rudeness
bad-news own-mistake answer-complaint feedback chat meeting-prep meeting-recap cold-message editing
Needs only Python 3. With the book layer (scripts/install_books.sh) it uses the full archive and adds a "books" group.
"""
import json, math, pathlib, re, sys
DATA = pathlib.Path(__file__).resolve().parents[1] / "data"
FULL = DATA / "archive-full"
ARCH = FULL if (FULL / "phrasings.jsonl").exists() else DATA / "archive"
FILES = {"principles": "principles", "lines": "phrasings", "examples": "examples"}
args = sys.argv[1:]
if not args or "--help" in args or "-h" in args:
    sys.exit(__doc__)


def opt(name, default=None):
    if name in args:
        i = args.index(name)
        v = args[i + 1]
        del args[i:i + 2]
        return v
    return default


kind, moment, lang, n = opt("--kind"), opt("--moment"), opt("--lang"), int(opt("--n", 12))
MOMENTS = set(re.search(r"Moments: (.*?)\nNeeds", __doc__, re.S)[1].split())
for name, v, ok in (("--kind", kind, {*FILES, "books"}), ("--moment", moment, MOMENTS), ("--lang", lang, {"en", "ru", "pl"})):
    if v and v not in ok:
        sys.exit(f"{name} {v}: unknown. Use one of: {' '.join(sorted(ok))}")
load = lambda k: [json.loads(l) for l in open(ARCH / f"{FILES[k]}.jsonl", encoding="utf-8")]
ids = [a for a in args if re.fullmatch(r"[PLE]\d{4}", a)]
if ids:
    for k in FILES:
        for r in load(k):
            if r["id"] in ids:
                print(json.dumps(r, ensure_ascii=False, indent=1))
    sys.exit()
if not (args or moment):
    sys.exit(__doc__)
words = [w.lower()[:max(4, len(w) - 2)] for w in " ".join(args).split() if len(w) > 2]


def rank(texts):
    """idf-weighted count of matched word beginnings -> [(score, index)], best first"""
    low = [" " + re.sub(r"\W+", " ", t.lower()) for t in texts]  # so that ' late' matches late, not template
    df = {w: sum(" " + w in t for t in low) for w in words}
    sc = [sum(math.log(1 + len(low) / df[w]) for w in words if df[w] and " " + w in t) for t in low]
    return sorted(((s, i) for i, s in enumerate(sc) if s or not words), key=lambda x: (-x[0], x[1]))[:n]


books = sorted((DATA / "books").glob("*.md")) if (DATA / "books").exists() else []
for k in ([kind] if kind else ["lines", "principles", "examples"] + (["books"] if books and words else [])):
    if k == "books":
        if not books:
            print("\nNo book layer on this machine (see README: Plugging in the books).")
            continue
        P = []
        for b in books:
            cur = []
            for para in re.split(r"\n\s*\n", b.read_text(encoding="utf-8")) + [""]:
                cur.append(para.strip())
                if sum(len(c) for c in cur) > 900 or not para:
                    P.append((b.stem, " ".join(c for c in cur if c)))
                    cur = []
        print(f"\n== books ({len(books)} books, {len(P)} passages) ==")
        for s, i in rank([p[1] for p in P])[:max(3, n // 3)]:
            print(f"- [{P[i][0]}] {P[i][1][:900]}")
        continue
    rows = [r for r in load(k) if (not moment or moment in (r.get("moments") or [r.get("moment")])) and (not lang or k != "lines" or r.get("lang") == lang)]
    print(f"\n== {k} ({len(rows)} in scope) ==" + ("  few Polish lines have a source: search in English or Russian too" if lang == "pl" and k == "lines" else ""))
    for s, i in rank([" ".join(str(r[f]) for f in ("line", "use_when", "adapted", "instead", "claim", "how", "term", "situation", "lesson", "what_happened", "before", "after") if r.get(f)) for r in rows]):
        r = rows[i]
        t = f"{r['id']} [{r['title']}] "
        if k == "lines":
            t += ("AVOID: " if r["avoid"] else "") + r["line"].replace("\n", " / ")
            t += f"  => {r['instead']}" if r.get("instead") else f"  => {r['adapted']}" if r.get("adapted") else ""
            t += "" if r["line_src"] == "v" else "  (ours)"
        elif k == "principles":
            t += f"{r['claim']} HOW: {r['how']}"
        else:
            t += f"{r['kind']}: {r['situation']} LESSON: {r['lesson']}"
        print("-", t[:600])
