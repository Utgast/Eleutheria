#!/bin/bash
# Setup and validation script for Linux/Mac

set -e  # Exit on error

echo "====================================="
echo "Eleutheria - Development Setup"
echo "====================================="
echo ""

# Check Python version
if ! command -v python3 &> /dev/null; then
    echo "[ERROR] Python 3 not found! Please install Python 3.9 or higher."
    exit 1
fi

echo "[OK] Python found: $(python3 --version)"
echo ""

# Check if virtual environment exists
if [ ! -d ".venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv .venv
    echo "[OK] Virtual environment created"
else
    echo "[OK] Virtual environment already exists"
fi
echo ""

# Activate virtual environment
echo "Activating virtual environment..."
source .venv/bin/activate

# Upgrade pip
echo "Upgrading pip..."
python -m pip install --upgrade pip --quiet

# Install dependencies
echo "Installing dependencies..."
pip install -e ".[dev,test,docs]" --quiet
echo "[OK] Dependencies installed"
echo ""

# Install pre-commit hooks
echo "Installing pre-commit hooks..."
pre-commit install
echo "[OK] Pre-commit hooks installed"
echo ""

# Run initial validation
echo "Running initial validation..."
echo ""

echo "[1/5] Checking code formatting..."
if black --check . --quiet; then
    echo "[OK] Code formatting check passed"
else
    echo "[WARNING] Code formatting issues found. Run: make format"
fi

echo "[2/5] Checking import sorting..."
if isort --check-only . --quiet; then
    echo "[OK] Import sorting check passed"
else
    echo "[WARNING] Import sorting issues found. Run: make format"
fi

echo "[3/5] Running linters..."
if flake8 . --count --select=E9,F63,F7,F82 --show-source --statistics --quiet; then
    echo "[OK] Linting check passed"
else
    echo "[WARNING] Linting issues found"
fi

echo "[4/5] Running type checking..."
if mypy . > /dev/null 2>&1; then
    echo "[OK] Type checking passed"
else
    echo "[INFO] Type checking found issues (non-critical)"
fi

echo "[5/5] Running tests..."
if pytest --quiet; then
    echo "[OK] All tests passed"
else
    echo "[WARNING] Some tests failed"
fi

echo ""
echo "====================================="
echo "Setup Complete!"
echo "====================================="
echo ""
echo "Next steps:"
echo "  1. Activate virtual environment: source .venv/bin/activate"
echo "  2. Run tests: pytest"
echo "  3. Format code: make format"
echo "  4. See all commands: make help"
echo ""
echo "Happy coding! 🚀"
