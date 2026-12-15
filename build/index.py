# /// script
# requires-python = ">=3.11"
# dependencies = ["sentence-transformers>=3", "numpy"]
# ///
"""Build or update the meaning index: data/index/vectors.npy (float16) + keys.json (hash of each embedded text).

Only new or changed texts are embedded. Vectors are reused from the index itself and from data/index/import/*/, where
scripts/fetch_index.sh puts the GitHub release (public texts) and scripts/install_books.sh the books zip (everything). Imports are
merged, never copied over each other, so the order of setup and books doesn't matter; after the merge they are removed.
Usage: uv run build/index.py           update
       uv run build/index.py --pack    write .scratch/index-core.tar.gz for the GitHub release: vectors of the public texts only, no books
"""
import json, pathlib, shutil, sys, tarfile, time
import numpy as np

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from searchlib import INDEX, MODEL, load_model, records


def vectors(d):
    """{hash: vector} of an index folder; empty if it is missing or was made by another model."""
    if not (d / "vectors.npy").exists():
        return {}
    meta = json.loads((d / "meta.json").read_text()) if (d / "meta.json").exists() else {}
    if meta.get("model", MODEL) != MODEL:
        print(f"skipping {d}: made by {meta['model']}, not {MODEL}")
        return {}
    v = np.load(d / "vectors.npy")  # allow_pickle stays False: a downloaded file can't run code
    return dict(zip(json.loads((d / "keys.json").read_text()), v))


def write(d, have, keys):
    d.mkdir(parents=True, exist_ok=True)
    np.save(d / "vectors.tmp.npy", np.stack([have[h] for h in keys]).astype(np.float16))
    (d / "vectors.tmp.npy").replace(d / "vectors.npy")
    (d / "keys.json").write_text(json.dumps(keys))
    (d / "meta.json").write_text(json.dumps({"model": MODEL}))


if sys.argv[1:] == ["--pack"]:
    have = vectors(INDEX)
    keys = list(dict.fromkeys(h for rows in records(public=True).values() for r in rows for h in r["h"]))
    lack = [h for h in keys if h not in have]
    if lack:
        sys.exit(f"{len(lack)} public texts have no vector yet: run uv run build/index.py first")
    out = ROOT / ".scratch/index-core"
    write(out, have, keys)
    with tarfile.open(ROOT / ".scratch/index-core.tar.gz", "w:gz") as t:
        for name in ("vectors.npy", "keys.json", "meta.json"):
            t.add(out / name, name)
    shutil.rmtree(out)
    rel = next(l.split("=")[1].split()[0] for l in (ROOT / "scripts/fetch_index.sh").read_text().splitlines() if l.startswith("REL="))
    print(f".scratch/index-core.tar.gz: {len(keys)} vectors. Publish (a new tag: also set REL= in scripts/fetch_index.sh):\n"
          f"  gh release create {rel} .scratch/index-core.tar.gz --title 'Meaning index ({MODEL}, public texts)' --notes-file build/RELEASE-INDEX.md\n"
          f"  or replace the file of the current one: gh release upload {rel} .scratch/index-core.tar.gz --clobber")
    sys.exit()

g = records()
need = {h: x for rows in g.values() for r in rows for h, x in zip(r["h"], (r["embed"], *r.get("when", [])))}
imports = sorted(p for p in (INDEX / "import").glob("*") if p.is_dir())
have = {}
for d in [INDEX, *imports]:
    have.update((h, v) for h, v in vectors(d).items() if h in need and h not in have)
todo = sorted((h for h in need if h not in have), key=lambda h: len(need[h]))
print({k: len(v) for k, v in g.items()}, f"- {len(have)} vectors reused, {len(todo)} to make", flush=True)


def save():
    write(INDEX, have, list(have))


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
for d in imports:
    shutil.rmtree(d)
print("index ready:", len(have), "vectors")
