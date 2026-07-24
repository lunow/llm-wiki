#!/usr/bin/env bash
# Weekly lint of all registered LLM-wikis. Invoked by launchd (io.llm-wiki.weekly-lint).
set -uo pipefail

REGISTRY="$HOME/.claude/wiki/registry.md"
LOG="$HOME/.claude/wiki/weekly-lint.log"

[ -f "$REGISTRY" ] || exit 0
mkdir -p "$(dirname "$LOG")"

CLAUDE="$(command -v claude || true)"
if [ -z "$CLAUDE" ]; then
  for c in "$HOME/.claude/local/claude" /opt/homebrew/bin/claude /usr/local/bin/claude; do
    if [ -x "$c" ]; then CLAUDE="$c"; break; fi
  done
fi
if [ -z "$CLAUDE" ]; then
  echo "$(date -u +%Y-%m-%dT%H:%M:%SZ) claude binary not found" >> "$LOG"
  exit 1
fi

PROMPT='Invoke the wiki skill Lint workflow for every wiki listed in ~/.claude/wiki/registry.md: for each row whose path exists, cd to its parent folder and run /wiki lint; update the Last lint column in the registry. Remove rows whose paths no longer exist and mention that in your summary.'

echo "=== $(date -u +%Y-%m-%dT%H:%M:%SZ) weekly lint run ===" >> "$LOG"
"$CLAUDE" -p "$PROMPT" --permission-mode acceptEdits >> "$LOG" 2>&1
echo "=== exit $? ===" >> "$LOG"
