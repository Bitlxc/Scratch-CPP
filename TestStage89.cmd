@echo off
cd /d "%~dp0"
chcp 65001 >nul
python -X utf8 verify_stage89.py
set "rc=%errorlevel%"
pause
exit /b %rc%
