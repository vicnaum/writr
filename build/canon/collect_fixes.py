"""Step 9 of the canon: gather the corrections of all checks into build/canon/patches.json (kept in git; assemble.py applies them).

Order: accuracy check, check of the remarks on disagreements, language check, then the hand-made ones in build/canon/patches-own.json.
Also copies the duplicate list and the reconciliation index. Usage: python3 build/canon/collect_fixes.py"""
import json, pathlib, re

B = pathlib.Path(__file__).resolve().parent
W = B / "work"
read = lambda p: json.loads(p.read_text(encoding="utf-8")) if p.exists() else {}
ids = {e["id"] for e in json.loads((B.parents[1] / "data/canon/canon.json").read_text(encoding="utf-8"))}
out, n, bad = {}, {}, []
files = [W / f"audit/fix-{k}.json" for k in ("1", "2", "3", "t1", "t2", "t3", "t4", "t5")]
for p in files + [B / "patches-own.json"]:
    for i, x in read(p).items():
        if i not in ids or set(x) - {"title", "claim", "mechanism", "how", "limits", "tensions", "avoid", "when"}:
            bad.append((p.name, i, list(x)))
            continue
        out.setdefault(i, {}).update(x)
    n[p.name] = len(read(p))
for k in (1, 2, 3, 4):
    p = W / f"lang/fix-{k}.json"
    for i, x in read(p).items():
        if i not in ids or set(x) - {"en", "ru", "pl"}:
            bad.append((p.name, i, list(x)))
            continue
        out.setdefault(i, {}).setdefault("say", {}).update(x)
    n[f"lang {k}"] = len(read(p))
for i, x in read(W / "lang/fix-yo.json").items():  # spelling of the Russian sentences, made on the corrected text
    out.setdefault(i, {}).setdefault("say", {}).update(x)
by_id = {c["id"]: c for p in sorted((W / "cases/out").glob("??.json")) for c in json.loads(p.read_text(encoding="utf-8"))}
cases = {}
for l in ("pl", "ru"):
    for i, x in read(W / f"cases/fix-{l}.json").items():
        if by_id[i]["in_a_mail"]["lang"] != l or set(x) - {"mail", "situation"}:
            bad.append((l, i, list(x)))
            continue
        cases[i] = {"in_a_mail": {**by_id[i]["in_a_mail"], **x}}
(B / "patches-cases.json").write_text(json.dumps(cases, ensure_ascii=False, indent=0, sort_keys=True) + "\n", encoding="utf-8")
n["case mails"] = len(cases)
text = json.dumps(out, ensure_ascii=False, indent=0, sort_keys=True)
bad += [("long dash", m, "") for m in re.findall("[^\"]{20}[–—][^\"]{10}", text)[:5]]
(B / "patches.json").write_text(text + "\n", encoding="utf-8")
extra = {"dups": read(W / "reconcile/dups.json"), "tensions": read(W / "reconcile/tensions.json") or []}
KEEP = {"T09.166": ["T06.012"]}  # not merged after all: it holds a limit the other lacks (stay in writing where you need proof)
for i, see in KEEP.items():
    extra["dups"][i] = {"see": see}
(B / "relations.json").write_text(json.dumps(extra, ensure_ascii=False, indent=0) + "\n", encoding="utf-8")
print(len(out), "entries corrected;", n, "; duplicates", sum("same_as" in x for x in extra["dups"].values()), "; tensions", len(extra["tensions"]), "; refused:", bad[:8])
