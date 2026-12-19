@echo off
cd /d "%~dp0..\.." || exit /b 1
python -X utf8 -m tests.bench_7zr || exit /b 1
python -X utf8 -m tests.preprocess_7zr || exit /b 1
python -X utf8 -m tests.scratch_paths101_test || exit /b 1
