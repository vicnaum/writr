"""Step 5 of the canon: put the final topics together.

Reads build/canon/work/final/T*.json, drafts-all.json and the archive. Writes
  data/canon/T08-money-and-negotiation.md   for reading: rule, why, how, limits, situations, model sentences, sources, one quote
  data/canon/canon.json                     all entries, for the search
  data/canon/of-principle.json              archive principle -> canon entry
Patches from later checks (language, accuracy) come from build/canon/patches.json: {canon id: {field: new value}}.
Usage: python3 build/canon/assemble.py
"""
import collections, json, pathlib, re

W = pathlib.Path(__file__).resolve().parent / "work"
ROOT = W.parents[2]
OUT = ROOT / "data/canon"
OUT.mkdir(parents=True, exist_ok=True)
draft = json.loads((W / "drafts-all.json").read_text(encoding="utf-8"))
arch = {r["id"]: r for r in map(json.loads, open(ROOT / "data/archive/principles.jsonl", encoding="utf-8"))}
pf = W.parent / "patches.json"
patch = json.loads(pf.read_text(encoding="utf-8")) if pf.exists() else {}
rf = W.parent / "relations.json"
rel = json.loads(rf.read_text(encoding="utf-8")) if rf.exists() else {"dups": {}, "tensions": []}
lf = ROOT / "data/canon/links.json"
by_case = collections.defaultdict(list)
cf = ROOT / "data/cases/cases.json"
if cf.exists():  # analysed cases first, then the others by closeness
    for c in json.loads(cf.read_text(encoding="utf-8")):
        if c["grade"] != "C":
            for k, i in enumerate(c["entries"]):
                by_case[i].append((2 + (c["grade"] == "A") - 0.3 * k, c["id"]))
if lf.exists():
    for c, v in json.loads(lf.read_text())["cases"].items():
        for i, x in v[:2]:
            if all(c != q for _, q in by_case[i]):
                by_case[i].append((x, c))
FIELDS = ("claim", "mechanism", "how", "limits", "when", "say", "avoid", "terms", "tensions")
final = [json.loads(p.read_text(encoding="utf-8")) for p in sorted((W / "final").glob("T??.json"))]

# ids first, so that texts can point to each other
cid, of = {}, {}
for d in final:
    n = 0
    for s in d["sections"]:
        for x in s["items"]:
            n += 1
            for t in x.get("merge") or [x["tid"]]:
                cid[t] = f"{d['topic']}.{n:03d}"
                for m in draft[t]["members"]:
                    of[m] = cid[t]


def relink(text, me):
    """Working ids in a text become canon ids or source names."""
    if not isinstance(text, str):
        return text
    text = re.sub(r"\bT\d\d-\d\d-\d{3}\b", lambda m: cid.get(m[0], m[0]), text)

    def one(m):
        p = m[0]
        name = re.split(r" \(|; |:", arch[p]["title"])[0] if p in arch else p  # "Ilyakhov (YouTube): ..." -> "Ilyakhov"
        return f"{name} ({of[p]})" if of.get(p) and of[p] != me else name
    text = re.sub(r"\bP\d{4}\b", one, text)
    text = re.sub(r"(\b[^,;()]{4,70}?)((?:, | and |/)\1)+(?=[ ,.;:()]|$)", r"\1", text)
    return re.sub(r"(\b[^()]{4,60}) \(\1\)", r"\1", text)  # "Getting to Yes (Getting to Yes)"


canon, problems = [], []
for d in final:
    slug = re.sub(r"[^a-z0-9]+", "-", d["title"].lower()).strip("-")[:48].strip("-")
    name = f"{d['topic']}-{slug}.md"
    md = [f"# {d['topic']} {d['title']}", "", relink(d["intro"].strip(), None), ""]
    n = 0
    for k, s in enumerate(d["sections"], 1):
        md += [f"## {k}. {s['title']}", "", f"*{s['summary']}*", ""]
        for x in s["items"]:
            n += 1
            i, tids = f"{d['topic']}.{n:03d}", x.get("merge") or [x["tid"]]
            base = x if x.get("merge") else draft[tids[0]]
            e = {"id": i, "topic": d["topic"], "section": s["title"], "tier": x["tier"], "title": x.get("title") or draft[tids[0]]["title"]}
            e.update({f: base.get(f) for f in FIELDS})
            if x.get("merge"):
                e["terms"] = list(dict.fromkeys([*(e["terms"] or []), *(t for q in tids for t in draft[q].get("terms") or [])]))
                if not e["tensions"]:
                    e["tensions"] = " ".join(draft[q]["tensions"] for q in tids if draft[q].get("tensions")) or None
            for f in ("claim", "mechanism", "how", "limits", "tensions"):
                e[f] = relink(e[f], i)
            fix = dict(patch.get(i, {}))
            if "say" in fix:
                fix["say"] = {**(e["say"] or {}), **fix["say"]}
            e.update(fix)
            e.update(same_as=rel["dups"].get(i, {}).get("same_as"), see=rel["dups"].get(i, {}).get("see", []),
                     reconciled=[t["id"] for t in rel["tensions"] if i in t["entries"]], cases=[c for _, c in sorted(by_case[i], reverse=True)[:6]])
            mem = list(dict.fromkeys(m for q in tids for m in draft[q]["members"]))
            src = collections.Counter(arch[m]["title"] for m in mem)
            ev = collections.Counter(arch[m]["evidence"] for m in mem)
            tags = collections.Counter(t for m in mem for t in (arch[m].get("moments") or []))
            quotes = [q for t in tids for q in draft[t]["quote_ids"] if not arch[q]["quote"].startswith("[long")]
            e.update(members=mem, sources=dict(src.most_common()), evidence=dict(ev.most_common()), moments=[t for t, _ in tags.most_common(4)], quote=quotes[:1] and quotes[0] or None,
                     file=f"data/canon/{name}")
            at = len("\n".join(md).split("\n")) + 1
            md += [f"### {i} {e['title']} ({e['tier']})", "", f"**Rule.** {e['claim']}", "", f"**Why.** {e['mechanism']}", "", f"**How.** {e['how']}", ""]
            if e["limits"]:
                md += [f"**Limits.** {e['limits']}", ""]
            md += ["**When.**", *(f"- {w}" for w in e["when"]), ""]
            if e["say"]:
                md += ["**Say.**", *(f"- {l.upper()}: " + re.sub(r"\s*\n\s*", " / ", e["say"][l]) for l in ("en", "ru", "pl")), ""]
            if e["avoid"]:
                md += ["**Instead of.** " + re.sub(r"\s*\n\s*", " / ", e["avoid"]), ""]
            if e["tensions"]:
                md += [f"**Where the sources differ.** {e['tensions']}", ""]
            if e["same_as"] or e["see"] or e["reconciled"] or e["cases"]:
                md += [" ".join(x for x in (f"**The main entry for this idea is {e['same_as']}.**" if e["same_as"] else "", f"See also {', '.join(e['see'])}." if e["see"] else "",
                                            f"Contradictions: {', '.join(e['reconciled'])} in RECONCILIATION.md." if e["reconciled"] else "",
                                            f"Cases: {', '.join(e['cases'])}." if e["cases"] else "") if x), ""]
            md += [f"**Sources.** {'; '.join(k + (f' ({v})' if v > 1 else '') for k, v in src.most_common())}. Evidence: {', '.join(f'{k} {v}' for k, v in ev.most_common())}."
                   + (f" Also called: {', '.join(e['terms'][:5])}." if e["terms"] else ""), ""]
            if e["quote"]:
                md += [f"> {arch[e['quote']]['quote']}", f"> - {arch[e['quote']]['title']}, {arch[e['quote']]['where']}", ""]
            e.update(l0=at, l1=len("\n".join(md).split("\n")))
            if re.search(r"\bP\d{4}\b|\bT\d\d-\d\d-\d{3}\b", json.dumps([e[f] for f in FIELDS], ensure_ascii=False)):
                problems.append(f"{i}: a working id is left in the text")
            canon.append(e)
    text = "\n".join(md)
    for e in canon:
        if e["topic"] == d["topic"]:
            assert text.split("\n")[e["l0"] - 1].startswith(f"### {e['id']} "), e["id"]
    (OUT / name).write_text(text + "\n", encoding="utf-8")
    print(f"{d['topic']} {d['title']}: {n} entries, {dict(collections.Counter(e['tier'] for e in canon if e['topic'] == d['topic']))}")
(OUT / "canon.json").write_text("[\n" + ",\n".join(json.dumps(e, ensure_ascii=False) for e in canon) + "\n]\n", encoding="utf-8")
(OUT / "of-principle.json").write_text(json.dumps(of), encoding="utf-8")
(W / "cid.json").write_text(json.dumps(cid))
print(len(canon), "entries,", len(of), "of", len(arch), "principles inside;", len(problems), "problems", problems[:5])
