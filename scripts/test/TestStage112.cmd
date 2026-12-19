@echo off
cd /d "%~dp0..\.." || exit /b 1
python -X utf8 build_scratch_vm.py || exit /b 1
python -X utf8 -m tests.objects_7zr || exit /b 1
python -X utf8 -m tests.scratch_i64_112_test || exit /b 1
python -X utf8 -m tests.scratch_u64_107_test || exit /b 1
python -X utf8 -m tests.scratch_constants110_test || exit /b 1
python -X utf8 -m tests.scratch_decl103_test || exit /b 1
python -X utf8 -m tests.scratch_conversion111_test || exit /b 1
echo Stage 112 targeted acceptance passed
python -X utf8 -m tests.verify_stage112 || exit /b 1
