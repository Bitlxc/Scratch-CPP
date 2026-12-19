@echo off
cd /d "%~dp0..\.."
out\calc\Calc.exe
set "result=%errorlevel%"
pause
exit /b %result%
