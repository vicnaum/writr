"""Save pages read with Chrome's get_page_text: pulls the tool results out of a Claude Code session file.

usage: save_chrome_pages.py SESSION.jsonl
Needed for sites that refuse curl. Writes data/texts/<name>.md for the URLs listed below.
"""
import json, pathlib, re, sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
PAGES = {
    "how-to-fix-your-own-consumer-problem": "elliott-fix-your-problem",
    "how-consumer-complaints-work-guide": "elliott-how-complaints-work",
    "how-to-write-travel-complaint-letter": "tpg-complaint-letter",
}


def strings(x):
    if isinstance(x, str):
        yield x
    elif isinstance(x, dict):
        for v in x.values():
            yield from strings(v)
    elif isinstance(x, list):
        for v in x:
            yield from strings(v)


found = {}
for line in open(sys.argv[1]):
    if "Source element:" not in line:
        continue
    for s in strings(json.loads(line)):
        m = re.match(r"Title: (.+)\nURL: (\S+)\nSource element: .+\n---\n", s)
        if m:
            for key, name in PAGES.items():
                if key in m[2]:
                    found[name] = f"# {m[1]}\n\nurl: {m[2]}\n\n{s[m.end():].split(chr(10) + 'Tab Context:')[0].strip()}\n"
for name, text in found.items():
    (ROOT / f"data/texts/{name}.md").write_text(text)
    print(name, len(text.split()), "words")
print("not found:", set(PAGES.values()) - set(found) or "none")
