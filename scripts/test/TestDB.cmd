@echo off
cd /d "%~dp0..\.." || exit /b 1
python -X utf8 -m tests.db_test
set "result=%errorlevel%"
pause
exit /b %result%
