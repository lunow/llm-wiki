#!/usr/bin/env bash
# Install (idempotently) the launchd agent that lints all registered wikis weekly.
# Run with --uninstall to remove it.
set -euo pipefail

LABEL="io.llm-wiki.weekly-lint"
PLIST="$HOME/Library/LaunchAgents/$LABEL.plist"
SCRIPT="$HOME/.claude/skills/wiki/scripts/weekly_lint.sh"

if [ "${1:-}" = "--uninstall" ]; then
  launchctl bootout "gui/$(id -u)" "$PLIST" 2>/dev/null || true
  rm -f "$PLIST"
  echo "Removed launchd job $LABEL."
  exit 0
fi

if [ ! -x "$SCRIPT" ]; then
  echo "error: $SCRIPT not found or not executable — is the wiki skill installed?" >&2
  exit 1
fi

mkdir -p "$HOME/Library/LaunchAgents" "$HOME/.claude/wiki"

cat > "$PLIST" <<EOF
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
  <key>Label</key><string>$LABEL</string>
  <key>ProgramArguments</key>
  <array>
    <string>/bin/zsh</string>
    <string>-lc</string>
    <string>"$SCRIPT"</string>
  </array>
  <key>StartCalendarInterval</key>
  <dict>
    <key>Weekday</key><integer>1</integer>
    <key>Hour</key><integer>9</integer>
    <key>Minute</key><integer>17</integer>
  </dict>
  <key>StandardOutPath</key><string>$HOME/.claude/wiki/launchd.log</string>
  <key>StandardErrorPath</key><string>$HOME/.claude/wiki/launchd.log</string>
</dict>
</plist>
EOF

launchctl bootout "gui/$(id -u)" "$PLIST" 2>/dev/null || true
launchctl bootstrap "gui/$(id -u)" "$PLIST"
echo "Installed launchd job $LABEL (Mondays 09:17 local; missed runs fire on next wake)."
