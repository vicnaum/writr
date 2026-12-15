"""Shared by scripts/search.py, build/index.py and build/eval/search_eval.py: the records, the model, the ranking.

Search is hybrid: meaning (BAAI/bge-m3 vectors, one space for English, Russian, Polish and 100 other languages) plus words (BM25 on
word stems), joined by reciprocal rank. Groups: rules, ready lines and model messages from the chapters; lines, examples and
principles from the archive; passages from the books. The canon is the merged, ordered form of the principles.
"""
import hashlib, itertools, json, math, pathlib, pickle, re, sys
from collections import Counter, defaultdict
from importlib.util import find_spec

ROOT = pathlib.Path(__file__).resolve().parents[1]
DATA, INDEX = ROOT / "data", ROOT / "data/index"
MODEL = "BAAI/bge-m3"
GROUPS = ["rules", "canon", "ready", "models", "cases", "lines", "examples", "principles", "books"]
IDS = r"\[[PLE]\d{4}(?: [PLE]\d{4})*\]"  # source ids in the chapters; other [brackets] are gaps to fill in
sys.path.insert(0, str(ROOT / "build"))


def jsonl(path):
    with open(path, encoding="utf-8") as f:
        return [json.loads(l) for l in f]


def rules():
    """The numbered rules of the 13 chapters, with line numbers and the principle ids they cite."""
    out = []
    for p in sorted((ROOT / "chapters").glob("*.md")):
        lines = p.read_text(encoding="utf-8").split("\n")
        title = lines[0].lstrip("# ").strip()
        starts = [i for i, l in enumerate(lines) if re.match(r"^\*\*\d+\. ", l)]
        for k, i in enumerate(starts):
            end = next((j for j in range(i + 1, len(lines)) if re.match(r"^(\*\*\d+\. |#+ )", lines[j])), len(lines))
            text = re.sub(r"\s+", " ", " ".join(lines[i:end])).strip()
            out.append({"id": f"{p.stem[:2]}.{re.match(r'..(.*?)[.]', text)[1]}", "file": f"chapters/{p.name}", "l0": i + 1, "l1": end,
                        "title": title, "text": re.sub(r"\*\*|" + IDS, "", text), "cites": re.findall(r"\b[PLE]\d{4}\b", text)})
    return out


def ready():
    """The chapters' proofread wording: table rows (one record per row, with its EN / RU / PL versions) and worked messages."""
    rows, models = [], []
    for p in sorted((ROOT / "chapters").glob("*.md")):
        lines = p.read_text(encoding="utf-8").split("\n")
        title, part, head, cols = lines[0].lstrip("# ").strip(), "", "", []
        for n, ln in enumerate(lines, 1):
            if ln.startswith("## "):
                part, head = ln[3:].strip(), ""
            elif ln.startswith("### "):
                head = ln[4:].strip()
                if part == "Worked messages":
                    a = next(i for i in range(n, len(lines)) if lines[i].startswith("```"))
                    b = next(i for i in range(a + 1, len(lines)) if lines[i].startswith("```"))
                    lang = "pl" if "Polish" in head else "ru" if "Russian" in head else "en"
                    note = " ".join(x for x in itertools.takewhile(lambda x: not x.startswith(("#", "```", "|")), lines[b + 1:b + 6]) if x.strip())
                    models.append({"id": f"{p.stem[:2]}:{n}", "file": f"chapters/{p.name}", "l0": n, "l1": b + 1, "lang": lang, "title": head,
                                   "text": "\n".join(lines[a + 1:b]), "note": note, "embed": f"{title}: {head}. {note}", "when": [" ".join(lines[a + 1:b])[:700]],
                                   "words": " ".join([title, head, note, *lines[a + 1:b]])})
            elif ln.startswith("|"):
                cells = [c.strip() for c in ln.strip("|").split("|")]
                if cells[:3] == ["EN", "RU", "PL"]:
                    cols = ["en", "ru", "pl"]
                elif not ln.startswith("|--") and cols and len(cells) >= 3 and part == "Lines":
                    say = {c: re.sub(" ?" + IDS, "", x) for c, x in zip(cols, cells) if x and x != "-"}
                    rows.append({"id": f"{p.stem[:2]}:{n}", "file": f"chapters/{p.name}", "l0": n, "say": say, "title": head or title,
                                 "embed": f"{title}: {head}. {say.get('en') or next(iter(say.values()), '')}", "words": " ".join([title, head, *say.values()])})
            elif ln.strip():
                cols = []
    return rows, models


def records(public=False):
    """All searchable records by group. `embed` is the text that gets a vector, `words` the text for BM25. `when` is a list of typical
    situations: each gets its own vector, and the best of them counts. public=True: only what a fresh clone has (no books, short archive)."""
    full = DATA / "archive-full"
    arch = full if (full / "phrasings.jsonl").exists() and not public else DATA / "archive"
    g = {"rules": rules(), "canon": [], "cases": [], "lines": [], "examples": [], "principles": [], "books": []}
    g["ready"], g["models"] = ready()
    g = {k: g[k] for k in GROUPS}
    when = json.loads((DATA / "rule-situations.json").read_text(encoding="utf-8"))
    for r in g["rules"]:
        r["embed"], r["when"] = f"{r['title']}. {r['text']}", when.get(r["id"], [])
        r["words"] = " ".join([r["embed"], *r["when"]])
    if (DATA / "canon/canon.json").exists():
        for r in json.loads((DATA / "canon/canon.json").read_text(encoding="utf-8")):
            if r.get("same_as"):
                continue  # the same idea has its main entry in another topic
            r["tags"] = r["moments"]
            r["embed"] = f"{r['title']}. {r['claim']} {r['mechanism']}"
            r["words"] = " ".join([r["embed"], r["how"], *r["when"], *(r["terms"] or []), *((r["say"] or {}).values())])
            r["prior"] = {"core": 1.1, "standard": 1.0, "niche": 0.85}[r["tier"]]
            g["canon"].append(r)
    if (DATA / "cases/cases.json").exists():
        for r in json.loads((DATA / "cases/cases.json").read_text(encoding="utf-8")):
            if r["grade"] != "C":
                m = r["in_a_mail"]
                r["embed"], r["when"] = f"{r['title']}. {r['scene']}", [m["situation"], r["move"]]
                r["words"] = " ".join([r["embed"], r["analysis"], r["move"], m["situation"], m["mail"]])
                r["prior"] = 1.1 if r["grade"] == "A" else 1.0
                g["cases"].append(r)
    for r in jsonl(arch / "phrasings.jsonl"):
        r["tags"] = [r["moment"]]
        r["embed"] = r["use_when"]  # only the situation: with the line's own words in the vector the search finds look-alikes (45% vs 56%)
        r["words"] = " ".join(r.get(k) or "" for k in ("use_when", "line", "instead", "adapted"))
        g["lines"].append(r)
    for r in jsonl(arch / "examples.jsonl"):
        r["tags"] = r.get("moments") or []
        r["embed"] = f"{r['situation']} {r.get('what_happened') or ''} Lesson: {r['lesson']}"
        r["words"] = " ".join([r["embed"], r.get("before") or "", r.get("after") or ""])
        g["examples"].append(r)
    for r in jsonl(arch / "principles.jsonl"):
        r["tags"] = r.get("moments") or []
        r["embed"] = " ".join(x for x in (r["claim"], r.get("mechanism"), r["how"]) if x)
        g["principles"].append(r)
    if (DATA / "books").exists() and not public:
        from book_map import passages
        used = defaultdict(list)  # places where the readers of the books found something useful
        if (DATA / "locations.json").exists():
            for stem, n in json.loads((DATA / "locations.json").read_text()).values():
                used[stem].append(n)
        for p in sorted((DATA / "books").glob("*.md")):
            for r in passages(p):
                r["embed"] = " - ".join(x for x in (r["book"], r["chapter"], r["section"]) if x) + ". " + r["text"]
                r["prior"] = 1.0 if any(r["l0"] <= n <= r["l1"] for n in used[p.stem]) else 0.6
                g["books"].append(r)
    for rows in g.values():
        for r in rows:
            r["h"] = [hashlib.sha1(x.encode()).hexdigest()[:16] for x in (r["embed"], *r.get("when", []))]
    return g


def stems(s):
    """Lower-cased word beginnings: crude, but it joins the many endings of Russian and Polish words."""
    ws = re.findall(r"[^\W_]+", s.lower().replace("ё", "е"))
    return [w if len(w) < 5 else w[:max(4, len(w) - (3 if len(w) > 7 else 2))] for w in ws if len(w) > 2]


class BM25:
    def __init__(self, docs, k1=1.4, b=0.6):
        self.post, lens = defaultdict(list), []
        for i, d in enumerate(docs):
            c = Counter(stems(d))
            lens.append(sum(c.values()) or 1)
            for w, n in c.items():
                self.post[w].append((i, n))
        avg, self.k1 = sum(lens) / max(1, len(lens)), k1
        self.norm, self.n = [k1 * (1 - b + b * l / avg) for l in lens], len(docs)

    def scores(self, q):
        s = defaultdict(float)
        for w in set(stems(q)):
            p = self.post.get(w, ())
            if p and len(p) < self.n * 0.25:
                idf = math.log(1 + (self.n - len(p) + 0.5) / (len(p) + 0.5))
                for i, n in p:
                    s[i] += idf * n * (self.k1 + 1) / (n + self.norm[i])
        return s


def prepared():
    """Records and word indexes. Rereading all the texts takes about 10 seconds, so the result is cached until a source file changes."""
    src = [p for d, g in (("chapters", "*.md"), ("data/archive", "*.jsonl"), ("data/archive-full", "*.jsonl"), ("data/books", "*.md"),
                          ("scripts", "searchlib.py"), ("data", "locations.json"), ("data/canon", "canon.json"), ("data/cases", "cases.json"), ("data", "rule-situations.json"), ("build", "book_map.py")) for p in sorted((ROOT / d).glob(g))]
    key = hashlib.sha1(repr([(str(p.relative_to(ROOT)), p.stat().st_size, p.stat().st_mtime_ns) for p in src]).encode()).hexdigest()
    cache = INDEX / "cache.pickle"
    try:
        with open(cache, "rb") as f:
            if pickle.load(f) == key:
                return pickle.load(f)
    except (OSError, EOFError, pickle.UnpicklingError, AttributeError):
        pass
    g = records()
    out = g, {k: BM25([r.get("words") or r["embed"] for r in rows]) for k, rows in g.items()}
    INDEX.mkdir(parents=True, exist_ok=True)
    with open(cache, "wb") as f:
        pickle.dump(key, f)
        pickle.dump(out, f, protocol=5)
    return out


class Search:
    """Loads records and vectors. Without vectors (or without the model) it still works on words alone."""

    def __init__(self, words_only=False):
        self.g, self.bm = prepared()
        self.X, self.why = None, "" if words_only else "no meaning index yet, build it with: bash setup.sh"
        if not words_only and (INDEX / "vectors.npy").exists():
            if not (find_spec("numpy") and find_spec("sentence_transformers")):
                self.why = "started without the model, for search by meaning use: uv run scripts/search.py"
                return
            import numpy as np
            keys = {h: i for i, h in enumerate(json.loads((INDEX / "keys.json").read_text()))}
            vec = np.load(INDEX / "vectors.npy", mmap_mode="r")
            self.missing = sum(h not in keys for rows in self.g.values() for r in rows for h in r["h"])
            self.X = {}
            for k, rows in self.g.items():
                at = [(i, keys[h]) for i, r in enumerate(rows) for h in r["h"] if h in keys]
                a, b = zip(*at) if at else ((), ())
                self.X[k] = np.array(a, dtype=int), np.array(vec[list(b)], dtype=np.float32).reshape(len(b), vec.shape[1])

    def meaning(self, group, q):
        """Closeness of a query vector to each record: the best of the record's vectors."""
        import numpy as np
        owner, X = self.X[group]
        s = np.full(len(self.g[group]), -1.0, dtype=np.float32)
        np.maximum.at(s, owner, X @ q)
        return s

    def embed(self, queries):
        if not hasattr(self, "model"):
            self.model = load_model()
        return self.model.encode(list(queries), normalize_embeddings=True, show_progress_bar=False)

    def rank(self, group, queries, qv=None, k=8, ok=None, depth=60, w_vec=1.0, w_bm=0.3):
        """Every query gives a meaning list and a word list; the lists are added up by reciprocal rank."""
        rows, fused = self.g[group], defaultdict(float)
        allowed = [i for i, r in enumerate(rows) if not ok or ok(r)]
        allow = set(allowed)
        for j, q in enumerate(queries):
            if qv is not None and self.X is not None and w_vec:
                import numpy as np
                s = self.meaning(group, qv[j])
                if len(allowed) < len(rows):
                    mask = np.full(len(rows), -9.0, dtype=np.float32)
                    mask[allowed] = 0
                    s = s + mask
                for r, i in enumerate(np.argsort(-s)[:depth]):
                    if i in allow:
                        fused[int(i)] += w_vec / (30 + r)
            if w_bm:
                bs = self.bm[group].scores(q)
                for r, i in enumerate(sorted((i for i in bs if i in allow), key=lambda i: -bs[i])[:depth]):
                    fused[i] += w_bm / (30 + r)
        return [rows[i] for i in sorted(fused, key=lambda i: -fused[i] * rows[i].get("prior", 1))[:k]]


def load_model():
    import torch
    from sentence_transformers import SentenceTransformer
    dev = "mps" if torch.backends.mps.is_available() else "cuda" if torch.cuda.is_available() else "cpu"
    m = SentenceTransformer(MODEL, device=dev, model_kwargs={} if dev == "cpu" else {"torch_dtype": torch.float16})
    m.max_seq_length = 768
    return m
