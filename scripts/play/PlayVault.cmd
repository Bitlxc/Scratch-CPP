@echo off
cd /d "%~dp0..\.."
cd /d "%~dp0..\..\out\vault"
Vault.exe
set "result=%errorlevel%"
pause
exit /b %result%
