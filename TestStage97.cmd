@echo off
cd /d "%~dp0"
call TestStage96.cmd || exit /b 1
python -X utf8 scratch_nested97_test.py || exit /b 1
