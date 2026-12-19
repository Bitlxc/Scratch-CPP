@echo off
cd /d "%~dp0..\.."
call scripts\test\TestStage98.cmd || exit /b 1
python -X utf8 -m tests.scratch_initializers99_test || exit /b 1
