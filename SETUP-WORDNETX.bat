@echo off
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
  echo Create the environment first:
  echo py -3.13 -m venv .venv
  pause
  exit /b 1
)
".venv\Scripts\python.exe" -m wordnetx.cli.main setup
pause
