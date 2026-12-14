# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy", "scikit-learn"]
# ///
"""Step 1 of the canon: group the principles by meaning and cut them into batches for the drafting agents.

Vectors come from data/index (build/index.py). Clusters: average linkage, cosine distance. A cluster goes to the topic most of its
members belong to; whole clusters are packed into batches of about --max principles, similar clusters next to each other.
Usage: uv run build/canon/cluster.py THRESHOLD [--max 280] [--write] [--show N]
Writes build/canon/work/batches/<topic>-NN.md and build/canon/work/batches.json
"""
import collections, json, pathlib, sys
import numpy as np
from sklearn.cluster import AgglomerativeClustering

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
from searchlib import INDEX, records

TOPICS = {
    "T01": ("Stance: the reader, respect, tone, and when not to write", []),
    "T02": ("Openings, subject lines, thanks and closings", ["opening", "greeting-signoff", "subject-line", "thanks"]),
    "T03": ("Facts, worries, expectations and ways out", ["observation", "worry", "courteous-given", "face-saving"]),
    "T04": ("Questions and their side of the story", ["question", "their-version"]),
    "T05": ("Requests, tasks, persuasion and shared goals", ["request", "assign-task", "shared-goal", "offer-help"]),
    "T06": ("Deadlines, commitments and follow-ups", ["deadline", "follow-up", "meeting-recap"]),
    "T07": ("Complaints and escalation", ["complain", "escalate"]),
    "T08": ("Money and negotiation", ["money", "negotiate"]),
    "T09": ("No, limits, disagreement and rudeness", ["say-no", "boundary", "disagree", "answer-rudeness"]),
    "T10": ("Bad news, own mistakes, answering complaints", ["bad-news", "own-mistake", "answer-complaint"]),
    "T11": ("Feedback and praise", ["feedback"]),
    "T12": ("Strangers, chat and meetings", ["cold-message", "chat", "meeting-prep"]),
    "T13": ("Clear style and editing", ["editing"])}
OF = {m: t for t, (_, ms) in TOPICS.items() for m in ms}

args = sys.argv[1:]
opt = lambda n, d: int(args[args.index(n) + 1]) if n in args else d
thr, MAX = float(args[0]), opt("--max", 280)
P = records()["principles"]
keys = {h: i for i, h in enumerate(json.loads((INDEX / "keys.json").read_text()))}
X = np.load(INDEX / "vectors.npy")[[keys[r["h"][0]] for r in P]].astype(np.float32)
lab = AgglomerativeClustering(n_clusters=None, metric="cosine", linkage="average", distance_threshold=thr).fit_predict(X)
groups = collections.defaultdict(list)
for i, l in enumerate(lab):
    groups[l].append(i)
G = list(groups.values())
src = lambda i: P[i]["title"]
print(f"threshold {thr}: {len(G)} clusters, {sum(len(g) == 1 for g in G)} single, {sum(len({src(i) for i in g}) >= 3 for g in G)} with 3+ sources, largest {max(map(len, G))}")


def topic(g):
    """Votes of the labels: an entry's first label counts most, and 'editing' only wins if nothing else does."""
    v = collections.Counter()
    for i in g:
        for k, m in enumerate(P[i]["tags"]):
            v[OF.get(m, "T01")] += (1.0, 0.6, 0.4)[min(k, 2)] * (0.6 if m == "editing" else 1)
    return v.most_common(1)[0][0] if v else "T01"


by = collections.defaultdict(list)
for g in G:
    by[topic(g)].append(g)
for t in sorted(by):
    print(t, f"{sum(map(len, by[t])):5} principles {len(by[t]):5} clusters  {TOPICS[t][0]}")
if "--show" in args:
    for g in sorted(G, key=len, reverse=True)[:opt("--show", 5)]:
        print(f"\n--- {len(g)}, {topic(g)}")
        for i in g[:7]:
            print(f"  [{src(i)[:24]}] {P[i]['claim'][:130]}")
if "--write" in args:
    out = ROOT / "build/canon/work/batches"
    out.mkdir(parents=True, exist_ok=True)
    short = lambda s, n: (s or "").replace("\n", " ").strip()[:n]
    index = []
    for t in sorted(by):
        C = np.stack([X[g].mean(0) for g in by[t]])
        C /= np.linalg.norm(C, axis=1, keepdims=True)
        n = max(1, round(sum(map(len, by[t])) / MAX))
        # order clusters along a chain of nearest neighbours, so that one batch holds related ones
        left, order = set(range(len(C))), [int(np.argmax([len(g) for g in by[t]]))]
        left.discard(order[0])
        while left:
            c = np.array(sorted(left))
            k = int(c[np.argmax(C[c] @ (C[order[-1]] + 0.5 * C[order[-5:]].mean(0)))])
            order.append(k)
            left.discard(k)
        target, parts, cur = sum(map(len, by[t])) / n, [], []
        for k in order:
            cur.append(by[t][k])
            if sum(map(len, cur)) >= target and len(parts) < n - 1:
                parts.append(cur)
                cur = []
        if cur:
            parts.append(cur)
        for b, cs in enumerate(parts, 1):
            bid = f"{t}-{b:02d}"
            f = [f"# Batch {bid}: {TOPICS[t][0]}", "", f"{sum(map(len, cs))} principles in {len(cs)} clusters", ""]
            for c, g in enumerate(cs, 1):
                f.append(f"## cluster {c}: {len(g)} items, {len({src(i) for i in g})} sources")
                for i in g:
                    r = P[i]
                    f.append(f"- {r['id']} [{r['title'][:34]} / {r['evidence']} / {', '.join(r['tags'][:4])}] {r['claim']} WHY: {short(r['mechanism'], 260)} HOW: {short(r['how'], 300)}"
                             + (f" LIMITS: {short(r['limits'], 200)}" if r.get("limits") else "") + (f" TERM: {r['term']}" if r.get("term") else "")
                             + (f" CLASH WITH OUR STYLE: {short(r['conflicts_with_style'], 200)}" if r.get("conflicts_with_style") else ""))
                f.append("")
            (out / f"{bid}.md").write_text("\n".join(f), encoding="utf-8")
            index.append({"batch": bid, "principles": sum(map(len, cs)), "clusters": len(cs), "words": sum(len(x.split()) for x in f)})
    (ROOT / "build/canon/work/batches.json").write_text(json.dumps(index, indent=1))
    for x in index:
        print(x)
