# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy"]
# ///
"""Step 8 of the canon: link examples and lines to the entries they belong to, and choose the examples that get a full analysis.

An example belongs to an entry if it is close in meaning (to the entry or one of its situations); entries made from a principle found in the same
book near the same place get a bonus. Uses the vectors of build/index.py, so run that first.
Writes data/canon/links.json {"cases": {E-id: [[entry, score], ...]}, "lines": {L-id: [entry, score]}}
and with --batches N: build/canon/work/cases/in/NN.md for the analysts. Usage: uv run build/canon/link.py [--batches 12] [--cases 480]
"""
import collections, json, pathlib, sys
import numpy as np

W = pathlib.Path(__file__).resolve().parent / "work"
ROOT = W.parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
from searchlib import INDEX, jsonl, records

opt = lambda n, d: int(sys.argv[sys.argv.index(n) + 1]) if n in sys.argv else d
g = records()
keys = {h: i for i, h in enumerate(json.loads((INDEX / "keys.json").read_text()))}
V = np.load(INDEX / "vectors.npy").astype(np.float32)
C = g["canon"]
owner = np.array([i for i, e in enumerate(C) for _ in e["h"]])
X = V[[keys[h] for e in C for h in e["h"]]]
loc = json.loads((ROOT / "data/locations.json").read_text())
near = collections.defaultdict(list)  # book -> (line, entry)
for i, e in enumerate(C):
    for m in e["members"]:
        if m in loc:
            near[loc[m][0]].append((loc[m][1], i))


def link(r, reach, bonus):
    s = np.full(len(C), -1.0, dtype=np.float32)
    np.maximum.at(s, owner, X @ V[keys[r["h"][0]]])
    if r["id"] in loc:
        b, n = loc[r["id"]]
        best = collections.defaultdict(float)
        for l, i in near[b]:
            if abs(l - n) <= reach:
                best[i] = max(best[i], bonus * (1 - 0.6 * abs(l - n) / reach))
        for i, x in best.items():
            s[i] += x
    return s


cases, lines = {}, {}
for r in g["examples"]:
    s = link(r, 60, 0.16)
    top = [i for i in np.argsort(-s)[:3] if s[i] >= 0.56]
    cases[r["id"]] = [[C[i]["id"], round(float(s[i]), 3)] for i in top]
for r in g["lines"]:
    s = link(r, 25, 0.2)
    i = int(np.argmax(s))
    lines[r["id"]] = [C[i]["id"], round(float(s[i]), 3)] if s[i] >= 0.56 else None
(ROOT / "data/canon/links.json").write_text(json.dumps({"cases": cases, "lines": lines}))
with_case = {c for v in cases.values() for c, _ in v}
with_line = {v[0] for v in lines.values() if v}
print(f"cases linked {sum(bool(v) for v in cases.values())}/{len(cases)}, lines {sum(bool(v) for v in lines.values())}/{len(lines)}; "
      f"entries with a case {len(with_case)}/{len(C)}, with a line {len(with_line)}; core without a case {sum(e['tier'] == 'core' and e['id'] not in with_case for e in C)}")

if "--batches" in sys.argv:
    N, K = opt("--batches", 12), opt("--cases", 480)
    by = {e["id"]: e for e in C}
    E = {r["id"]: r for r in g["examples"]}
    size = lambda r: len(" ".join(r.get(k) or "" for k in ("what_happened", "before", "after")).split())
    want = []
    for eid, v in cases.items():
        r = E[eid]
        for rank, (c, s) in enumerate(v):
            rich = min(1, size(r) / 90)
            want.append((s + 0.12 * rich - 0.04 * rank + {"core": 0.25, "standard": 0.05, "niche": 0}[by[c]["tier"]], eid, c))
    want.sort(reverse=True)
    chosen, used = {}, collections.Counter()
    for limit in (1, 2):  # first one case for as many entries as possible, then a second one
        for s, eid, c in want:
            if len(chosen) < K and eid not in chosen and used[c] < limit and size(E[eid]) >= 12:
                chosen[eid] = c
                used[c] += 1
    order = sorted(chosen, key=lambda x: chosen[x])
    text = {}
    (W / "cases/in").mkdir(parents=True, exist_ok=True)
    for n in range(N):
        part = order[round(n * len(order) / N):round((n + 1) * len(order) / N)]
        f = [f"# Cases, part {n + 1}: {len(part)}", ""]
        for eid in part:
            r = E[eid]
            f += [f"## {eid} ({r['kind']}) from {r['title']}, {r.get('where') or ''}", f"SITUATION: {r['situation']}"]
            f += [f"{k.upper()}: {r[k].strip()}" for k in ("before", "after", "what_happened") if r.get(k)]
            f += [f"LESSON NOTED: {r['lesson']}", "ENTRIES: " + " | ".join(f"{c} {by[c]['title']}: {by[c]['claim']}" for c, _ in cases[eid])]
            if eid in loc:
                b, l = loc[eid]
                L = text.setdefault(b, (ROOT / f"data/books/{b}.md").read_text(encoding="utf-8").split("\n"))
                i, j, words = l - 1, l - 1, 0
                while words < 650 and (i > 0 or j < len(L) - 1):  # grow around the place, a bit more backwards
                    if i > 0:
                        i -= 1
                        words += len(L[i].split())
                    if j < len(L) - 1:
                        j += 1
                        words += len(L[j].split())
                f += [f"SOURCE PASSAGE (data/books/{b}.md lines {i + 1}-{j + 1}):", "<<<", "\n".join(x[:1500] for x in L[i:j + 1] if x.strip()), ">>>"]
            f.append("")
        (W / f"cases/in/{n + 1:02d}.md").write_text("\n".join(f), encoding="utf-8")
        print(f"part {n + 1:02d}: {len(part)} cases, {sum(len(x.split()) for x in f)} words, {chosen[part[0]]} to {chosen[part[-1]]}")
    print("kinds:", dict(collections.Counter(E[x]["kind"] for x in chosen)), "books:", len({E[x]["title"] for x in chosen}), "entries covered:", len(used),
          "core covered:", sum(by[c]["tier"] == "core" for c in used), "of", sum(e["tier"] == "core" for e in C))
