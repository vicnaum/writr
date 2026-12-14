"""Check a draft of the canon against its batch. Usage: python3 build/canon/check_draft.py T08-01 [more batches]"""
import json, pathlib, re, sys
from collections import Counter

W = pathlib.Path(__file__).resolve().parent / "work"
bad = False
for b in sys.argv[1:]:
    ids = re.findall(r"^- (P\d{4}) ", (W / f"batches/{b}.md").read_text(encoding="utf-8"), re.M)
    try:
        d = json.loads((W / f"drafts/{b}.json").read_text(encoding="utf-8"))
    except Exception as e:
        print(b, "cannot be read:", e)
        bad = True
        continue
    out, seen = [], Counter(x["id"] for x in d.get("dropped", []))
    for e in d["entries"]:
        t = e.get("tid", "?")
        seen.update(e.get("members", []))
        out += [f"{t}: missing {k}" for k in ("tid", "topic", "title", "claim", "mechanism", "how", "members", "quote_ids") if not e.get(k)]
        out += [f"{t}: field {k} is absent (use null)" for k in ("limits", "say", "avoid", "tensions", "terms") if k not in e]
        if not re.fullmatch(r"T(0[1-9]|1[0-3])", e.get("topic", "")):
            out.append(f"{t}: topic {e.get('topic')}")
        w = e.get("when") or []
        if len(w) != 4 or any(len(x.split()) > 24 for x in w):
            out.append(f"{t}: when needs 4 situations of under 20 words")
        if e.get("say") and (set(e["say"]) != {"en", "ru", "pl"} or not all(e["say"].values())):
            out.append(f"{t}: say needs en, ru and pl, or null")
        if set(e.get("quote_ids", [])) - set(e.get("members", [])):
            out.append(f"{t}: quote_ids outside members")
        if re.search("[–—]", json.dumps(e, ensure_ascii=False)):
            out.append(f"{t}: long dash")
    out += [f"tid twice: {t}" for t, n in Counter(e.get("tid") for e in d["entries"]).items() if n > 1]
    for name, x in (("missing", [i for i in ids if not seen[i]]), ("used twice", [i for i, n in seen.items() if n > 1]), ("not in this batch", [i for i in seen if i not in ids])):
        if x:
            out.append(f"{name} ({len(x)}): {' '.join(x[:30])}")
    bad |= bool(out)
    n = [len(e["members"]) for e in d["entries"]]
    print(f"{b}: " + ("\n  ".join(["PROBLEMS", *out[:40]]) if out else "OK") + f" - {len(ids)} principles -> {len(n)} entries "
          f"({sum(x == 1 for x in n)} with one member, largest {max(n)}), {len(d.get('dropped', []))} dropped {dict(Counter(x['reason'] for x in d.get('dropped', [])))}")
sys.exit(bad)
