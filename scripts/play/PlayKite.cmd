@echo off
cd /d "%~dp0..\.."
out\kite\Kite.exe
set "result=%errorlevel%"
pause
exit /b %result%
