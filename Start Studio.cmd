@echo off
cd /d "%~dp0"
if not exist bank.js (
  python build_bank.py
  if errorlevel 1 (
    echo Cannot build the sound library. See README.md for requirements.
    pause
    exit /b 1
  )
)
start "" "%~dp0index.html"
