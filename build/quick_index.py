"""Short lists to read whole, so that a writer can choose by eye, without the search. No model, no tokens. Run after build/contents.py.

data/contents/INDEX.md           one page: the contradictions, the sections of every topic with their core entries, the strongest cases
data/contents/topics/T08.md      one topic complete: every entry and every case in one line each
Usage: python3 build/quick_index.py
"""
import json, pathlib, re

ROOT = pathlib.Path(__file__).resolve().parents[1]
OUT = ROOT / "data/contents"
(OUT / "topics").mkdir(parents=True, exist_ok=True)
C = [e for e in json.loads((ROOT / "data/canon/canon.json").read_text(encoding="utf-8")) if not e.get("same_as")]
K = [c for c in json.loads((ROOT / "data/cases/cases.json").read_text(encoding="utf-8")) if c["grade"] != "C"]
R = re.findall(r"(?m)^## (R\d\d)\. (.+)$", (ROOT / "data/canon/RECONCILIATION.md").read_text(encoding="utf-8"))
names = {p.name[:3]: p.read_text(encoding="utf-8").split("\n")[0][6:] for p in sorted((ROOT / "data/canon").glob("T??-*.md"))}


def first(text, n):
    """The first sentence, cut at a word if it is long."""
    s = re.split(r"(?<=[.!?])\s", text.strip())[0]
    return s if len(s.split()) <= n else " ".join(s.split()[:n]) + " ..."


f = ["# Index: read it whole, then choose", "",
     "Everything important on one page. Mark what fits the matter at hand, then open it: `python3 scripts/search.py T08.013 E0493` (several ids at once).",
     "The complete list of one topic, with the less central entries and all its cases: `data/contents/topics/T08.md`.", "",
     "## When good advice collides", "", "`data/canon/RECONCILIATION.md`: " + "; ".join(f"{i} {t}" for i, t in R), ""]
for t, name in names.items():
    es, ks = [e for e in C if e["topic"] == t], [c for c in K if c["entries"][0][:3] == t]
    f += [f"## {t} {name} ({len(es)} entries, {len(ks)} cases)", ""]
    g = [f"# {t} {name}: all entries and cases", "", "Core entries are bold. Open: `python3 scripts/search.py T08.013 E0493`.", ""]
    for s in dict.fromkeys(e["section"] for e in es):
        xs = [e for e in es if e["section"] == s]
        core = [e for e in xs if e["tier"] == "core"]
        if len(core) < 3:  # never leave a section nearly empty: add the best supported standard entries
            core = core + sorted((e for e in xs if e["tier"] == "standard"), key=lambda e: -len(e["sources"]))[:3 - len(core)]
        f.append(f"- *{s}* ({len(xs)}): " + "; ".join(f"{e['id']} {e['title']}" for e in core))
        g += [f"## {s}", ""] + [f"- {'**' if e['tier'] == 'core' else ''}{e['id']} {e['title']}{'**' if e['tier'] == 'core' else ''}" + (f" (cases {', '.join(e['cases'][:2])})" if e["cases"] else "") for e in xs] + [""]
    strong = [c for c in ks if c["grade"] == "A"]
    f += [f"- Cases: " + "; ".join(f"{c['id']} {c['title']}" for c in strong), ""]
    g += ["## Cases", ""] + [f"- {c['id']} {c['title']} ({c['grade']}, {c['entries'][0]}): {first(c['move'], 24)}" for c in sorted(ks, key=lambda c: (c["grade"], c["entries"][0]))]
    (OUT / f"topics/{t}.md").write_text("\n".join(g) + "\n", encoding="utf-8")
(OUT / "INDEX.md").write_text("\n".join(f) + "\n", encoding="utf-8")
size = lambda p: len(p.read_text(encoding="utf-8"))
print(f"INDEX.md {size(OUT / 'INDEX.md')} characters, about {size(OUT / 'INDEX.md') // 4} tokens; topic lists " +
      ", ".join(f"{p.stem} {size(p) // 4}" for p in sorted((OUT / "topics").glob("*.md"))) + " tokens")
