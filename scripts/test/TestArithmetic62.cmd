@echo off
cd /d "%~dp0..\.."
chcp 65001 >nul
python -X utf8 -m tests.scratch_arithmetic62_test
set "rc=%errorlevel%"
pause
exit /b %rc%
