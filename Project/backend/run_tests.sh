#!/bin/bash
# Test runner script for the streaming service backend

set -e

echo "=========================================="
echo "Running Streaming Service Tests"
echo "=========================================="
echo ""

# Activate virtual environment if it exists
if [ -d "venv" ]; then
    source venv/bin/activate
    echo "✓ Virtual environment activated"
fi

# Install/update test dependencies
echo "Installing test dependencies..."
pip install -q pytest pytest-asyncio pytest-cov httpx faker

echo ""
echo "Running all tests..."
echo ""

# Run tests with coverage
pytest \
    --cov=. \
    --cov-report=term-missing \
    --cov-report=html \
    --cov-exclude=venv/* \
    --cov-exclude=tests/* \
    --cov-exclude=__pycache__/* \
    -v

echo ""
echo "=========================================="
echo "Test Summary"
echo "=========================================="
echo ""
echo "Coverage report generated in: htmlcov/index.html"
echo ""
echo "To run specific tests:"
echo "  pytest tests/test_api_streaming.py -v"
echo "  pytest -m unit -v"
echo "  pytest -m integration -v"
echo ""

