@echo off
cd /d "%~dp0..\..\out\parcel"
Parcel.exe
if errorlevel 1 pause
