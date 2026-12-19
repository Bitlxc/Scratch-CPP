@echo off
cd /d "%~dp0..\.."
out\lander\Lander.exe
set "result=%errorlevel%"
pause
exit /b %result%
