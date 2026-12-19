@echo off
cd /d "%~dp0..\.."
out\glow\Glow.exe
set "result=%errorlevel%"
pause
exit /b %result%
