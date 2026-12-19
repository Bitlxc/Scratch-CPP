@echo off
cd /d "%~dp0..\.."
out\caravan\Caravan.exe
set "result=%errorlevel%"
pause
exit /b %result%
