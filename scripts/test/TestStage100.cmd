@echo off
cd /d "%~dp0..\.."
call scripts\test\TestStage99.cmd || exit /b 1
python -X utf8 -m tests.scratch_member100_test || exit /b 1
