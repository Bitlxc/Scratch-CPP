@echo off
cd /d "%~dp0..\.." || exit /b 1
python -X utf8 -m tests.verify_stage113 || exit /b 1
