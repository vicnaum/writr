"""Put the other texts and the video transcripts next to the books, in the layout that the private zip has.

data/texts/*.md -> data/books/, sources/youtube/<channel>/*.txt -> data/books/yt-<channel>.md (one file per channel).
Usage: python3 build/collect_texts.py [folder with youtube transcripts]
"""
import pathlib, shutil, sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
SRC = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "sources/youtube"
OUT = ROOT / "data/books"
for p in sorted((ROOT / "data/texts").glob("*.md")):
    shutil.copyfile(p, OUT / p.name)
for ch in sorted(p for p in SRC.iterdir() if p.is_dir()):
    texts = [t.read_text(encoding="utf-8") for t in sorted(ch.glob("*.txt"))]
    if texts:
        (OUT / f"yt-{ch.name}.md").write_text("\n\n".join(texts), encoding="utf-8")
print(len(list(OUT.glob("*.md"))), "texts in data/books")
