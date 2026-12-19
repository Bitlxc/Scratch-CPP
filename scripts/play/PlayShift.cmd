@echo off
cd /d "%~dp0..\.."
out\shift\Shift.exe
set "result=%errorlevel%"
pause
exit /b %result%
