"""Pack the private book layer: writr-books.zip in the repo folder (git-ignored, never publish it).

Contents: books/*.md (converted books, other texts, transcripts per channel), archive-full/*.jsonl, and the finished meaning index,
so that the other machine doesn't have to compute it. Run build/collect_texts.py and build/index.py first.
Install elsewhere with: bash scripts/install_books.sh writr-books.zip
"""
import pathlib, zipfile
ROOT = pathlib.Path(__file__).resolve().parents[1]
OUT = ROOT / "writr-books.zip"
n = 0
with zipfile.ZipFile(OUT, "w", zipfile.ZIP_DEFLATED) as z:
    for p in sorted((ROOT / "data/books").glob("*.md")):
        z.write(p, f"writr-books/books/{p.name}")
        n += 1
    for p in sorted((ROOT / "data/archive-full").glob("*.jsonl")):
        z.write(p, f"writr-books/archive-full/{p.name}")
    for name in ("vectors.npy", "keys.json"):
        z.write(ROOT / "data/index" / name, f"writr-books/index/{name}")
print(f"{OUT}: {n} texts, {OUT.stat().st_size / 1e6:.1f} MB")
