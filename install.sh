#!/usr/bin/env bash
# visitor-audit installer — copies the skill into ~/.claude/skills/visitor-audit
# Usage: curl -fsSL https://raw.githubusercontent.com/scottconverse/visitor-audit/main/install.sh | bash
set -euo pipefail
RAW="https://raw.githubusercontent.com/scottconverse/visitor-audit/main"
DEST="$HOME/.claude/skills/visitor-audit"
mkdir -p "$DEST/scripts"
curl -fsSL "$RAW/SKILL.md" -o "$DEST/SKILL.md"
curl -fsSL "$RAW/scripts/check_links.py" -o "$DEST/scripts/check_links.py"
echo "visitor-audit installed to $DEST"
echo "Try it: tell Claude 'run a visitor audit' or 'is this actually done?'"
