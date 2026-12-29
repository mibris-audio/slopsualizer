@echo off
cd /d "%~dp0.."
where pythonw >nul 2>nul
if %errorlevel%==0 (
    rem pythonw = no console window; session output is kept in logs\last_session.log
    start "" pythonw.exe -m slopsualizer %*
) else (
    where python >nul 2>nul
    if %errorlevel%==0 (
        start "" python -m slopsualizer %*
    ) else (
        echo Python 3 not found. Install it from https://www.python.org/downloads/ first.
        pause
        exit /b 1
    )
)
