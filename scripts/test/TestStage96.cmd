@echo off
cd /d "%~dp0..\.."
python -X utf8 -m tests.verify_stage95 || exit /b 1
python -X utf8 -m tests.scratch_static96_test || exit /b 1
