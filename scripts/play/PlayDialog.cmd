@echo off
cd /d "%~dp0..\.."
out\dialog\Dialog.exe
set "result=%errorlevel%"
pause
exit /b %result%
