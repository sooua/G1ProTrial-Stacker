@echo off
chcp 65001 >nul
cd /d "%~dp0"
title Google AI Pro trial stacking
set PYTHONUTF8=1
set PYTHONIOENCODING=utf-8
set PYTHONUNBUFFERED=1

set "PY="
where python >nul 2>nul && set "PY=python"
if not defined PY ( where py >nul 2>nul && set "PY=py -3" )
if not defined PY (
  echo [X] Python not found. Install 3.10+ with "Add python.exe to PATH".
  pause & exit /b 1
)

if not exist ".venv\Scripts\python.exe" (
  echo [1/2] creating venv and installing frida 16.5.9, first run takes 1-2 min ...
  %PY% -m venv .venv
  ".venv\Scripts\python.exe" -m pip install -q --upgrade pip
  ".venv\Scripts\python.exe" -m pip install -q frida==16.5.9
)

echo [2/2] running ...
".venv\Scripts\python.exe" run.py %*
echo.
echo ---- exit code %ERRORLEVEL% ----
pause
