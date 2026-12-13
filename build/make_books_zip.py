"""Pack the private book layer: writr-books.zip in the repo folder (git-ignored, never publish it).

Contents: books/*.md (converted books, other texts, transcripts per channel) and archive-full/*.jsonl.
Install elsewhere with: bash scripts/install_books.sh writr-books.zip
"""
import pathlib, zipfile
ROOT = pathlib.Path(__file__).resolve().parents[1]
OUT = ROOT / "writr-books.zip"
n = 0
with zipfile.ZipFile(OUT, "w", zipfile.ZIP_DEFLATED) as z:
    for p in sorted((ROOT / "data/books").glob("*.md")) + sorted((ROOT / "data/texts").glob("*.md")):
        z.write(p, f"writr-books/books/{p.name}")
        n += 1
    for ch in sorted(p for p in (ROOT / "sources/youtube").iterdir() if p.is_dir()):
        texts = [t.read_text() for t in sorted(ch.glob("*.txt"))]
        if texts:
            z.writestr(f"writr-books/books/yt-{ch.name}.md", "\n\n".join(texts))
            n += 1
    for p in sorted((ROOT / "data/archive-full").glob("*.jsonl")):
        z.write(p, f"writr-books/archive-full/{p.name}")
print(f"{OUT}: {n} texts, {OUT.stat().st_size / 1e6:.1f} MB")
