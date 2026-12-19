@echo off
cd /d "%~dp0..\.."
python -X utf8 -m tests.scalar_test
pause
