@echo off
cd /d "%~dp0"
chcp 65001 >nul
python -X utf8 scratch_intvector57_test.py
set "rc=%errorlevel%"
pause
exit /b %rc%
