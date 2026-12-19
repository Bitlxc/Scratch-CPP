@echo off
cd /d "%~dp0..\.."
python -X utf8 -m tests.garden_test
set "result=%errorlevel%"
pause
exit /b %result%
