"""Read a PDF whose pages mix normal text with side-by-side examples; keep each column together.

Side-by-side parts come out as:
    [left] ...
    [right] ...
one pair per aligned paragraph. Used by convert_books.py for Ilyakhov's letters book.
"""
import re, subprocess, sys
import xml.etree.ElementTree as ET


def lines_of(page):
    for line in page.iter("{http://www.w3.org/1999/xhtml}line"):
        text = " ".join(w.text or "" for w in line.iter("{http://www.w3.org/1999/xhtml}word")).strip()
        if text:
            yield [float(line.get(k)) for k in ("xMin", "yMin", "xMax", "yMax")] + [text]


def join(lines):
    out = ""
    for *_, t in lines:
        t = t.replace("­", "-")
        if out.endswith("-") and re.match(r"[a-zа-яё]", t) and not out.endswith(" -"):
            out = out[:-1] + t
        else:
            out += (" " if out else "") + t
    return out


def paragraphs(lines):
    """Split on blank vertical space."""
    out = []
    for l in sorted(lines, key=lambda l: l[1]):
        if out and l[1] - out[-1][-1][1] < 1.9 * max(l[3] - l[1], 7.5) and abs((l[3] - l[1]) - (out[-1][-1][3] - out[-1][-1][1])) < 1.2:
            out[-1].append(l)
        else:
            out.append([l])
    return out


def page_text(page):
    lines = sorted(lines_of(page), key=lambda l: (l[1], l[0]))
    # merge pieces of one row that nearly touch (bold lead-in + text)
    rows = []
    for l in lines:
        for r in rows[-4:]:
            if min(r[3], l[3]) - max(r[1], l[1]) > 3 and 0 <= l[0] - r[2] < 9:
                r[2], r[3], r[4] = l[2], max(r[3], l[3]), r[4] + " " + l[4]
                break
        else:
            rows.append(l)
    # right-column starts: x positions with a neighbour to the left in the same row
    starts = [b[0] for a in rows for b in rows if b[0] - a[2] >= 9 and min(a[3], b[3]) - max(a[1], b[1]) > 3]
    if not starts:
        return "\n\n".join(join(p) for p in paragraphs(rows))
    out, region, plain = [], [], []
    edge = min(starts)

    def flush_plain():
        out.extend(join(p) for p in paragraphs(plain))
        plain.clear()

    def flush_region():
        left, right = [l for l in region if l[0] < edge - 3], [l for l in region if l[0] >= edge - 3]
        if not right or not left:
            plain.extend(region)
            region.clear()
            return flush_plain()
        marks = sorted({p[0][1] for p in paragraphs(left)} | {p[0][1] for p in paragraphs(right)})
        # a pair starts where both sides begin a paragraph at about the same height
        ls, rs = [p[0][1] for p in paragraphs(left)], [p[0][1] for p in paragraphs(right)]
        cuts = [m for m in marks if any(abs(m - a) < 4 for a in ls) and any(abs(m - b) < 4 for b in rs)]
        bounds = [c - 2 for c in cuts] + [1e9]
        bounds[0] = -1
        for lo, hi in zip(bounds, bounds[1:]):
            a = " / ".join(join(p) for p in paragraphs([l for l in left if lo <= l[1] < hi]))
            b = " / ".join(join(p) for p in paragraphs([l for l in right if lo <= l[1] < hi]))
            out.append("\n".join(x for x in (a and f"[left] {a}", b and f"[right] {b}") if x))
        region.clear()

    for l in rows:
        if l[0] < edge - 3 and l[2] > edge + 12:  # a full-width line ends the side-by-side part
            if region:
                flush_region()
            plain.append(l)
        else:
            if plain:
                flush_plain()
            region.append(l)
    if region:
        flush_region()
    flush_plain()
    return "\n\n".join(out)


def convert(src):
    xml = subprocess.run(["pdftotext", "-bbox-layout", str(src), "-"], capture_output=True, text=True, check=True).stdout
    xml = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f]", "", xml)
    pages = ET.fromstring(xml).iter("{http://www.w3.org/1999/xhtml}page")
    return "\n\n".join(f"<!-- p{n} -->\n{t}" for n, t in ((n, page_text(p)) for n, p in enumerate(pages, 1)) if t.strip())


if __name__ == "__main__":
    print(convert(sys.argv[1]))
