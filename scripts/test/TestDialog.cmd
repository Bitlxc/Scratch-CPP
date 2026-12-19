@echo off
cd /d "%~dp0..\.."
python -X utf8 -m tests.dialog_test
set "result=%errorlevel%"
pause
exit /b %result%
