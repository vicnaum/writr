#!/bin/bash
# Download the prebuilt meaning vectors of the public texts (rules, canon, cases, archive; never the books) from the GitHub release,
# so that setup computes only what changed since the release. build/index.py then merges them into data/index/.
#   bash scripts/fetch_index.sh    does nothing when the index already holds every public text
# Publishing a new one: uv run build/index.py --pack, then the gh command it prints.
set -e
cd "$(dirname "$0")/.."
REL=index-bge-m3-v1   # the GitHub release with index-core.tar.gz
missing=$(python3 -c 'import sys, json, pathlib; sys.path.insert(0, "scripts"); from searchlib import records
k = pathlib.Path("data/index/keys.json"); have = set(json.loads(k.read_text())) if k.exists() else set()
print(sum(h not in have for rows in records(public=True).values() for r in rows for h in r["h"]))')
[ "$missing" = 0 ] && { echo "    the index already holds all public texts"; exit 0; }
OUT=data/index/import/release
mkdir -p "$OUT"
curl -fsSL "https://github.com/vicnaum/writr/releases/download/$REL/index-core.tar.gz" -o "$OUT.tar.gz" ||
  { echo "    could not download release $REL"; rm -f "$OUT.tar.gz"; exit 1; }
tar -xzf "$OUT.tar.gz" -C "$OUT" vectors.npy keys.json meta.json && rm "$OUT.tar.gz"
echo "    downloaded the prebuilt vectors of release $REL ($missing public texts were missing)"
