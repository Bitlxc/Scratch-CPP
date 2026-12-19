@echo off
cd /d "%~dp0..\.."
out\modules\Caravan.exe
set "result=%errorlevel%"
pause
exit /b %result%
