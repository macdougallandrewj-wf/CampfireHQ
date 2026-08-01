@echo off
cd /d %~dp0
python --version >nul 2>&1
if errorlevel 1 (
  echo Python is not installed or is not on PATH.
  echo Install Python 3.12 or later from python.org and select Add Python to PATH.
  pause
  exit /b 1
)
python -m pip install -r requirements.txt
if errorlevel 1 (
  echo Installation failed.
  pause
  exit /b 1
)
python -m app.seed
start "" http://127.0.0.1:8000
python -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
pause
