@echo off
setlocal
cd /d "%~dp0"
chcp 65001 >nul
if exist "runtime\python.exe" (
  "runtime\python.exe" -X utf8 server.py --open
) else (
  python -X utf8 server.py --open
)
if errorlevel 1 pause
