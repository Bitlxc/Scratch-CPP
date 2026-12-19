@echo off
cd /d "%~dp0..\.."
out\reversi\Reversi.exe
set "result=%errorlevel%"
pause
exit /b %result%
