"""Check chapters: ids exist, lines with an id really are the author's wording, length, headings, dashes.
usage: check_chapter.py [NN-name ...]"""
import json, pathlib, re, sys
ROOT = pathlib.Path(__file__).resolve().parents[1]
SRC = "data/archive-full" if (ROOT / "data/archive-full/phrasings.jsonl").exists() else "data/archive"
A = {}
for k in ("principles", "phrasings", "examples"):
    for l in open(ROOT / f"{SRC}/{k}.jsonl"):
        r = json.loads(l)
        A[r["id"]] = r
sq = lambda s: re.sub(r"\W+", " ", (s or "").lower().replace("ё", "е").replace("­", "")).strip()
HEADS = ["## Rules", "## Lines", "## Avoid", "## Worked messages", "## Check before sending"]
bad = 0
for name in sys.argv[1:] or sorted(p.stem for p in (ROOT / "chapters").glob("*.md")):
    t = (ROOT / f"chapters/{name}.md").read_text()
    errs = [f"missing heading {h}" for h in HEADS if h not in t]
    n = len(t.split())
    if not 1500 <= n <= 3300:
        errs.append(f"{n} words (aim 1,800-2,800)")
    errs += [f"long dash: {m[0]!r}" for m in re.finditer(r".{0,20}[–—].{0,20}", t)]
    errs += [f"unknown id {i}" for i in set(re.findall(r"\b[PLE]\d{4}\b", t)) if i not in A]
    used = 0
    for row in t.split("\n"):
        for cell in (row.split("|") if row.startswith("|") else [row]):
            for m in re.finditer(r"(.*?)\[(L\d{4})\]", cell):
                r = A.get(m[2])
                if not r:
                    continue
                used += 1
                ok = [r["line"]] if r["line_src"] == "v" else []
                if r.get("instead") and r.get("instead_src") == "v":
                    ok.append(r["instead"])
                if not ok:
                    errs.append(f"{m[2]} is our wording (a), remove the id")
                    continue
                bits = [sq(b) for b in re.split(r"\[[^\]]*\]|\.\.\.", m[1])]
                miss = [b for b in bits if b and not any(b in sq(re.sub(r"\[[^\]]*\]", " ", o)) or b in sq(o) for o in ok)]
                if miss:
                    errs.append(f"{m[2]} not verbatim: {miss[0][:70]!r} vs {ok[0][:90]!r}")
    bad += len(errs)
    print(f"{name}: {n} words, {len(set(re.findall(r'P[0-9]{4}', t)))} principles cited, {used} author lines, {len(errs)} problems")
    for e in errs[:25]:
        print("   -", e)
sys.exit(bool(bad))
