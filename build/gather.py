"""Merge step 1: put all extracted items into one archive with ids, mark what is verbatim, and write one input file per chapter.

Outputs (git-ignored, the source text belongs to its authors):
  data/archive-full/{principles,phrasings,examples}.jsonl   ids P0001.., L0001.., E0001..
  build/chapters/in/<NN-name>.md                       everything tagged for that chapter (by first moment), compact
`src` on a line: "v" = the wording is in the source text, "a" = written by the reading agent (never credit it to the author).
usage: gather.py
"""
import collections, json, pathlib, re


def norm(s):
    s = re.sub(r"\]\([^)]*\)", "]", s or "")
    return s.replace("\u00ad", "").replace("\u2026", "...").lower()


ROOT = pathlib.Path(__file__).resolve().parents[1]
CH = {
    "01-opening": "greeting-signoff subject-line opening thanks",
    "02-facts-and-expectations": "observation worry courteous-given their-version face-saving",
    "03-questions": "question",
    "04-requests": "request assign-task shared-goal offer-help",
    "05-deadlines-followups": "deadline follow-up",
    "06-complaints-escalation": "complain escalate",
    "07-money-negotiation": "money negotiate",
    "08-no-and-boundaries": "say-no boundary disagree answer-rudeness",
    "09-bad-news-own-mistakes": "bad-news own-mistake answer-complaint",
    "10-feedback": "feedback",
    "11-chat-and-meetings": "chat meeting-prep meeting-recap",
    "12-first-contact": "cold-message",
    "13-editing": "editing",
}
OF = {m: c for c, ms in CH.items() for m in ms.split()}
squash = lambda s: re.sub(r"\W+", " ", norm(s)).strip()
P, L, E = [], [], []
for f in sorted((ROOT / "build/extract").glob("*.json")):
    d = json.loads(f.read_text())
    u = ROOT / f"build/units/{f.stem}.md"
    raw = u.read_text()
    text = " " + squash(raw) + " "
    head = re.search(r"unit \S+ \| (.*?) \| (.*?) \|", raw[:400])
    src = d.get("source") or {}
    title, author = (head[1], head[2]) if head else (src.get("title"), src.get("author"))
    base = {"unit": f.stem, "title": title, "author": author}
    pic = f.stem.startswith("pic-")

    def has(s):
        """Verbatim? Parts between [placeholders] and ... are checked one by one."""
        bits = [squash(b) for b in re.split(r"\[[^\]]*\]|\.\.\.|\u2026", s or "")]
        bits = [b for b in bits if b]
        return bool(bits) and (pic or all(b in text for b in bits))
    for p in d["principles"]:
        P.append({**p, **base})
    for q in d["phrasings"]:
        q["line_src"] = "v" if has(q["line"]) else "a"
        if q.get("instead"):
            q["instead_src"] = "v" if not (q.get("why") or "").lower().startswith("ours") and has(q["instead"]) else "a"
        L.append({**q, **base})
    for e in d["examples"]:
        E.append({**e, **base})
out = ROOT / "data/archive-full"
out.mkdir(parents=True, exist_ok=True)
for name, k, rows in (("principles", "P", P), ("phrasings", "L", L), ("examples", "E", E)):
    for i, r in enumerate(rows, 1):
        r["id"] = f"{k}{i:04d}"
        ms = r.get("moments") or [r.get("moment")]
        r["chapter"] = next((OF[m] for m in ms if m in OF), "13-editing")
    (out / f"{name}.jsonl").write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows))

ind = ROOT / "build/chapters/in"
ind.mkdir(parents=True, exist_ok=True)
(ROOT / "build/chapters/out").mkdir(exist_ok=True)
short = lambda s, n: (s or "").replace("\n", " / ")[:n]
for c in CH:
    o = [f"# Input for chapter {c}\n\n## Principles"]
    for r in sorted((r for r in P if r["chapter"] == c), key=lambda r: ((r.get("moments") or [""])[0], r["title"] or "")):
        o.append(f"- {r['id']} [{r['title']} | {r['evidence']} | {r['layer']} | {(r['moments'] or [''])[0]}] {r['claim']} HOW: {short(r['how'], 260)}"
                 + (f" LIMITS: {short(r['limits'], 200)}" if r.get("limits") else "") + (f" CONFLICT: {short(r['conflicts_with_style'], 160)}" if r.get("conflicts_with_style") else ""))
    o.append("\n## Lines  (v = author's wording, a = our reading agent's wording)")
    for r in sorted((r for r in L if r["chapter"] == c), key=lambda r: (r["moment"], r["lang"], r["title"] or "")):
        s = f"- {r['id']} [{r['title']} | {r['moment']} | {r['lang']} | rung {r.get('rung')}] {'AVOID ' if r['avoid'] else ''}({r['line_src']}) {short(r['line'], 300)}"
        if r.get("instead"):
            s += f" => INSTEAD ({r['instead_src']}) {short(r['instead'], 300)}"
        if r.get("adapted"):
            s += f" => WRITTEN (a) {short(r['adapted'], 300)}"
        o.append(s + f" | when: {short(r['use_when'], 120)}")
    o.append("\n## Examples")
    for r in (r for r in E if r["chapter"] == c):
        o.append(f"- {r['id']} [{r['title']} | {r['kind']}] {short(r['situation'], 300)}" + (f"\n  BEFORE: {short(r['before'], 700)}" if r.get("before") else "")
                 + (f"\n  AFTER: {short(r['after'], 900)}" if r.get("after") else "") + (f"\n  HAPPENED: {short(r['what_happened'], 300)}" if r.get("what_happened") else "")
                 + f"\n  LESSON: {short(r['lesson'], 250)}")
    t = "\n".join(o)
    (ind / f"{c}.md").write_text(t + "\n")
    n = lambda R: sum(r["chapter"] == c for r in R)
    print(f"{c:28} P {n(P):4} L {n(L):4} E {n(E):4}  {len(t.split()):6} words")
print("total", len(P), len(L), len(E), "| lines verbatim", collections.Counter(r["line_src"] for r in L),
      "| instead", collections.Counter(r.get("instead_src") for r in L))
