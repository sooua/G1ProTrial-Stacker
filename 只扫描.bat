@echo off
chcp 65001 >nul
cd /d "%~dp0"
title Scan free trials only
set PYTHONUTF8=1
set PYTHONIOENCODING=utf-8

set "PY="
where python >nul 2>nul && set "PY=python"
if not defined PY ( where py >nul 2>nul && set "PY=py -3" )
if not defined PY ( echo [X] Python not found & pause & exit /b 1 )

if not exist ".venv\Scripts\python.exe" (
  %PY% -m venv .venv
  ".venv\Scripts\python.exe" -m pip install -q frida==16.5.9
)
".venv\Scripts\python.exe" run.py --scan %*
echo.
pause
