"""Re-split the books whose chapter titles make_units.py did not recognise (units of 30-120k words).

Keeps only the body (line ranges below, back matter such as references and index cut) and splits it at paragraph
breaks into even units, preferring a chapter start when one is near. Overwrites build/units/<slug>--NN.md.
usage: resplit_big.py [--write]
"""
import csv, pathlib, re, sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
# slug: (list of (first line, last line) to keep, 1-based inclusive; None = end of file), chapter-start pattern
BOOKS = {
    "pre-suasion": ([(80, 1688)], r"^(\[?Chapter \d+|PART \d|\[?\**\d+\**\]?$)"),
    "talking-from-9-to-5": ([(111, 2482), (4589, 4636)], r"^\[(Chapter|Afterword)"),
    "zhivoy-kak-zhizn": ([(91, 5265)], r"^Глава "),
    "slovo-zhivoe-i-mertvoe": ([(1, None)], r"^#{1,4} "),
    "sense-of-style": ([(1, 2756)], r"^#{1,3} "),
}
meta = {b["slug"]: b for b in csv.DictReader(open(ROOT / "build/books.tsv"), delimiter="\t")}
n = lambda s: len(s.split())

for slug, (ranges, pat) in BOOKS.items():
    lines = (ROOT / f"data/books/{slug}.md").read_text().split("\n")
    body = []
    for a, b in ranges:
        body += lines[a - 1:b]
    paras = [p for p in re.split(r"\n\s*\n", "\n".join(body)) if p.strip()]
    total = sum(map(n, paras))
    m = meta[slug]
    limit = 11000 if m["lang"] == "ru" else 16000
    target = total / -(-total // limit)
    units, cur, size = [], [], 0
    for p in paras:
        chapter = re.match(pat, p.strip())
        if cur and (size + n(p) / 2 > target * 1.08 or (chapter and size > target * 0.8)):
            units.append(cur)
            cur, size = [], 0
        cur.append(p)
        size += n(p)
    if size < target / 3 and units:
        units[-1] += cur
    else:
        units.append(cur)
    old = sorted((ROOT / "build/units").glob(f"{slug}--*.md"))
    print(f"{slug}: kept {total} of {n(' '.join(lines))} words, {len(units)} units {[sum(map(n, u)) for u in units]}, was {len(old)}")
    print("   starts:", " | ".join(re.sub(r"\s+", " ", u[0])[:50] for u in units))
    print("   ends:  ", re.sub(r"\s+", " ", units[-1][-1])[-120:])
    if "--write" in sys.argv:
        for i, u in enumerate(units, 1):
            uid = f"{slug}--{i:02d}"
            head = f"<!-- unit {uid} | {m['title']} | {m['author']} | {m['year']} | lang {m['lang']} | part {i} of {len(units)} -->\n"
            (ROOT / f"build/units/{uid}.md").write_text(head + "\n\n".join(u) + "\n")
