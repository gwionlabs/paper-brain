# Install the paper-brain skill for the AI tools on this Windows computer.
#   powershell -ExecutionPolicy Bypass -File install.ps1            # all tools
#   powershell -ExecutionPolicy Bypass -File install.ps1 claude     # only one: claude | codex | copilot
# Safe to run again: it replaces the installed copy (your brains are never touched).
param([string]$Which = "all")
$ErrorActionPreference = "Stop"
$Here  = Split-Path -Parent $MyInvocation.MyCommand.Path
$Skill = Join-Path $Here "skills\paper-brain"

$py = Get-Command python -ErrorAction SilentlyContinue
if (-not $py) { $py = Get-Command py -ErrorAction SilentlyContinue }
if (-not $py) {
  Write-Host "Python 3 is not installed. Install it from https://www.python.org/downloads/ (tick 'Add python.exe to PATH') and run this again."
  exit 1
}
Write-Host "Python: $(& $py.Source --version)"
Write-Host "Installing PyMuPDF, the package that converts PDFs to text..."
try { & $py.Source -m pip install --user --quiet --upgrade pymupdf } catch { Write-Host "!! Could not install PyMuPDF. Run by hand:  python -m pip install pymupdf" }

function Copy-To($dir) {
  New-Item -ItemType Directory -Force -Path $dir | Out-Null
  $dest = Join-Path $dir "paper-brain"
  if (Test-Path $dest) { Remove-Item -Recurse -Force $dest }
  Copy-Item -Recurse $Skill $dest
  Write-Host "  installed -> $dest"
}
$H = $env:USERPROFILE
switch ($Which) {
  "all"     { Copy-To "$H\.claude\skills"; Copy-To "$H\.agents\skills"; Copy-To "$H\.copilot\skills" }
  "claude"  { Copy-To "$H\.claude\skills" }
  "codex"   { Copy-To "$H\.agents\skills" }
  "copilot" { Copy-To "$H\.copilot\skills" }
  default   { Write-Host "Unknown option '$Which'. Use: all | claude | codex | copilot"; exit 1 }
}
Write-Host ""
Write-Host "Done. Restart your AI tool so it sees the skill."
Write-Host "Claude desktop app or ChatGPT in the browser: upload  $Here\dist\paper-brain.zip  instead (see README)."
