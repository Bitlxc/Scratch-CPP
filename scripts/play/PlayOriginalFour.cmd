@echo off
cd /d "%~dp0..\.."
out\original-four\ConnectFour.exe
set "result=%errorlevel%"
pause
exit /b %result%
