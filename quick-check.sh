#!/bin/bash
# Quick validation script - runs before commits

set -e

echo "===================================="
echo "Quick Validation Check"
echo "===================================="
echo ""

source .venv/bin/activate

ERROR=0

echo "[1/4] Code Formatting Check..."
if black --check --quiet . 2>/dev/null; then
    echo "[PASS] Formatting OK"
else
    echo "[FAIL] Run: black ."
    ERROR=1
fi

echo "[2/4] Import Sorting Check..."
if isort --check-only --quiet . 2>/dev/null; then
    echo "[PASS] Imports OK"
else
    echo "[FAIL] Run: isort ."
    ERROR=1
fi

echo "[3/4] Linting Check..."
if flake8 . --quiet --count --select=E9,F63,F7,F82 2>/dev/null; then
    echo "[PASS] Linting OK"
else
    echo "[FAIL] Linting errors found"
    ERROR=1
fi

echo "[4/4] Fast Tests..."
if pytest -q --tb=no -x 2>/dev/null; then
    echo "[PASS] Tests OK"
else
    echo "[FAIL] Some tests failed"
    ERROR=1
fi

echo ""
if [ $ERROR -eq 0 ]; then
    echo "===================================="
    echo "✅ ALL CHECKS PASSED!"
    echo "===================================="
    exit 0
else
    echo "===================================="
    echo "❌ SOME CHECKS FAILED"
    echo "===================================="
    echo "Run 'make format' to fix formatting"
    echo "Run 'pytest -v' for detailed test output"
    exit 1
fi
