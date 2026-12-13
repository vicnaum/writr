"""Convert books-src/ to data/books/<slug>.md (local only, never in git).

PDFs: pdftotext without -layout, which keeps side notes apart from the main text; then line wraps are joined.
Everything else: calibre to epub if needed, then pandoc to markdown without images.
File names are in build/books.tsv; books that are missing or already converted are skipped.
Needs: pandoc, calibre, poppler (macOS: brew install pandoc poppler && brew install --cask calibre).
"""
import csv, pathlib, re, subprocess, sys, tempfile

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import pdf_columns

ROOT = pathlib.Path(__file__).resolve().parents[1]
OUT = ROOT / "data/books"
OUT.mkdir(parents=True, exist_ok=True)
LUA = ROOT / "build/noimg.lua"


def run(*cmd):
    return subprocess.run([str(c) for c in cmd], capture_output=True, text=True, check=True).stdout


def from_pdf(src):
    pages = run("pdftotext", src, "-").split("\f")
    out = []
    for n, page in enumerate(pages, 1):
        page = page.replace("­", "")
        page = re.sub(r"(\w)-\n(?=[a-zа-яё])", r"\1", page)          # words split across lines
        page = re.sub(r"(?<=[^\n.!?:;»”\"])\n(?=[a-zа-яё(«“])", " ", page)  # wrapped lines
        page = page.strip()
        if page:
            out.append(f"<!-- p{n} -->\n{page}")
    return "\n\n".join(out)


def from_ebook(src, tmp):
    epub = src
    if src.suffix != ".epub":
        epub = tmp / "book.epub"
        run("ebook-convert", src, epub)
    md = run("pandoc", epub, "-t", "gfm-raw_html", "--wrap=none", "--lua-filter", LUA)
    return re.sub(r"\n{3,}", "\n\n", md.replace("­", ""))


for b in csv.DictReader(open(ROOT / "build/books.tsv"), delimiter="\t"):
    dst, src = OUT / f"{b['slug']}.md", ROOT / "books-src" / b["file"]
    if not src.exists():
        print(f"{b['slug']:32} {'already converted' if dst.exists() else 'skipped, not in books-src/: ' + b['file']}")
        continue
    if not dst.exists():
        with tempfile.TemporaryDirectory() as t:
            if b["slug"] == "novye-pravila-perepiski":  # side-by-side examples
                body = pdf_columns.convert(src)
            elif src.suffix == ".pdf":
                body = from_pdf(src)
            else:
                body = from_ebook(src, pathlib.Path(t))
        dst.write_text(f"---\ntitle: \"{b['title']}\"\nauthor: \"{b['author']}\"\nyear: {b['year']}\nlang: {b['lang']}\n---\n\n{body}\n")
    t = dst.read_text()
    print(f"{b['slug']:32} {len(t.split()):7} words  {len(re.findall(r'^#+ ', t, re.M)):4} headings", flush=True)
