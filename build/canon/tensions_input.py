"""Step 7b: every entry with a remark on disagreeing sources, next to the principles behind it. The random check found most errors there.
Writes build/canon/work/audit/tensions-N.md (N = 1..5). Usage: python3 build/canon/tensions_input.py"""
import json, pathlib, re

W = pathlib.Path(__file__).resolve().parent / "work"
ROOT = W.parents[2]
C = [e for e in json.loads((ROOT / "data/canon/canon.json").read_text(encoding="utf-8")) if e["tensions"]]
P = {r["id"]: r for r in map(json.loads, open(ROOT / "data/archive-full/principles.jsonl", encoding="utf-8"))}
done = {i for n in (1, 2, 3) for i, x in json.loads((W / f"audit/fix-{n}.json").read_text(encoding="utf-8")).items() if "tensions" in x}
cid = json.loads((W / "cid.json").read_text())
draft = json.loads((W / "drafts-all.json").read_text(encoding="utf-8"))
raw = {}  # working text with principle ids: it also names principles of other entries
for p in sorted((W / "final").glob("T??.json")):
    for s in json.loads(p.read_text(encoding="utf-8"))["sections"]:
        for x in s["items"]:
            ids = x.get("merge") or [x["tid"]]
            raw[cid[ids[0]]] = x.get("tensions") or " ".join(draft[t]["tensions"] for t in ids if draft[t].get("tensions"))
C = [e for e in C if e["id"] not in done]
for n in range(5):
    part = C[round(n * len(C) / 5):round((n + 1) * len(C) / 5)]
    f = [f"# Remarks on disagreeing sources, part {n + 1}", ""]
    for e in part:
        extra = [m for m in dict.fromkeys(re.findall(r"P\d{4}", raw.get(e["id"], ""))) if m not in e["members"] and m in P]
        f += [f"## {e['id']} {e['title']}", f"CLAIM: {e['claim']}", f"LIMITS: {e['limits'] or '-'}", f"TENSIONS: {e['tensions']}", f"WITH IDS: {raw.get(e['id'])}", "Sources:"]
        for m in e["members"] + extra:
            q = P[m]
            f.append(f"- {m} [{q['title']}] {q['claim']} WHY: {q['mechanism']} HOW: {q['how']}" + (f" LIMITS: {q['limits']}" if q.get("limits") else "")
                     + (f" CLASH WITH OUR STYLE: {q['conflicts_with_style']}" if q.get("conflicts_with_style") else ""))
        f.append("")
    (W / f"audit/tensions-{n + 1}.md").write_text("\n".join(f), encoding="utf-8")
    print(n + 1, len(part), "entries,", sum(len(x.split()) for x in f), "words")
