# /// script
# requires-python = ">=3.11"
# dependencies = ["sentence-transformers>=3", "numpy"]
# ///
"""How good is the search? 24 invented situations (8 EN, 8 RU, 8 PL), one raw query each, no rewriting.

A hit = a result whose situation label is one of the expected ones. The labels were given when the books were read, long before this
search existed, so they don't favour any method. For book passages: the labels of the archive entries found inside that passage.
Shown: share of the top 8 that are hits, per group and per query language; "old" is scripts/find.py as it was (words, no stems).
Usage: uv run build/eval/search_eval.py
"""
import collections, json, math, pathlib, re, sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
from searchlib import Search

Q = [
    ("en", "He went quiet after promising to get back to me, and I still need the file", "follow-up deadline"),
    ("en", "They charged us more than we agreed and I want it corrected without a fight", "money complain observation negotiate"),
    ("en", "A client keeps adding small extras and assumes they are free", "boundary say-no negotiate"),
    ("en", "I missed the date I gave them and have to tell them today", "own-mistake bad-news"),
    ("en", "My colleague's draft isn't good enough to go out and he worked hard on it", "feedback"),
    ("en", "She wrote to me in an insulting tone and copied my boss", "answer-rudeness boundary"),
    ("en", "I want to reach a director I have never met", "cold-message opening"),
    ("en", "My text is too long and nobody reads to the end", "editing"),
    ("ru", "Подрядчик обещал закончить и пропал, не берет трубку", "follow-up deadline complain"),
    ("ru", "Нужно отказать хорошему знакомому, чтобы он не обиделся", "say-no boundary"),
    ("ru", "Я напутал в цифрах, и клиент это заметил", "own-mistake answer-complaint"),
    ("ru", "Начальник хочет невозможного к пятнице", "boundary say-no deadline negotiate disagree"),
    ("ru", "Хочу попросить скидку и не выглядеть жадным", "money negotiate request"),
    ("ru", "Покупатель злится и требует вернуть деньги", "answer-complaint answer-rudeness money"),
    ("ru", "Не знаю, с чего начать письмо незнакомому человеку", "cold-message opening greeting-signoff"),
    ("ru", "Как поблагодарить, чтобы это не звучало как шаблон", "thanks feedback"),
    ("pl", "Wynajmujący nie oddaje kaucji i ciągle to odkłada", "follow-up money complain escalate deadline"),
    ("pl", "Na fakturze jest inna kwota niż ustaliliśmy", "money complain observation"),
    ("pl", "Firma odpisała tylko na jedno z moich trzech pytań", "follow-up question"),
    ("pl", "Muszę przekazać klientowi złą wiadomość o opóźnieniu", "bad-news own-mistake"),
    ("pl", "Sąsiad napisał do mnie bardzo nieuprzejmie", "answer-rudeness boundary"),
    ("pl", "Chcę, żeby to było oczywiste, że technik przyjedzie następnego dnia", "courteous-given request deadline"),
    ("pl", "Nie zgadzam się z propozycją, ale chcę zachować dobre relacje", "disagree say-no negotiate shared-goal"),
    ("pl", "Jak zakończyć oficjalny mail do urzędu", "greeting-signoff"),
]


def old_rank(rows, q, n):
    """The ranking of the old scripts/find.py."""
    words = [w.lower()[:max(4, len(w) - 2)] for w in q.split() if len(w) > 2]
    low = [" " + re.sub(r"\W+", " ", (r.get("words") or r["embed"]).lower()) for r in rows]
    df = {w: sum(" " + w in t for t in low) for w in words}
    sc = [sum(math.log(1 + len(low) / df[w]) for w in words if df[w] and " " + w in t) for t in low]
    return [rows[i] for i in sorted((i for i, s in enumerate(sc) if s), key=lambda i: -sc[i])[:n]]


s = Search()
loc = json.loads((ROOT / "data/locations.json").read_text())
inside = collections.defaultdict(list)
tags = {r["id"]: r["tags"] for g in ("lines", "examples", "principles") for r in s.g[g]}
for i, (stem, n) in loc.items():
    inside[stem].append((n, tags.get(i, [])))
for r in s.g["books"]:
    stem = r["id"].split(":")[0]
    r["tags"] = [t for n, ts in inside[stem] if r["l0"] <= n <= r["l1"] for t in ts]
qv = s.embed([q for _, q, _ in Q])
WAYS = {"old": None, "words": (0, 1), "meaning": (1, 0), "both 1:0.3": (1, .3), "both 1:0.6": (1, .6), "both 1:1": (1, 1)}
print(f"{'':12}" + "".join(f"{g:>12}" for g in ("canon", "lines", "examples", "principles", "books")) + "".join(f"{x:>8}" for x in ("EN", "RU", "PL", "all")))
for name, w in WAYS.items():
    by_g, by_l = collections.defaultdict(list), collections.defaultdict(list)
    for j, (lang, q, want) in enumerate(Q):
        want = set(want.split())
        for g in ("canon", "lines", "examples", "principles", "books"):
            top = old_rank(s.g[g], q, 8) if w is None else s.rank(g, [q], qv[j:j + 1], k=8, w_vec=w[0], w_bm=w[1])
            hit = sum(bool(want & set(r["tags"])) for r in top) / 8
            by_g[g].append(hit)
            by_l[lang].append(hit)
            by_l["all"].append(hit)
    avg = lambda x: sum(x) / len(x)
    print(f"{name:12}" + "".join(f"{avg(by_g[g]):12.0%}" for g in ("canon", "lines", "examples", "principles", "books")) + "".join(f"{avg(by_l[x]):8.0%}" for x in ("en", "ru", "pl", "all")))
if "--show" in sys.argv:
    for j, (lang, q, want) in enumerate(Q):
        print(f"\n# {q}  [{want}]")
        for g in ("canon", "lines"):
            for r in s.rank(g, [q], qv[j:j + 1], k=4):
                print(f"  {'+' if set(want.split()) & set(r['tags']) else '-'} {g[:4]} {(r.get('line') or r['title'] + ': ' + r['claim'])[:150]!r}")
