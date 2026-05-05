@echo off
cd /d "%~dp0"
echo Installing dependencies (uses Python Launcher: py -m pip)...
py -m pip install --upgrade pip
py -m pip install -r backend\requirements.txt
if errorlevel 1 (
  echo.
  echo If "py" failed, try: python -m pip install -r backend\requirements.txt
  pause
  exit /b 1
)
echo.
echo Done. Run run_server.bat or: py -m uvicorn main:app --reload --host 127.0.0.1 --port 8000
pause
