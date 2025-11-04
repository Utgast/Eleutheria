@echo off
REM Setup and validation script for Windows

echo =====================================
echo Eleutheria - Development Setup
echo =====================================
echo.

REM Check Python version
python --version >nul 2>&1
if %ERRORLEVEL% NEQ 0 (
    echo [ERROR] Python not found! Please install Python 3.9 or higher.
    exit /b 1
)

echo [OK] Python found
echo.

REM Check if virtual environment exists
if not exist ".venv\" (
    echo Creating virtual environment...
    python -m venv .venv
    echo [OK] Virtual environment created
) else (
    echo [OK] Virtual environment already exists
)
echo.

REM Activate virtual environment
echo Activating virtual environment...
call .venv\Scripts\activate.bat

REM Upgrade pip
echo Upgrading pip...
python -m pip install --upgrade pip --quiet

REM Install dependencies
echo Installing dependencies...
pip install -e ".[dev,test,docs]" --quiet
echo [OK] Dependencies installed
echo.

REM Install pre-commit hooks
echo Installing pre-commit hooks...
pre-commit install
echo [OK] Pre-commit hooks installed
echo.

REM Run initial validation
echo Running initial validation...
echo.

echo [1/5] Checking code formatting...
black --check . --quiet
if %ERRORLEVEL% NEQ 0 (
    echo [WARNING] Code formatting issues found. Run: make format
) else (
    echo [OK] Code formatting check passed
)

echo [2/5] Checking import sorting...
isort --check-only . --quiet
if %ERRORLEVEL% NEQ 0 (
    echo [WARNING] Import sorting issues found. Run: make format
) else (
    echo [OK] Import sorting check passed
)

echo [3/5] Running linters...
flake8 . --count --select=E9,F63,F7,F82 --show-source --statistics --quiet
if %ERRORLEVEL% NEQ 0 (
    echo [WARNING] Linting issues found
) else (
    echo [OK] Linting check passed
)

echo [4/5] Running type checking...
mypy . >nul 2>&1
if %ERRORLEVEL% NEQ 0 (
    echo [INFO] Type checking found issues (non-critical)
) else (
    echo [OK] Type checking passed
)

echo [5/5] Running tests...
pytest --quiet
if %ERRORLEVEL% NEQ 0 (
    echo [WARNING] Some tests failed
) else (
    echo [OK] All tests passed
)

echo.
echo =====================================
echo Setup Complete!
echo =====================================
echo.
echo Next steps:
echo   1. Activate virtual environment: .venv\Scripts\activate
echo   2. Run tests: pytest
echo   3. Format code: make format
echo   4. See all commands: make help
echo.
echo Happy coding! 🚀
