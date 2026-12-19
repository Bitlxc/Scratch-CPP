@echo off
cd /d "%~dp0"
call scripts\test\TestStage96.cmd || exit /b 1
python -X utf8 -m tests.scratch_nested97_test || exit /b 1
