#!/usr/bin/env bash
# Double-click this file to install paper brain for Codex and GitHub Copilot (and Claude Code).
# First time only: if macOS says it "cannot be opened", right-click the file > Open > Open.
cd "$(dirname "$0")"
echo "=== Paper brain installer ==="
echo
if ! command -v python3 >/dev/null 2>&1 || ! python3 -c "import sys" >/dev/null 2>&1; then
  echo "Python 3 is needed first. A download page will open now."
  echo "Install it like any other app, then double-click this file again."
  open "https://www.python.org/downloads/macos/"
  read -n 1 -s -r -p "Press any key to close this window."; exit 1
fi
bash ./install.sh all
echo
echo "All done. You can close this window."
read -n 1 -s -r -p "Press any key to close."
