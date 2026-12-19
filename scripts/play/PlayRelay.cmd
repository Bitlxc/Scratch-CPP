@echo off
cd /d "%~dp0..\.."
out\relay\Relay.exe
set "result=%errorlevel%"
pause
exit /b %result%
