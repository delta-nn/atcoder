@echo off
cd /d "%~dp0"
where uv >nul 2>nul
if errorlevel 1 (
  echo uv was not found. Run this, reopen the terminal, then run setup.bat again:
  echo   winget install --id=astral-sh.uv -e
  exit /b 1
)
uv venv --python pypy3.11 .venv || exit /b 1
uv pip install --python .venv ac-library-python sortedcontainers || exit /b 1
echo Setup complete.
