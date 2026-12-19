@echo off
cd /d "%~dp0..\.."
python -X utf8 -m tests.board_test
set "result=%errorlevel%"
pause
exit /b %result%
