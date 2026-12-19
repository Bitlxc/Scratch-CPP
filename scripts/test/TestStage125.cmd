@echo off
cd /d "%~dp0..\.." || exit /b 1
python -X utf8 -m tests.verify_stage125 || exit /b 1
