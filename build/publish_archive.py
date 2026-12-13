"""Make the public archive from the full one.

data/archive-full/ (private, in the books zip) -> data/archive/ (in git). Ids stay the same.
Public rules: quotes and lines up to 45 words; sample texts of examples only up to 30 words, longer ones become a note. The
situation, what happened and the lesson are our own words and stay.
"""
import collections, json, pathlib, re
ROOT = pathlib.Path(__file__).resolve().parents[1]
FULL, PUB = ROOT / "data/archive-full", ROOT / "data/archive"
PUB.mkdir(parents=True, exist_ok=True)
NOTE = "[long sample text: in the book layer]"
w = lambda s: len((s or "").split())
cut = collections.Counter()
verb = collections.Counter()
for name in ("principles", "phrasings", "examples"):
    out = []
    for l in open(FULL / f"{name}.jsonl", encoding="utf-8"):
        r = json.loads(l)
        r.pop("unit", None)
        limit = 30 if name == "examples" else 45
        for k in ("quote", "line", "instead", "before", "after"):
            if w(r.get(k)) > limit:
                r[k] = NOTE
                cut[f"{name}.{k}"] += 1
            elif r.get(k) and not (k == "line" and r.get("line_src") == "a") and not (k == "instead" and r.get("instead_src") == "a"):
                verb[r["title"]] += w(r[k])
        out.append(re.sub(r"[\w.+-]+@[\w-]+\.[\w.]+", "[email]", json.dumps(r, ensure_ascii=False)))
    (PUB / f"{name}.jsonl").write_text("\n".join(out) + "\n", encoding="utf-8")
print("shortened:", dict(cut))
print("most quoted:", verb.most_common(6))
