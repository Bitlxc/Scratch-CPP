@echo off
cd /d "%~dp0..\.."
out\snake\Snake.exe
set "result=%errorlevel%"
pause
exit /b %result%
