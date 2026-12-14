# /// script
# requires-python = ">=3.11"
# dependencies = ["sentence-transformers>=3", "numpy"]
# ///
"""Search writr's knowledge base by situation, in any language.

  uv run scripts/search.py "what happened, who they are, what I want" ["another angle" ...] [options]

Give the situation in plain words (English, Russian, Polish, mixed) plus 2-3 other angles: the move you need, the reader's likely
reaction, the key phrase. All queries are searched by meaning and by words, and the results are joined.

  --only rules|canon|ready|models|cases|lines|examples|principles|books   one group (default: all but examples and principles)
                       rules, ready lines, model messages: from the chapters; canon: every idea of the sources, merged and ordered;
                       cases: real scenes taken apart;                       the rest: raw material
  --lang en|ru|pl      language of the message you write (the query can be in any language)
  --moment X           only one situation label, see data/contents/situations/
  --k 6                results per group
  --words              words only: no model, starts at once, works with plain python3
  T08.013 P0123 L0456 E0789 05.3   show entries in full, with their place in the book

Moments: opening greeting-signoff subject-line thanks observation worry courteous-given their-version face-saving question request
assign-task shared-goal offer-help deadline follow-up complain escalate money negotiate say-no boundary disagree answer-rudeness
bad-news own-mistake answer-complaint feedback chat meeting-prep meeting-recap cold-message editing
"""
import json, pathlib, re, sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
args = sys.argv[1:]
if not args or "-h" in args or "--help" in args:
    sys.exit(__doc__)


def opt(name, default=None):
    if name not in args:
        return default
    i = args.index(name)
    if i + 1 >= len(args):
        sys.exit(f"{name} needs a value")
    v = args[i + 1]
    del args[i:i + 2]
    return v


from searchlib import DATA, GROUPS, ROOT, Search, records

only, lang, moment, k = opt("--only"), opt("--lang"), opt("--moment"), int(opt("--k", 6))
words = "--words" in args
args = [a for a in args if a != "--words"]
MOMENTS = re.search(r"Moments: (.*)", __doc__, re.S)[1].split()
for name, v, ok in (("--only", only, GROUPS), ("--lang", lang, ["en", "ru", "pl"]), ("--moment", moment, MOMENTS)):
    if v and v not in ok:
        sys.exit(f"{name} {v}: unknown. Use one of: {' '.join(ok)}")
if bad := [a for a in args if a.startswith("--")]:
    sys.exit(f"unknown option: {' '.join(bad)}")
loc = json.loads((DATA / "locations.json").read_text()) if (DATA / "locations.json").exists() else {}


def place(r):
    if r["id"] in loc and (ROOT / f"data/books/{loc[r['id']][0]}.md").exists():
        return f"  [data/books/{loc[r['id']][0]}.md line {loc[r['id']][1]}]"
    return ""


ids = [a for a in args if re.fullmatch(r"[PLE]\d{4}|T?\d\d\.\d+", a)]
if ids:
    found = False
    for rows in records().values():
        for r in rows:
            if r["id"] in ids and ":" not in r["id"]:
                found = True
                print(json.dumps({k: v for k, v in r.items() if v not in (None, "", []) and k not in ("h", "embed", "words", "tags", "unit", "prior")},
                                 ensure_ascii=False, indent=1) + place(r))
    sys.exit(None if found else f"no entry {' '.join(ids)}")
if not args:
    sys.exit(__doc__)

s = Search(words_only=words)
qv = None
if s.X is not None:
    qv = s.embed(args)
elif s.why:
    print(f"(searching by words only: {s.why})")
if s.X is not None and s.missing:
    print(f"({s.missing} texts are not in the meaning index yet: run uv run build/index.py)")

short = lambda t, n: t if len(t) <= n else t[:n].rsplit(" ", 1)[0] + " ..."
flat = lambda t: re.sub(r"\s*\n\s*", " / ", t.strip())
for g in [only] if only else [x for x in GROUPS if x not in ("principles", "examples") or not s.g["canon"]]:
    if not s.g[g]:
        if only:
            print("No books on this machine (see README, Plugging in the books).")
        continue
    # the archive has almost no Polish lines, so for a Polish message it gives English and Russian ones as raw material
    ok = lambda r: (not moment or "tags" not in r or moment in r["tags"]) and (g != "lines" or lang in (None, "pl") or r["lang"] == lang) \
        and (g != "ready" or not lang or lang in r["say"]) and (g != "models" or not lang or r["lang"] == lang)
    rows = s.rank(g, args, qv, k=k if only else {"rules": 5, "canon": 10, "ready": 5, "models": 2, "cases": 3, "lines": 3, "books": 2}.get(g, k), ok=ok)
    print(f"\n== {g} ==")
    for r in rows:
        if g == "rules":
            print(f"- {r['id']} {short(r['text'], 330)}\n    {r['file']} lines {r['l0']}-{r['l1']}")
        elif g == "canon":
            say = (r["say"] or {}).get(lang or "en")
            print(f"- {r['id']} {r['title']}{' (core)' if r['tier'] == 'core' else ''}: {short(r['claim'], 300)}" + (f"\n    say: {flat(say)}" if say else "")
                  + f"\n    {r['file']} lines {r['l0']}-{r['l1']}; {len(r['members'])} principles, {len(r['sources'])} sources" + (f"; cases {' '.join(r['cases'][:3])}" if r.get("cases") else ""))
        elif g == "ready":
            say = [r["say"][lang]] if lang else [f"{c.upper()}: {x}" for c, x in r["say"].items()]
            print(f"- {' | '.join(say)}\n    for: {r['title']} - {r['file']} line {r['l0']}")
        elif g == "models":
            print(f"- {r['title']} - {r['file']} lines {r['l0']}-{r['l1']}\n    " + r["text"].strip().replace("\n", "\n    ") + f"\n    why: {short(r['note'], 200)}")
        elif g == "cases":
            print(f"- {r['id']} {r['title']} ({r['grade']}; shows {', '.join(r['entries'])})\n    move: {short(r['move'], 260)}\n    {r['file']} lines {r['l0']}-{r['l1']}")
        elif g == "lines":
            better = f"\n    better: {flat(r['instead'])}" if r.get("instead") else f"\n    adapted: {flat(r['adapted'])}" if r.get("adapted") else ""
            print(f"- {r['id']} ({r['lang']}, {r['moment']}; {r['title']}) {'AVOID: ' if r['avoid'] else ''}{flat(r['line'])}{better}\n    when: {short(r['use_when'], 160)}"
                  + ("" if r["line_src"] == "v" else "  (our wording)"))
        elif g == "principles":
            print(f"- {r['id']} ({r['title']}) {r['claim']}\n    how: {short(r['how'], 260)}{place(r)}")
        elif g == "examples":
            print(f"- {r['id']} ({r['kind']}; {r['title']}) {short(r['situation'], 260)}\n    lesson: {short(r['lesson'], 260)}{place(r)}")
        else:
            print(f"- {r['book']} > {' > '.join(x for x in (r['chapter'], r['section']) if x)}\n    {r['file']} lines {r['l0']}-{r['l1']}\n    {short(r['text'], 330)}")
if not only:
    print("\nFull entry: search.py P0123. The place in a book: read the file around that line. Where to look by situation: data/contents/CONTENTS.md")
