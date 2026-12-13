"""Units for the five core books that were converted elsewhere (no headings to split on). Back matter is cut at the first
heading that looks like notes / index / acknowledgements after 70% of the book. usage: make_units_cmx.py [--write]"""
import pathlib, re, sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
SRC = ROOT / "data/books"
BOOKS = [("never-split-the-difference", "Never Split the Difference", "Chris Voss, Tahl Raz", 2016),
         ("getting-to-yes", "Getting to Yes", "Roger Fisher, William Ury, Bruce Patton", 2011),
         ("difficult-conversations", "Difficult Conversations", "Douglas Stone, Bruce Patton, Sheila Heen", 2010),
         ("crucial-conversations", "Crucial Conversations", "Grenny, Patterson, McMillan, Switzler, Gregory", 2021),
         ("next-conversation", "The Next Conversation", "Jefferson Fisher", 2025)]
BACK = re.compile(r"^#{0,4}\W*(notes|endnotes|index|acknowledge?ments|about the authors?|bibliography|references)\W*$", re.I)
n = lambda s: len(s.split())

for slug, title, author, year in BOOKS:
    lines = re.sub(r"\A---\n.*?\n---\n", "", (SRC / f"{slug}.md").read_text(), flags=re.S).split("\n")
    cut = next((i for i, l in enumerate(lines) if i > len(lines) * .7 and BACK.match(l.strip())), len(lines))
    paras = [p for p in re.split(r"\n\s*\n", "\n".join(lines[:cut])) if p.strip()]
    total = sum(map(n, paras))
    target = total / -(-total // 16000)
    units, cur, size = [], [], 0
    for p in paras:
        if cur and (size + n(p) / 2 > target * 1.08 or (re.match(r"#{1,2} ", p.strip()) and size > target * .85)):
            units.append(cur)
            cur, size = [], 0
        cur.append(p)
        size += n(p)
    if units and size < target / 3:
        units[-1] += cur
    else:
        units.append(cur)
    print(f"{slug}: kept {total} of {n(' '.join(lines))}, units {[sum(map(n, u)) for u in units]}, cut at: {lines[cut][:40] if cut < len(lines) else 'end'!r}")
    if "--write" in sys.argv:
        for i, u in enumerate(units, 1):
            uid = f"{slug}--{i:02d}"
            (ROOT / f"build/units/{uid}.md").write_text(
                f"<!-- unit {uid} | {title} | {author} | {year} | lang en | part {i} of {len(units)} -->\n" + "\n\n".join(u) + "\n")
