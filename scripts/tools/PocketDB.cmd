@echo off
cd /d "%~dp0..\..\out\db45" || exit /b 1
echo P key value / G key / D key / R low high / N count / C commit / Q quit
PocketDB.exe
if errorlevel 1 pause
