"""Check extraction files: valid JSON, known codes, quotes really in the source.

usage: check_extract.py [unit ...]   (no arguments: all, one line each)
"""
import json, pathlib, re, sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
MOMENTS = set("""greeting-signoff subject-line opening observation worry courteous-given their-version question money
offer-help shared-goal request deadline follow-up assign-task say-no disagree bad-news complain answer-complaint own-mistake
thanks feedback boundary negotiate escalate face-saving answer-rudeness cold-message chat meeting-prep meeting-recap editing""".split())
LAYERS = {"glove", "fist", "structure", "process"}
EVIDENCE = {"research", "first-hand", "anecdote", "assertion"}
KINDS = {"before-after", "message", "story"}


def norm(s):
    s = re.sub(r"\]\([^)]*\)", "]", s or "")
    s = s.translate(str.maketrans("’‘“”„«»—–‑", "''\"\"\"\"\"---")).replace("…", "...").replace("­", "")
    return re.sub(r"\s+", " ", re.sub(r"[*_`\\\[\]]", "", s)).strip().lower()


units = sys.argv[1:] or sorted(p.stem for p in (ROOT / "build/extract").glob("*.json"))
tot = [0] * 5
for u in units:
    errs = []
    try:
        d = json.loads((ROOT / f"build/extract/{u}.json").read_text())
    except Exception as e:
        print(f"{u}: BAD JSON: {e}")
        continue
    text = norm((ROOT / f"build/units/{u}.md").read_text())
    P, F, E = (d.get(k) or [] for k in ("principles", "phrasings", "examples"))
    for i, p in enumerate(P):
        if not u.startswith("pic-") and (not p.get("quote") or norm(p["quote"]) not in text):
            errs.append(f"principle {i}: quote not found: {(p.get('quote') or '')[:90]}")
        if p.get("layer") not in LAYERS or p.get("evidence") not in EVIDENCE:
            errs.append(f"principle {i}: bad layer/evidence {p.get('layer')}/{p.get('evidence')}")
        if bad := set(p.get("moments") or ["(none)"]) - MOMENTS:
            errs.append(f"principle {i}: bad moments {bad}")
    for i, f in enumerate(F):
        if f.get("moment") not in MOMENTS or f.get("lang") not in {"en", "ru", "pl"} or not f.get("line"):
            errs.append(f"phrasing {i}: bad moment/lang/line {f.get('moment')}/{f.get('lang')}")
    for i, e in enumerate(E):
        if e.get("kind") not in KINDS or set(e.get("moments") or ["(none)"]) - MOMENTS:
            errs.append(f"example {i}: bad kind/moments {e.get('kind')}/{e.get('moments')}")
    for j, v in enumerate((1, len(P), len(F), len(E), len(errs))):
        tot[j] += v
    print(f"{u:36} P{len(P):3} F{len(F):3} E{len(E):3} problems {len(errs)}" + (f" | {d['notes'][:160]}" if d.get("notes") else ""))
    if sys.argv[1:]:
        print("\n".join("   " + x for x in errs))
print("TOTAL files %d, principles %d, phrasings %d, examples %d, problems %d" % tuple(tot))
