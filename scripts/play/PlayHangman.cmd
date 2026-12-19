@echo off
cd /d "%~dp0..\.."
out\hangman\Hangman.exe
set "result=%errorlevel%"
pause
exit /b %result%
