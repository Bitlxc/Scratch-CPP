@echo off
cd /d "%~dp0..\.."
out\paint\Paint.exe
set "result=%errorlevel%"
pause
exit /b %result%
