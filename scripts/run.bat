@echo off
cd /d "%~dp0.."
setlocal
if not exist logs mkdir logs
set PYEXE=pythonw.exe
where pythonw >nul 2>nul || set PYEXE=python.exe
where %PYEXE% >nul 2>nul || (
    echo Python 3 not found. Install it from https://www.python.org/downloads/ first. > logs\launch_error.txt
    notepad logs\launch_error.txt
    exit /b 1
)
rem verify dependencies import cleanly before detaching (errors land in logs\launch_error.txt)
%PYEXE% -c "import pygame, numpy, soundfile, soundcard" 2>>logs\launch_error.txt || (
    echo Missing dependencies. Run scripts\install.bat first. >> logs\launch_error.txt
    notepad logs\launch_error.txt
    exit /b 1
)
rem pythonw = no console window; session output is kept in logs\last_session.log
start "" %PYEXE% -m slopsualizer %*
