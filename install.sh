#!/usr/bin/env bash
# Symlink this repo's skill into ~/.claude/skills/wiki so /wiki works globally.
set -euo pipefail

REPO_DIR="$(cd "$(dirname "$0")" && pwd)"
TARGET="$HOME/.claude/skills/wiki"

mkdir -p "$HOME/.claude/skills"

if [ -L "$TARGET" ]; then
  rm "$TARGET"
elif [ -e "$TARGET" ]; then
  echo "error: $TARGET exists and is not a symlink — remove it first." >&2
  exit 1
fi

ln -s "$REPO_DIR/skill" "$TARGET"
echo "Installed: $TARGET -> $REPO_DIR/skill"
