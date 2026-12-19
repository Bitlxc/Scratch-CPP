@echo off
cd /d "%~dp0..\.."
out\prism\Prism.exe
set "result=%errorlevel%"
pause
exit /b %result%
