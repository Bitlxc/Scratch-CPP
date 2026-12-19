@echo off
cd /d "%~dp0..\..\out\atlas" || exit /b 1
Atlas.exe
if errorlevel 1 pause
