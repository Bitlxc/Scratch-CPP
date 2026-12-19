@echo off
cd /d "%~dp0..\..\out\garden" || exit /b 1
Garden.exe
if errorlevel 1 pause
