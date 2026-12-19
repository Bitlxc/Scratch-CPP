@echo off
cd /d "%~dp0"
python -X utf8 verify_stage95.py || exit /b 1
python -X utf8 scratch_static96_test.py || exit /b 1
