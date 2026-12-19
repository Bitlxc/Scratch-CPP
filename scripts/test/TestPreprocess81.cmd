@echo off
cd /d "%~dp0..\.."
chcp 65001 >nul
python -X utf8 -m tests.scratch_preprocess81_test
set "rc=%errorlevel%"
pause
exit /b %rc%
