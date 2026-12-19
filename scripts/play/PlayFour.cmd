@echo off
cd /d "%~dp0..\.."
out\four\Four.exe
set "result=%errorlevel%"
pause
exit /b %result%
