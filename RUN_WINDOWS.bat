@echo off
REM Double-click this file. It installs what is needed (first time only) and opens the assistant in your browser.
cd /d "%~dp0"
where python >nul 2>nul
if errorlevel 1 (
  where py >nul 2>nul
  if errorlevel 1 (
    echo Python is not installed. Install Python 3.10+ from https://www.python.org/downloads/ and tick "Add Python to PATH", then run this file again.
    pause & exit /b 1
  )
  set PY=py
) else (
  set PY=python
)
if not exist venv (
  echo Creating environment, first time only...
  %PY% -m venv venv
)
call venv\Scripts\activate
python -m pip install -q -r requirements.txt
echo.
echo Starting... the browser will open at http://127.0.0.1:5000  (close this window to stop)
python START_HERE.py
pause
