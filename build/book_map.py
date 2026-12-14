"""Chapters and passages of the texts in data/books: the base for the search index and the "where to look" map.

chapters(path) -> [{"title", "l0", "l1"}], 1-based line ranges, front and back matter left out
passages(path) -> [{"id", "file", "book", "chapter", "section", "l0", "l1", "text"}], about 1,400 characters each
Usage: python3 build/book_map.py [file stem]   prints the chapters, to check them by eye
"""
import functools, pathlib, re, sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
BOOKS = ROOT / "data/books"
TARGET, MAX = 1400, 2200
HEAD = re.compile(r"^(#{1,4}) +(.+)$")
SKIP = re.compile("^(" + "|".join([
    "more praise", "praise", "contents?$", "table of contents", "analytical table", "acknowledge?ments?", "notes?$", "end ?notes", "references",
    "bibliography", "index$", "about (the|robert|rogers|william)", "also by", "by the same", "copyright", "dedication", "title page",
    "recommended reading", "glossary", "credits", "the beginning$", "newsletter", "discover more", "a note on (the harvard|notes)",
    "permissions", "publishing history", "annotation", "notes to", "рекомендуем книги", "об авторе", "содержание", "оглавление",
    "примечания", "сноски", "словарь$"]) + ")", re.I)
ROMAN = "I II III IV V VI VII VIII IX X XI XII".split()


def clean(s):
    s = re.sub(r"!\[[^\]]*\]\([^)]*\)", "", s)
    s = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", s)
    s = re.sub(r"\]\(#[^)]*\)|</?[a-z][^>]*>", "", s)
    s = re.sub(r"\^\(([^)]*)\)", "", s).replace("­", "")
    return re.sub(r"\s+", " ", re.sub(r"[*_\\]", "", s)).strip(" [")


def by_headings(lines, level=2):
    """Markdown headings up to a level; a number and its title on neighbouring headings become one."""
    out, last = [], None
    for n, ln in enumerate(lines, 1):
        m = HEAD.match(ln)
        if m and len(m[1]) <= level and clean(m[2]):
            if last and not any(x.strip() for x in lines[last:n - 1]):
                out[-1][1] += " - " + clean(m[2])
            else:
                out.append([n, clean(m[2])])
            last = n
    return out


def by_regex(lines, rx, start=1, end=None):
    return [[n, clean((m[1] if m.groups() and m[1] else m[0]))] for n, ln in enumerate(lines, 1)
            if n >= start and (not end or n < end) and (m := re.match(rx, ln))]


def in_order(lines, marks, titles, start):
    """Find marks one after another: skips stray repeats such as a lone "I" in the running text."""
    out, n = [], start
    for mark, title in zip(marks, titles):
        n = next((i for i in range(n, len(lines) + 1) if lines[i - 1].strip() == mark), None)
        if n is None:
            raise SystemExit(f"chapter mark not found: {mark} {title}")
        out.append([n, title])
        n += 1
    return out


def special(stem, lines):
    first = lambda text, after=1: next((n for n in range(after, len(lines) + 1) if lines[n - 1].strip() == text), None)
    if stem == "business-writing-with-heart":
        names = {m[1]: m[2] for ln in lines[:78] if (m := re.match(r"Chapter (\d+): (.+)", ln))}
        out = [[n, f"{t.split()[1]} - {names[t.split()[1]]}"] for n, t in by_regex(lines, r"^CHAPTER \d+$")]
        return out, next((n for n, t in by_regex(lines, r"^(Acknowledgments|Index|Endnotes|Notes|About the Author)$", out[-1][0])), None)
    if stem == "getting-past-no":
        out = by_regex(lines, r"^\*\*([A-Z][A-Z ,]+)\*\*$", 142, 1760)
        return [x for x in out if not re.match(r"PART|CONTENTS", x[1])], 1760
    if stem == "power-of-a-positive-no":
        return by_regex(lines, r"^\*\*([A-Z][A-Z ]+)\*\*$", 112, 2700), 2700
    if stem == "talking-from-9-to-5":
        return by_regex(lines, r"^(.+)\]\(#contents\.xhtml_ch_\d+\)"), first("CHAPTER 1:\\") or 4651
    if stem == "words-that-work":
        toc = [x.strip() for x in lines[30:108] if x.strip()]
        names = [f"{r} - {toc[toc.index(r + '.') + 1]}" for r in ROMAN]
        return [[183, "Introduction"], [411, "The War of the Words"]] + in_order(lines, ROMAN, names, 700), first("INTRODUCTION", 6000)
    if stem == "pre-suasion":
        toc = [m.groups() for ln in lines[:74] if (m := re.match(r"> \[(\d+): (.+?)\]\(", ln))]
        out, n = [[120, "1 - " + toc[0][1]]], 120
        for num, title in toc[1:]:
            key = re.sub(r"\W+", "", title.split(":")[0]).lower()
            sub = re.sub(r"\W+", "", title).lower()
            hit = next((i for i in range(n + 1, 1640) if (x := re.sub(r"\W+", "", lines[i - 1]).lower()) and len(x) < 120
                        and (x == sub or x == key or x.startswith(key))), None)
            if hit:
                out.append([hit, f"{num} - {title}"])
                n = hit
            else:
                print(f"pre-suasion: chapter {num} {title} not found", file=sys.stderr)
        return out, 1660
    if stem == "thank-you-for-arguing":
        return by_regex(lines, r"^# +(\d+\. .+)$"), next((n for n, t in by_regex(lines, r"^#+ +(APPENDIX III|GLOSSARY|Glossary|APPENDIX IV|ACKNOWLEDG\w+)", 8000)), None)
    if stem == "slovo-zhivoe-i-mertvoe":
        return [[n, clean(lines[n - 1])] for n in range(64, len(lines)) if lines[n - 1].rstrip().endswith("\\")
                and re.match(r"^ ?(-{3,}|={3,})$", lines[n])], None
    if stem == "zhivoy-kak-zhizn":
        out = by_regex(lines, r"^ ?((?:Глава [IVX]+|Приложение|Не накрывайте меня пальтом|О себе|О старом словаре и о новых словах|Новый русский язык))\\$", 100)
        return out, None
    if stem == "novye-pravila-perepiski":
        return by_regex(lines, r"^<!-- (p\d*[05]) -->$", 39), None
    if stem.startswith("yt-"):
        return [[n, clean(ln[2:])] for n, ln in enumerate(lines, 1) if ln.startswith("# ")], None
    return None


@functools.lru_cache(None)
def load(path):
    lines = pathlib.Path(path).read_text(encoding="utf-8").split("\n")
    meta = {}
    if lines[0] == "---":
        for ln in lines[1:lines.index("---", 1)]:
            k, _, v = ln.partition(":")
            meta[k.strip()] = v.strip().strip('"')
    return lines, meta


def chapters(path):
    lines, _ = load(path)
    got = special(pathlib.Path(path).stem, lines)
    marks, end = got if got else (by_headings(lines), None)
    if not got and len(marks) < 3:
        marks = by_headings(lines, 4) or [[next((i for i, x in enumerate(lines, 1) if i > 7 and x.strip()), 1), ""]]
    out = []
    for i, (n, title) in enumerate(marks):
        last = (marks[i + 1][0] if i + 1 < len(marks) else (end or len(lines) + 1)) - 1
        if not SKIP.match(re.sub(r"^\d+ - ", "", title)) and last - n >= 2:
            out.append({"title": title, "l0": n, "l1": last})
    return out


def passages(path):
    path = pathlib.Path(path)
    lines, meta = load(path)
    out = []
    for ch in chapters(path):
        section, buf, size, l0 = "", [], 0, None

        def flush(l1):
            nonlocal buf, size, l0
            text = clean(" ".join(buf))
            words = text.split()
            noise = sum(c.isdigit() for c in text) / max(1, len(text)) > 0.08 or text.count("http") > 4
            if len(words) > 25 and not noise:
                out.append({"id": f"{path.stem}:{l0}", "file": f"data/books/{path.name}", "book": meta.get("title", path.stem),
                            "chapter": ch["title"], "section": section, "l0": l0, "l1": l1, "text": text})
            buf, size, l0 = [], 0, None

        for n in range(ch["l0"], ch["l1"] + 1):
            ln = lines[n - 1]
            m = HEAD.match(ln)
            if m:
                if size > 500:
                    flush(n - 1)
                section = "" if n == ch["l0"] or clean(m[2]) in ch["title"] else clean(m[2])[:90]
            if not ln.strip() or re.match(r"^(<!--.*-->|[-=| :]{4,})$", ln.strip()):
                if size >= TARGET:
                    flush(n)
                continue
            for part in (re.findall(r".{1,1400}(?:[.!?…»”\"] |$)|.{1,1400}", ln) if len(ln) > MAX else [ln]):
                l0 = l0 or n
                buf.append(part)
                size += len(part)
                if size >= MAX or (len(ln) > MAX and size >= TARGET):
                    flush(n)
        flush(ch["l1"])
    return out


if __name__ == "__main__":
    for p in sorted(BOOKS.glob("*.md")):
        if len(sys.argv) > 1 and p.stem != sys.argv[1]:
            continue
        ch, ps = chapters(p), passages(p)
        print(f"{p.stem:34} {len(ch):4} chapters {len(ps):5} passages, {sum(len(x['text'].split()) for x in ps):7} of {len(p.read_text().split()):7} words")
        if len(sys.argv) > 1:
            print("\n".join(f"  {c['l0']:6}-{c['l1']:<6} {c['title'][:100]}" for c in ch))
