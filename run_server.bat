echo off
cd /d "%~dp0"
py -m uvicorn main:app --reload --host 127.0.0.1 --port 8000
if errorlevel 1 (
  echo If "py" failed, try: python -m uvicorn main:app --reload --host 127.0.0.1 --port 8000
  pause
)
