"""Step 7 of the canon, input for the checking agents. Usage: python3 build/canon/checks_input.py
- work/audit/N.md: random entries (weighted to merged ones) with the archive principles they were made from, for the accuracy check
- work/lang/N.md: all model sentences, for the language check (N = 1..4)"""
import json, pathlib, random

W = pathlib.Path(__file__).resolve().parent / "work"
ROOT = W.parents[2]
C = json.loads((ROOT / "data/canon/canon.json").read_text(encoding="utf-8"))
P = {r["id"]: r for r in map(json.loads, open(ROOT / "data/archive-full/principles.jsonl", encoding="utf-8"))}
r = random.Random(14)
many, few = [e for e in C if len(e["members"]) >= 3], [e for e in C if len(e["members"]) < 3]
pick = r.sample([e for e in many if e["tier"] == "core"], 30) + r.sample([e for e in many if e["tier"] != "core"], 40) + r.sample(few, 20)
r.shuffle(pick)
(W / "audit").mkdir(exist_ok=True)
for n in range(3):
    f = [f"# Accuracy check, part {n + 1}", ""]
    for e in pick[n::3]:
        f += [f"## {e['id']} {e['title']}", *(f"{k.upper()}: {e[k]}" for k in ("claim", "mechanism", "how", "limits", "tensions") if e[k]), "", "Made from:"]
        for m in e["members"]:
            q = P[m]
            f.append(f"- {m} [{q['title']}; {q['evidence']}] {q['claim']} WHY: {q['mechanism']} HOW: {q['how']}" + (f" LIMITS: {q['limits']}" if q.get("limits") else "")
                     + (f" CLASH WITH OUR STYLE: {q['conflicts_with_style']}" if q.get("conflicts_with_style") else "") + f" QUOTE: \"{q['quote']}\"")
        f.append("")
    (W / f"audit/{n + 1}.md").write_text("\n".join(f), encoding="utf-8")
    print("audit", n + 1, len(pick[n::3]), "entries,", sum(len(x.split()) for x in f), "words")
(W / "lang").mkdir(exist_ok=True)
S = [e for e in C if e["say"]]
size = len(S) / 4
for n in range(4):
    part = S[round(n * size):round((n + 1) * size)]
    f = [f"# Model sentences, part {n + 1}: {part[0]['id']} to {part[-1]['id']}", ""]
    for e in part:
        f += [f"## {e['id']} {e['title']}", *(f"{l.upper()}: {e['say'][l]}" for l in ("en", "ru", "pl"))] + ([f"BAD EXAMPLE: {e['avoid']}"] if e["avoid"] else []) + [""]
    (W / f"lang/{n + 1}.md").write_text("\n".join(f), encoding="utf-8")
    print("language", n + 1, len(part), "entries,", sum(len(x.split()) for x in f), "words")
