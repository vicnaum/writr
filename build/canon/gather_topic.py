# /// script
# requires-python = ">=3.11"
# dependencies = ["sentence-transformers>=3", "numpy", "scikit-learn"]
# ///
"""Step 3 of the canon: collect all drafts per topic into one input file for the finalizing agent.

The same idea often comes up in several batches, under different topics. So the drafts are compared by meaning first: close ones form a
group, the whole group goes to the topic most of it was filed under, and the file shows the group as a hint for merging.
Writes build/canon/work/final-in/T08.md and build/canon/work/drafts-all.json. Usage: uv run build/canon/gather_topic.py [distance, default 0.2]"""
import collections, json, pathlib, re, sys
import numpy as np
from sklearn.cluster import AgglomerativeClustering

W = pathlib.Path(__file__).resolve().parent / "work"
ROOT = W.parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
from searchlib import load_model

E, dropped = [], collections.Counter()
for f in sorted((W / "drafts").iterdir()):
    if re.fullmatch(r"T\d\d-\d\d\.json", f.name):
        d = json.loads(f.read_text(encoding="utf-8"))
        E += d["entries"]
        dropped.update(x["reason"] for x in d["dropped"])
src = {}
for l in open(ROOT / "data/archive/principles.jsonl", encoding="utf-8"):
    r = json.loads(l)
    src[r["id"]] = (r["title"], r["evidence"])
X = load_model().encode([f"{e['title']}. {e['claim']}" for e in E], batch_size=64, normalize_embeddings=True, show_progress_bar=False).astype(np.float32)
lab = AgglomerativeClustering(n_clusters=None, metric="cosine", linkage="average", distance_threshold=float(sys.argv[1]) if len(sys.argv) > 1 else 0.2).fit_predict(X)
groups = collections.defaultdict(list)
for i, l in enumerate(lab):
    groups[l].append(i)
by, moved = collections.defaultdict(list), 0
for g in groups.values():
    votes = collections.Counter()
    for i in g:
        votes[E[i]["topic"]] += 1 + 0.2 * len(E[i]["members"])
    t = votes.most_common(1)[0][0]
    moved += sum(E[i]["topic"] != t for i in g)
    by[t].append(g)
print(f"{len(E)} drafts, {len(groups)} groups, {sum(len(g) > 1 for g in groups.values())} of them with twins ({sum(len(g) for g in groups.values() if len(g) > 1)} drafts), "
      f"{moved} drafts moved to the topic of their twins")
(W / "final-in").mkdir(exist_ok=True)
(W / "drafts-all.json").write_text(json.dumps({e["tid"]: e for e in E}, ensure_ascii=False), encoding="utf-8")


def show(e):
    s = collections.Counter(src[m][0] for m in e["members"])
    ev = collections.Counter(src[m][1] for m in e["members"])
    f = [f"### {e['tid']} {e['title']}", f"- claim: {e['claim']}", f"- mechanism: {e['mechanism']}", f"- how: {e['how']}", f"- limits: {e['limits'] or '-'}",
         f"- when: {' / '.join(e['when'])}", f"- say: {e['say']['en'] if e['say'] else '-'}"]
    f += [f"- {k}: {e[k] if isinstance(e[k], str) else ', '.join(e[k])}" for k in ("avoid", "terms", "tensions") if e.get(k)]
    return f + [f"- support: {len(e['members'])} principles, {len(s)} sources ({'; '.join(f'{k} {v}' for k, v in s.most_common(5))}); {', '.join(f'{k} {v}' for k, v in ev.most_common())}", ""]


for t in sorted(by):
    C = np.stack([X[g].mean(0) for g in by[t]])
    C /= np.linalg.norm(C, axis=1, keepdims=True)
    left, order = set(range(len(C))), [int(np.argmax([len(g) for g in by[t]]))]
    left.discard(order[0])
    while left:  # neighbours next to each other
        c = np.array(sorted(left))
        k = int(c[np.argmax(C[c] @ C[order[-3:]].mean(0))])
        order.append(k)
        left.discard(k)
    n = sum(map(len, by[t]))
    f = [f"# {t}: {n} draft entries", ""]
    for k in order:
        g = by[t][k]
        if len(g) > 1:
            f += [f"## close to each other ({len(g)}): merge what is the same idea", ""]
        for i in g:
            f += show(E[i])
        if len(g) > 1:
            f += ["## end of the group", ""]
    (W / f"final-in/{t}.md").write_text("\n".join(f), encoding="utf-8")
    print(t, n, "drafts in", len(by[t]), "groups,", sum(len(x.split()) for x in f), "words")
print("dropped:", dict(dropped))
