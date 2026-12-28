@echo off
cd /d "%~dp0.."
where python >nul 2>nul
if %errorlevel%==0 (
    python -m pip install -r requirements.txt
) else (
    echo Python 3 not found. Install it from https://www.python.org/downloads/ first.
    pause
    exit /b 1
)
echo Done. Now double-click run.bat to start.
pause
