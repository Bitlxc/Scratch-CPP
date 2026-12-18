@echo off
cd /d "%~dp0"
chcp 65001 >nul
python -X utf8 build_scratch_vm.py
set "rc=%errorlevel%"
pause
exit /b %rc%
