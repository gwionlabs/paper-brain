@echo off
REM Double-click this file to install paper brain for Codex and GitHub Copilot (and Claude Code).
REM If Windows shows "Windows protected your PC": click "More info" > "Run anyway".
cd /d "%~dp0"
echo === Paper brain installer ===
echo.
python --version >nul 2>nul
if errorlevel 1 (
  echo Python 3 is needed first. Trying to install it for you...
  winget install -e --id Python.Python.3.12 --accept-package-agreements --accept-source-agreements
  if errorlevel 1 (
    echo.
    echo Could not install Python automatically. A download page will open now.
    echo Install it and tick "Add python.exe to PATH", then double-click this file again.
    start https://www.python.org/downloads/windows/
    pause
    exit /b 1
  )
  echo.
  echo Python is installed. Please close this window and double-click this file once more.
  pause
  exit /b 0
)
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0install.ps1" all
echo.
echo All done. You can close this window.
pause
