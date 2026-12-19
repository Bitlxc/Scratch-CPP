@echo off
cd /d "%~dp0..\.."
call TestStage97.cmd || exit /b 1
python -X utf8 -m tests.scratch_streams98_test || exit /b 1
