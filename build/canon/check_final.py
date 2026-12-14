"""Check the final canon of a topic against its drafts. Usage: python3 build/canon/check_final.py T08 [more topics]"""
import json, pathlib, re, sys
from collections import Counter

W = pathlib.Path(__file__).resolve().parent / "work"
bad = False
for t in sys.argv[1:]:
    tids = re.findall(r"^### (T\d\d-\d\d-\d{3}) ", (W / f"final-in/{t}.md").read_text(encoding="utf-8"), re.M)
    try:
        d = json.loads((W / f"final/{t}.json").read_text(encoding="utf-8"))
    except Exception as e:
        print(t, "cannot be read:", e)
        bad = True
        continue
    out, seen, tiers = [], Counter(), Counter()
    out += [f"missing {k}" for k in ("title", "intro", "sections") if not d.get(k)]
    for s in d["sections"]:
        out += [f"section without {k}" for k in ("title", "summary") if not s.get(k)]
        for x in s["items"]:
            ids = x.get("merge") or [x.get("tid")]
            seen.update(ids)
            tiers[x.get("tier")] += 1
            if x.get("tier") not in ("core", "standard", "niche"):
                out.append(f"{ids[0]}: tier {x.get('tier')}")
            if x.get("merge"):
                out += [f"{ids[0]}: merged entry without {k}" for k in ("title", "claim", "mechanism", "how") if not x.get(k)]
                out += [f"{ids[0]}: field {k} is absent (use null)" for k in ("limits", "say", "avoid", "tensions", "terms") if k not in x]
                if not 4 <= len(x.get("when") or []) <= 6:
                    out.append(f"{ids[0]}: when needs 4-6 situations")
                if x.get("say") and (set(x["say"]) != {"en", "ru", "pl"} or not all(x["say"].values())):
                    out.append(f"{ids[0]}: say needs en, ru and pl, or null")
    if re.search("[–—]", json.dumps(d, ensure_ascii=False)):
        out.append("long dash somewhere")
    for name, x in (("missing", [i for i in tids if not seen[i]]), ("used twice", [i for i, n in seen.items() if n > 1]), ("unknown", [i for i in seen if i not in tids])):
        if x:
            out.append(f"{name} ({len(x)}): {' '.join(map(str, x[:25]))}")
    bad |= bool(out)
    print(f"{t}: " + ("\n  ".join(["PROBLEMS", *out[:40]]) if out else "OK") + f" - {len(tids)} drafts -> {sum(tiers.values())} entries in {len(d['sections'])} sections, {dict(tiers)}")
sys.exit(bad)
