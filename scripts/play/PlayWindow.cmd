@echo off
cd /d "%~dp0..\.."
out\window\Window.exe
set "result=%errorlevel%"
pause
exit /b %result%
