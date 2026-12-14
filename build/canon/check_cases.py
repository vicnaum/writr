"""Check case analyses. Usage: python3 build/canon/check_cases.py 01 [more parts]"""
import json, pathlib, re, sys
from collections import Counter

W = pathlib.Path(__file__).resolve().parent / "work"
ROOT = W.parents[2]
canon = {e["id"] for e in json.loads((ROOT / "data/canon/canon.json").read_text(encoding="utf-8"))}
norm = lambda s: " ".join(re.findall(r"\w+", (s or "").lower()))
bad = False
for n in sys.argv[1:]:
    src = (W / f"cases/in/{n}.md").read_text(encoding="utf-8")
    ids = re.findall(r"^## (E\d{4}) ", src, re.M)
    try:
        D = json.loads((W / f"cases/out/{n}.json").read_text(encoding="utf-8"))
    except Exception as e:
        print(n, "cannot be read:", e)
        bad = True
        continue
    out, text = [], norm(src)
    for c in D:
        i = c.get("id")
        need = ("title", "scene", "move", "entries", "grade") + (() if c.get("grade") == "C" else ("sides", "analysis", "in_a_mail"))
        out += [f"{i}: missing {k}" for k in need if not c.get(k)]
        if c.get("grade") not in ("A", "B", "C"):
            out.append(f"{i}: grade")
        out += [f"{i}: unknown entry {e}" for e in c.get("entries") or [] if e not in canon]
        m = c.get("in_a_mail")
        if m and (m.get("lang") not in ("en", "pl", "ru") or not m.get("mail") or not m.get("situation")):
            out.append(f"{i}: in_a_mail needs situation, mail, lang")
        if re.search("[–—]", json.dumps(c, ensure_ascii=False)):
            out.append(f"{i}: long dash")
        for f in ("scene", "analysis"):
            w = norm(c.get(f)).split()
            if any(" ".join(w[k:k + 22]) in text for k in range(0, max(0, len(w) - 21))):
                out.append(f"{i}: {f} copies 22 or more words from the source")
    got = Counter(c.get("id") for c in D)
    for name, x in (("missing", [i for i in ids if not got[i]]), ("twice", [i for i, k in got.items() if k > 1]), ("not in this part", [i for i in got if i not in ids])):
        if x:
            out.append(f"{name}: {' '.join(map(str, x))}")
    bad |= bool(out)
    print(f"{n}: " + ("\n  ".join(["PROBLEMS", *out[:40]]) if out else "OK") + f" - {len(D)} cases, {dict(Counter(c.get('grade') for c in D))}, mails {dict(Counter((c.get('in_a_mail') or {}).get('lang') for c in D))}")
sys.exit(bad)
