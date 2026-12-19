@echo off
cd /d "%~dp0..\.." || exit /b 1
python -X utf8 build_scratch_vm.py || exit /b 1
python -X utf8 -m tests.scratch_pp102_test || exit /b 1
python -X utf8 -m tests.scratch_paths101_test || exit /b 1
python -X utf8 -m tests.preprocess_7zr --require-all || exit /b 1
