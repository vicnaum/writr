#!/bin/bash
# writr setup: build the search index, link the skill into Claude Code, create the private folder. Safe to run again.
#   bash setup.sh             with uv (https://docs.astral.sh/uv/): search by meaning, in any language. Downloads the prebuilt vectors
#                             from the GitHub release (41 MB) and a 2.3 GB model once; computes only texts changed since the release
#   bash setup.sh --no-model  Python 3 only: search by words
set -e
cd "$(dirname "$0")"
HERE="$(pwd)"

echo "1/5 checking Python and the knowledge base..."
command -v python3 >/dev/null || { echo "    python3 is missing: install it first"; exit 1; }
python3 scripts/search.py --words --only lines --k 1 "deadline friday" >/dev/null && echo "    search OK"
printf 'Hello,\n\ncould you send the file by Friday?\n' | python3 scripts/lint.py --lang en >/dev/null && echo "    checker OK"

echo "2/5 book layer (optional)..."
if ls data/books/*.md >/dev/null 2>&1; then echo "    $(ls data/books/*.md | wc -l | tr -d ' ') books installed"
else echo "    no books on this machine - the skill works without them (see README, Plugging in the books)"; fi

echo "3/5 search by meaning..."
if [ "${1:-}" = "--no-model" ]; then echo "    skipped (--no-model): search works by words"
elif ! command -v uv >/dev/null; then echo "    uv is missing: search works by words only. Install uv (https://docs.astral.sh/uv/) and run this again"
else
  bash scripts/fetch_index.sh || echo "    no prebuilt vectors: all texts are embedded on this machine (slow on CPU)"
  uv run build/index.py
fi

echo "4/5 private folder..."
PRIV="${WRITR_HOME:-$HOME/.writr}"
mkdir -p "$PRIV/recipients" "$PRIV/emails"
[ -e "$PRIV/lessons.md" ] || printf '# Lessons - my corrections (read before every message; newest last)\n' > "$PRIV/lessons.md"
echo "    $PRIV"

echo "5/5 linking the skill..."
mkdir -p ~/.claude/skills
LINK="$HOME/.claude/skills/writr"
if [ -L "$LINK" ] || [ -e "$LINK" ]; then
  target="$(readlink "$LINK" 2>/dev/null || echo "$LINK (not a symlink)")"
  if [ "$target" = "$HERE" ]; then echo "    skill link OK -> $target"
  else echo "    NOTE: $LINK already exists -> $target (left alone; /writr uses THAT copy). To use this one: ln -sfn \"$HERE\" $LINK"; fi
else
  ln -s "$HERE" "$LINK" && echo "    linked $LINK -> $HERE"
fi
echo "Done. Start a new Claude Code session and run /writr."
