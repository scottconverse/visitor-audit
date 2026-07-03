# visitor-audit installer — copies the skill into ~/.claude/skills/visitor-audit
# Usage: iwr -useb https://raw.githubusercontent.com/scottconverse/visitor-audit/main/install.ps1 | iex
$ErrorActionPreference = "Stop"
$raw = "https://raw.githubusercontent.com/scottconverse/visitor-audit/main"
$dest = Join-Path $HOME ".claude\skills\visitor-audit"
New-Item -ItemType Directory -Force (Join-Path $dest "scripts") | Out-Null
Invoke-WebRequest -UseBasicParsing "$raw/SKILL.md" -OutFile (Join-Path $dest "SKILL.md")
Invoke-WebRequest -UseBasicParsing "$raw/scripts/check_links.py" -OutFile (Join-Path $dest "scripts\check_links.py")
Write-Host "visitor-audit installed to $dest"
Write-Host "Try it: tell Claude 'run a visitor audit' or 'is this actually done?'"
