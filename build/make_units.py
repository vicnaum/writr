"""Split the sources into reading units for the extraction agents.

usage: make_units.py core|extra
Writes build/units/<unit>.md (first line = provenance) and build/units-<set>.tsv. Units: max 16k words English, 11k Russian.
"""
import csv, pathlib, re, sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
OUT = ROOT / "build/units"
OUT.mkdir(exist_ok=True)
which = sys.argv[1]
HEAD = re.compile(r"^(#{1,3} |\*\*[^*a-z]{4,60}\*\*$|<!-- p\d+ -->|=== |## \d+ \| )")
rows = []


def n(s):
    return len(s.split())


def emit(slug, title, author, year, lang, text):
    limit = 11000 if lang == "ru" else 16000
    parts = [""]
    for ln in text.split("\n"):
        if HEAD.match(ln) and parts[-1].strip():
            parts.append("")
        parts[-1] += ln + "\n"
    units, cur = [], ""
    total = n(text)
    target = total / max(1, -(-total // limit))  # even sizes instead of a tiny last unit
    for b in parts:
        if cur and n(cur) + n(b) / 2 > target:
            units.append(cur)
            cur = ""
        cur += b
    if units and n(cur) < target / 3:
        units[-1] += cur
    elif cur.strip():
        units.append(cur)
    for i, u in enumerate(units, 1):
        uid = f"{slug}--{i:02d}"
        (OUT / f"{uid}.md").write_text(f"<!-- unit {uid} | {title} | {author} | {year} | lang {lang} | part {i} of {len(units)} -->\n{u.strip()}\n")
        rows.append((uid, title, author, year, lang, n(u)))


def videos(ch, title, author, lang):
    out = []
    for p in sorted((ROOT / f"sources/youtube/{ch}").glob("*.txt")):
        head, body = p.read_text().split("\n\n", 1)
        t = head.splitlines()[0][2:]
        date = re.search(r"date: (\d+)", head)
        out.append(f"=== VIDEO {p.stem} | {t} | {date[1] if date else ''} ===\n{body.strip()}")
    emit(f"yt-{ch}", title, author, "", lang, "\n\n".join(out))


def texts(slug, title, author, year, lang, names):
    emit(slug, title, author, year, lang, "\n\n".join(f"=== TEXT {x} ===\n" + (ROOT / f"data/texts/{x}.md").read_text() for x in names))


for b in csv.DictReader(open(ROOT / "build/books.tsv"), delimiter="\t"):
    if (b["core"] == "1") == (which == "core"):
        text = re.sub(r"\A---\n.*?\n---\n", "", (ROOT / f"data/books/{b['slug']}.md").read_text(), flags=re.S)
        emit(b["slug"], b["title"], b["author"], b["year"], b["lang"], text)
if which == "core":
    videos("ilyakhov", "Максим Ильяхов (YouTube): Деловая переписка", "Максим Ильяхов", "ru")
    texts("ilyakhov-telegram", "Деловая переписка (Telegram)", "Максим Ильяхов", "2018-2026", "ru", ["ilyakhov-telegram"])
    texts("complaint-guides", "Complaint-letter guides", "Christopher Elliott; Michelle Couch-Friedman; Kiplinger", "2026", "en",
          ["elliott-fix-your-problem", "elliott-how-complaints-work", "tpg-complaint-letter", "kiplinger-complain"])
    texts("chesterfield", "Letters to His Son (letters on suaviter in modo)", "Lord Chesterfield", "1774", "en", ["chesterfield-suaviter"])
else:
    for ch, title, author in [("blackswan", "The Black Swan Group (YouTube)", "Chris Voss and team"), ("gracelee", "Dr. Grace Lee (YouTube)", "Grace Lee"),
                              ("ewts", "Exactly What to Say (YouTube)", "Phil M. Jones"), ("tfts", "Think Fast, Talk Smart (podcast)", "Matt Abrahams"),
                              ("jfisher", "The Jefferson Fisher Podcast", "Jefferson Fisher"), ("authors", "Author talks: Berger, Rogers, Ury", "various"),
                              ("sciencepeople", "Science of People (YouTube)", "Vanessa Van Edwards")]:
        videos(ch, title, author, "en")
    texts("polish-guides", "Polish email and plain-language guides", "Piekot (UWr); UW; UAM; ZPE; Infor", "2024-2026", "pl",
          ["piekot-mejle", "uw-prosty-jezyk", "uam-prosty-jezyk", "kubrak-grzecznosc", "uwr-mail", "zpe-grzecznosc", "infor-etykieta"])
with open(ROOT / f"build/units-{which}.tsv", "w") as f:
    f.write("unit\ttitle\tauthor\tyear\tlang\twords\n" + "".join("\t".join(map(str, r)) + "\n" for r in rows))
for r in rows:
    print(f"{r[0]:36} {r[5]:6}")
print(len(rows), "units,", sum(r[5] for r in rows), "words")
