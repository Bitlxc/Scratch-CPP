@echo off
cd /d "%~dp0..\..\out\parcel\violet"
Parcel.exe
if errorlevel 1 pause
