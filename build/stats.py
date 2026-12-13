"""Totals of the extraction: by kind, language, moment, and the known disagreements between sources."""
import collections, json, pathlib
ROOT = pathlib.Path(__file__).resolve().parents[1]
C = collections.Counter
kinds, lang, avoid, noinstead, mom, rung, conf = C(), C(), 0, 0, C(), C(), 0
P = F = E = 0
apol = []
for f in sorted((ROOT / "build/extract").glob("*.json")):
    d = json.loads(f.read_text())
    p, q, e = (d.get(k) or [] for k in ("principles", "phrasings", "examples"))
    P += len(p); F += len(q); E += len(e)
    kinds.update(x.get("kind") for x in e)
    lang.update(x.get("lang") for x in q)
    mom.update(x.get("moment") for x in q)
    rung.update(x.get("rung") for x in q)
    avoid += sum(bool(x.get("avoid")) for x in q)
    noinstead += sum(bool(x.get("avoid")) and not x.get("instead") for x in q)
    conf += sum(bool(x.get("conflicts_with_style")) for x in p)
    for x in p:
        if any(w in x["claim"].lower() for w in ("apolog", "sorry")):
            apol.append(f"{f.stem}: {x['claim'][:150]}")
print("principles", P, "| phrasings", F, "| examples", E)
print("lang", dict(lang), "| avoid", avoid, "of which without a better line", noinstead)
print("kinds", dict(kinds), "| rungs", dict(rung), "| principles flagged against the style", conf)
print("moments", mom.most_common())
print(f"\nprinciples about apologising: {len(apol)}")
print("\n".join(apol[:45]))
