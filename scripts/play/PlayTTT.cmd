@echo off
cd /d "%~dp0..\.."
out\ttt\TicTacToe.exe
set "result=%errorlevel%"
pause
exit /b %result%
