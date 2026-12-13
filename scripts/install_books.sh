#!/bin/bash
# Install the optional, private book layer from a zip or a folder. Nothing to index: search finds it right away.
# Zip layout (any top folder): books/*.md = book texts, archive-full/*.jsonl = the archive with full sample letters.
# Usage: bash scripts/install_books.sh /path/to/writr-books.zip
set -e
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
SRC="${1:?usage: bash scripts/install_books.sh <writr-books.zip | folder>}"
[ -e "$SRC" ] || { echo "not found: $SRC"; exit 1; }
mkdir -p "$ROOT/data/books" "$ROOT/data/archive-full"
if [ -d "$SRC" ]; then
  find "$SRC" -type f -name '*.md' ! -iname 'readme*' -exec cp {} "$ROOT/data/books/" \;
  find "$SRC" -type f -name '*.jsonl' -exec cp {} "$ROOT/data/archive-full/" \;
else
  unzip -joq "$SRC" '*.md' -x '__MACOSX/*' -d "$ROOT/data/books" 2>&1 | grep -v '^caution: excluded' || true
  unzip -joq "$SRC" '*.jsonl' -x '__MACOSX/*' -d "$ROOT/data/archive-full" 2>&1 | grep -vE '^caution:' || true
fi
n=$(ls "$ROOT/data/books"/*.md 2>/dev/null | wc -l | tr -d ' ')
a=$(ls "$ROOT/data/archive-full"/*.jsonl 2>/dev/null | wc -l | tr -d ' ')
[ "$n" -gt 0 ] || { echo "no .md files found in $SRC"; exit 1; }
[ "$a" = 3 ] && echo "full archive installed" || echo "no full archive in there: search keeps using the public one"
echo "Book layer installed: $n texts in data/books/. Try: python3 scripts/find.py --kind books \"late payment reminder\""
