#!/bin/bash
# writr setup: link the skill into Claude Code and create the private folder. Needs only Python 3; safe to run again.
#   bash setup.sh
set -e
cd "$(dirname "$0")"
HERE="$(pwd)"

echo "1/4 checking Python and the knowledge base..."
command -v python3 >/dev/null || { echo "    python3 is missing: install it first"; exit 1; }
python3 scripts/find.py --kind lines --n 1 "deadline friday" >/dev/null && echo "    search OK"
printf 'Hello,\n\ncould you send the file by Friday?\n' | python3 scripts/lint.py --lang en >/dev/null && echo "    checker OK"

echo "2/4 book layer (optional)..."
if ls data/books/*.md >/dev/null 2>&1; then echo "    $(ls data/books/*.md | wc -l | tr -d ' ') books installed"
else echo "    no books on this machine - the skill works without them (see README, Plugging in the books)"; fi

echo "3/4 private folder..."
PRIV="${WRITR_HOME:-$HOME/.writr}"
mkdir -p "$PRIV/recipients" "$PRIV/emails"
[ -e "$PRIV/lessons.md" ] || printf '# Lessons - my corrections (read before every message; newest last)\n' > "$PRIV/lessons.md"
echo "    $PRIV"

echo "4/4 linking the skill..."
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
