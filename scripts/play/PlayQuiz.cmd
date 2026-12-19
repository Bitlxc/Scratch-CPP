@echo off
cd /d "%~dp0..\.."
out\quiz\Quiz.exe
set "result=%errorlevel%"
pause
exit /b %result%
