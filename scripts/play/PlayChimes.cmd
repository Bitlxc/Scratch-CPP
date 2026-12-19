@echo off
cd /d "%~dp0..\..\out\chimes" || exit /b 1
Chimes.exe
if errorlevel 1 pause
