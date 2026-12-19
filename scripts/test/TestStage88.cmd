@echo off
cd /d "%~dp0..\.."
chcp 65001 >nul
python -X utf8 -m tests.verify_multi88
set "rc=%errorlevel%"
pause
exit /b %rc%
