#!/usr/bin/env bash
# Install the paper-brain skill for the AI tools on this Mac / Linux computer.
#   bash install.sh            # all tools (Claude Code, Codex, GitHub Copilot)
#   bash install.sh claude     # only one: claude | codex | copilot
# Safe to run again: it replaces the installed copy with the one in this folder (your brains are never touched).
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
SKILL="$HERE/skills/paper-brain"
WHICH="${1:-all}"

PY="$(command -v python3 || command -v python || true)"
if [ -z "$PY" ]; then
  echo "Python 3 is not installed. Install it from https://www.python.org/downloads/ and run this again."; exit 1
fi
echo "Python: $($PY --version)"
echo "Installing PyMuPDF, the package that converts PDFs to text..."
"$PY" -m pip install --user --quiet --upgrade pymupdf || "$PY" -m pip install --quiet --upgrade pymupdf \
  || echo "!! Could not install PyMuPDF. Run by hand:  $PY -m pip install pymupdf"

copy_to () {   # $1 = skills folder of one tool
  mkdir -p "$1"
  rm -rf "$1/paper-brain"
  cp -R "$SKILL" "$1/paper-brain"
  echo "  installed -> $1/paper-brain"
}
case "$WHICH" in
  all)     copy_to "$HOME/.claude/skills"; copy_to "$HOME/.agents/skills"; copy_to "$HOME/.copilot/skills" ;;
  claude)  copy_to "$HOME/.claude/skills" ;;
  codex)   copy_to "$HOME/.agents/skills" ;;
  copilot) copy_to "$HOME/.copilot/skills" ;;
  *) echo "Unknown option '$WHICH'. Use: all | claude | codex | copilot"; exit 1 ;;
esac

echo
echo "Done. Restart your AI tool so it sees the skill."
echo "Claude desktop app or ChatGPT in the browser: upload  $HERE/dist/paper-brain.zip  instead (see README)."
