# /// script
# requires-python = ">=3.11"
# dependencies = ["sentence-transformers>=3", "numpy"]
# ///
"""Build or update the meaning index: data/index/vectors.npy (float16) + keys.json (hash of each embedded text).

Only new or changed texts are embedded, so a rerun is quick, and vectors that came with the books zip are reused.
Usage: uv run build/index.py
"""
import json, pathlib, sys, time
import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "scripts"))
from searchlib import INDEX, load_model, records

g = records()
need = {h: x for rows in g.values() for r in rows for h, x in zip(r["h"], (r["embed"], *r.get("when", [])))}
have = {}
if (INDEX / "vectors.npy").exists():
    old = np.load(INDEX / "vectors.npy")
    have = {h: old[i] for i, h in enumerate(json.loads((INDEX / "keys.json").read_text())) if h in need}
todo = sorted((h for h in need if h not in have), key=lambda h: len(need[h]))
print({k: len(v) for k, v in g.items()}, f"- {len(have)} vectors reused, {len(todo)} to make", flush=True)


def save():
    INDEX.mkdir(parents=True, exist_ok=True)
    keys = list(have)
    np.save(INDEX / "vectors.tmp.npy", np.stack([have[h] for h in keys]).astype(np.float16))
    (INDEX / "vectors.tmp.npy").replace(INDEX / "vectors.npy")
    (INDEX / "keys.json").write_text(json.dumps(keys))


if todo:
    model, t0 = load_model(), time.time()
    for j in range(0, len(todo), 512):
        part = todo[j:j + 512]
        V = model.encode([need[h] for h in part], batch_size=32, normalize_embeddings=True, show_progress_bar=False)
        have.update(zip(part, V))
        save()
        print(f"{j + len(part)}/{len(todo)}  {time.time() - t0:.0f}s", flush=True)
else:
    save()
print("index ready:", len(have), "vectors")
