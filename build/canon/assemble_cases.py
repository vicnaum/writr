"""Step 10 of the canon: put the case analyses together, by topic of their first canon entry.
Reads build/canon/work/cases/out/*.json; language corrections from build/canon/patches-cases.json {E-id: {field: new value}}.
Writes data/cases/cases.json and data/cases/T08.md ... Run before assemble.py. Usage: python3 build/canon/assemble_cases.py"""
import collections, json, pathlib, re

B = pathlib.Path(__file__).resolve().parent
ROOT = B.parents[1]
OUT = ROOT / "data/cases"
OUT.mkdir(exist_ok=True)
canon = {e["id"]: e for e in json.loads((ROOT / "data/canon/canon.json").read_text(encoding="utf-8"))}
ex = {r["id"]: r for r in map(json.loads, open(ROOT / "data/archive/examples.jsonl", encoding="utf-8"))}
pf = B / "patches-cases.json"
patch = json.loads(pf.read_text(encoding="utf-8")) if pf.exists() else {}
topic = {}
for p in (ROOT / "data/canon").glob("T??-*.md"):
    topic[p.name[:3]] = p.read_text(encoding="utf-8").split("\n")[0][6:]
C = []
for p in sorted((B / "work/cases/out").glob("??.json")):
    C += json.loads(p.read_text(encoding="utf-8"))
main = lambda i: canon[i].get("same_as") or i
by = collections.defaultdict(list)
for c in C:
    c.update(patch.get(c["id"], {}))
    c["entries"] = list(dict.fromkeys(main(i) for i in c["entries"]))
    c["source"], c["where"] = ex[c["id"]]["title"], ex[c["id"]].get("where")
    by[c["entries"][0][:3]].append(c)
done = []
for t in sorted(by):
    cs = sorted(by[t], key=lambda c: (c["grade"] == "C", c["entries"][0], c["grade"]))
    f = [f"# Cases for {t} {topic[t]}", "", f"{sum(c['grade'] != 'C' for c in cs)} scenes taken apart. Grade A: worth remembering. The thin ones are listed at the end.", ""]
    thin = [c for c in cs if c["grade"] == "C"]
    for c in cs:
        if c["grade"] == "C":
            continue
        c["l0"], c["file"] = len("\n".join(f).split("\n")) + 1, f"data/cases/{t}.md"
        f += [f"## {c['id']} {c['title']} ({c['grade']})", "", "Shows: " + "; ".join(f"{i} {canon[i]['title']}" for i in c["entries"]), "", f"**Scene.** {c['scene']}", "", "**Sides.**"]
        f += [f"- {s['who']}: wants {s['wants'][:1].lower() + s['wants'][1:] if not s['wants'].startswith('I ') else s['wants']}" + (f" - behind it: {s['really']}" if s.get("really") else "") for s in c["sides"]]
        f += ["", f"**Analysis.** {c['analysis']}", "", f"**Move.** {c['move']}", ""]
        if c.get("limits"):
            f += [f"**Limits.** {c['limits']}", ""]
        m = c["in_a_mail"]
        f += [f"**In a mail.** {m['situation']}", "", "```text", m["mail"].strip(), "```", "", f"Source: {c['source']}" + (f", {c['where']}" if c["where"] else ""), ""]
        c["l1"] = len("\n".join(f).split("\n"))
    if thin:
        f += ["## Thin cases", ""] + [f"- {c['id']} {c['title']}: {c['move']} ({'; '.join(c['entries'])}; {c['source']})" for c in thin] + [""]
    (OUT / f"{t}.md").write_text("\n".join(f), encoding="utf-8")
    done += cs
(OUT / "cases.json").write_text("[\n" + ",\n".join(json.dumps(c, ensure_ascii=False) for c in done) + "\n]\n", encoding="utf-8")
print(len(done), "cases,", dict(collections.Counter(c["grade"] for c in done)), "mails:", dict(collections.Counter((c.get("in_a_mail") or {}).get("lang") for c in done)))
