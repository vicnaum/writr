# /// script
# requires-python = ">=3.11"
# dependencies = ["sentence-transformers>=3", "numpy"]
# ///
"""Step 6 of the canon, input: entries of different topics that are close in meaning, and all remarks about disagreements.
Writes build/canon/work/reconcile/pairs.md and tensions.md. Usage: uv run build/canon/reconcile_input.py [closeness, default 0.8]"""
import json, pathlib, sys
import numpy as np

W = pathlib.Path(__file__).resolve().parent / "work"
ROOT = W.parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
from searchlib import load_model

C = json.loads((ROOT / "data/canon/canon.json").read_text(encoding="utf-8"))
thr = float(sys.argv[1]) if len(sys.argv) > 1 else 0.8
X = load_model().encode([f"{e['title']}. {e['claim']}" for e in C], batch_size=64, normalize_embeddings=True, show_progress_bar=False).astype(np.float32)
S = np.triu(X @ X.T, 1)
pairs = sorted(((float(S[i, j]), C[i], C[j]) for i, j in zip(*np.where(S >= thr))), key=lambda p: -p[0])
inner = [p for p in pairs if p[1]["topic"] == p[2]["topic"]]
out = W / "reconcile"
out.mkdir(exist_ok=True)
show = lambda e: f"{e['id']} [{e['tier']}, {len(e['members'])} principles, {len(e['sources'])} sources] {e['title']}: {e['claim']}"
(out / "pairs.md").write_text(f"# {len(pairs)} close pairs ({len(inner)} inside one topic)\n\n" + "\n\n".join(f"{s:.2f}\n- {show(a)}\n- {show(b)}" for s, a, b in pairs) + "\n", encoding="utf-8")
cid = json.loads((W / "cid.json").read_text())
f = ["# Remarks of the topic editors about other topics", ""]
for p in sorted((W / "final").glob("T??.json")):
    for x in json.loads(p.read_text(encoding="utf-8")).get("cross", []):
        f.append(f"- ({p.stem}) {', '.join(cid.get(t, t) for t in x.get('tids', []))}: {x['note']}")
f += ["", "# Entries in which sources differ", ""] + [f"- {e['id']} [{e['tier']}] {e['title']}: {e['tensions']}" for e in C if e["tensions"]]
(out / "tensions.md").write_text("\n".join(f) + "\n", encoding="utf-8")
print(len(C), "entries;", len(pairs), "close pairs,", len(inner), "inside one topic;", sum(bool(e["tensions"]) for e in C), "entries with tensions;", sum(len(x.split()) for x in f), "words of remarks")
