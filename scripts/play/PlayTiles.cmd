@echo off
cd /d "%~dp0..\..\out\tiles" || exit /b 1
Tiles.exe
if errorlevel 1 pause
