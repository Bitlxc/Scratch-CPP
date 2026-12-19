@echo off
cd /d "%~dp0..\.."
out\tide\Tide.exe
set "result=%errorlevel%"
pause
exit /b %result%
