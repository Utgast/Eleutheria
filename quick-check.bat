@echo off
REM Quick validation script - runs before commits

echo ====================================
echo Quick Validation Check
echo ====================================
echo.

call .venv\Scripts\activate

set ERROR=0

echo [1/4] Code Formatting Check...
black --check --quiet . 2>nul
if %ERRORLEVEL% NEQ 0 (
    echo [FAIL] Run: black .
    set ERROR=1
) else (
    echo [PASS] Formatting OK
)

echo [2/4] Import Sorting Check...
isort --check-only --quiet . 2>nul
if %ERRORLEVEL% NEQ 0 (
    echo [FAIL] Run: isort .
    set ERROR=1
) else (
    echo [PASS] Imports OK
)

echo [3/4] Linting Check...
flake8 . --quiet --count --select=E9,F63,F7,F82 2>nul
if %ERRORLEVEL% NEQ 0 (
    echo [FAIL] Linting errors found
    set ERROR=1
) else (
    echo [PASS] Linting OK
)

echo [4/4] Fast Tests...
pytest -q --tb=no -x 2>nul
if %ERRORLEVEL% NEQ 0 (
    echo [FAIL] Some tests failed
    set ERROR=1
) else (
    echo [PASS] Tests OK
)

echo.
if %ERROR%==0 (
    echo ====================================
    echo ✅ ALL CHECKS PASSED!
    echo ====================================
    exit /b 0
) else (
    echo ====================================
    echo ❌ SOME CHECKS FAILED
    echo ====================================
    echo Run 'make format' to fix formatting
    echo Run 'pytest -v' for detailed test output
    exit /b 1
)
