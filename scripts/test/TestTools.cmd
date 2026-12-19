@echo off
cd /d "%~dp0..\.." || exit /b 1
python -X utf8 -m tests.semantics_test
if errorlevel 1 exit /b 1
python -X utf8 -m tests.types_test
if errorlevel 1 exit /b 1
python -X utf8 -m tests.pointers_test
if errorlevel 1 exit /b 1
python -X utf8 -m tests.tools_test
if errorlevel 1 exit /b 1
python -X utf8 -m tests.csv_test
if errorlevel 1 exit /b 1
python -X utf8 -m tests.json_test
if errorlevel 1 exit /b 1
python -X utf8 -m tests.bmp_test
if errorlevel 1 exit /b 1
python -X utf8 -m tests.db_test
set "result=%errorlevel%"
pause
exit /b %result%
