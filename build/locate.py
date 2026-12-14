"""Find where each archive entry sits in its source text, so the index can point to exact lines.

Matches the verbatim parts of an entry (principle quote, phrasing line, example before/after) against data/books.
Writes data/locations.json: {entry id: [file stem, line]}. Needs the book layer; costs no tokens.
Usage: python3 build/locate.py
"""
import bisect, collections, csv, json, pathlib, re

ROOT = pathlib.Path(__file__).resolve().parents[1]
FULL = ROOT / "data/archive-full"
OUT = ROOT / "data/locations.json"
SEVERAL = {"complaint-guides": ["elliott-fix-your-problem", "elliott-how-complaints-work", "tpg-complaint-letter", "kiplinger-complain"],
           "polish-guides": ["piekot-mejle", "uw-prosty-jezyk", "uam-prosty-jezyk", "kubrak-grzecznosc", "uwr-mail", "zpe-grzecznosc", "infor-etykieta"]}
FIELDS = {"principles": ["quote"], "phrasings": ["line", "instead"], "examples": ["before", "after", "what_happened"]}
TOKEN = re.compile(r"\w+")


def tokens(s):
    return TOKEN.findall(s.replace("­", "").lower().replace("ё", "е"))


class Text:
    """One source text as a single normalized string, with a way back to line numbers."""

    def __init__(self, path):
        self.lines, starts, parts, pos = [], [], [], 0
        for n, line in enumerate(path.read_text(encoding="utf-8").split("\n"), 1):
            t = tokens(re.sub(r"\]\([^)]*\)", "]", line))
            if t:
                s = " ".join(t) + " "
                starts.append(pos)
                self.lines.append(n)
                parts.append(s)
                pos += len(s)
        self.starts, self.s = starts, " " + "".join(parts)

    def find(self, text):
        t = tokens(text)
        for size in (12, 8, 6):  # a window of words is enough: long quotes may contain cuts
            for i in range(0, max(1, len(t) - size + 1), 3):
                w = t[i:i + size]
                if len(w) < min(size, 5):
                    continue
                p = self.s.find(" " + " ".join(w) + " ")
                if p >= 0:
                    return self.lines[bisect.bisect_right(self.starts, p) - 1]
        return None


def main():
    files = {p.stem: p for p in (ROOT / "data/books").glob("*.md")}
    if not files:
        raise SystemExit("no book layer on this machine: nothing to locate")
    texts = {k: Text(p) for k, p in files.items()}
    loc, seen, hit = {}, collections.Counter(), collections.Counter()
    for kind, fields in FIELDS.items():
        for l in open(FULL / f"{kind}.jsonl", encoding="utf-8"):
            r = json.loads(l)
            stem = re.sub(r"--\d+$", "", r.get("unit") or "")
            cands = SEVERAL.get(stem) or [stem] if stem in SEVERAL or stem in texts else [k for k in texts if stem and (k.startswith(stem) or stem.startswith(k))]
            if not cands:
                seen[f"{kind} (no text: {stem})"] += 1
                continue
            seen[kind] += 1
            for f in fields:
                at = next(((k, n) for k in cands if (n := texts[k].find(r.get(f) or ""))), None)
                if at:
                    loc[r["id"]] = at
                    hit[kind] += 1
                    break
    OUT.write_text(json.dumps(loc))
    for k, n in sorted(seen.items()):
        print(f"{k:55} {hit.get(k, 0):5} / {n}")


if __name__ == "__main__":
    main()
