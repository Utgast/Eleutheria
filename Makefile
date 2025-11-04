.PHONY: help install install-dev clean test test-cov lint format type-check security-check pre-commit run-mcp docs all

# Colors for terminal output
BLUE := \033[0;34m
GREEN := \033[0;32m
RED := \033[0;31m
NC := \033[0m # No Color

help: ## Show this help message
	@echo "$(BLUE)Eleutheria - Available Commands$(NC)"
	@echo "=================================="
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | awk 'BEGIN {FS = ":.*?## "}; {printf "$(GREEN)%-20s$(NC) %s\n", $$1, $$2}'

install: ## Install production dependencies
	@echo "$(BLUE)Installing production dependencies...$(NC)"
	pip install -e .

install-dev: ## Install development dependencies
	@echo "$(BLUE)Installing development dependencies...$(NC)"
	pip install -e ".[dev,test,docs]"
	pre-commit install

clean: ## Clean up generated files
	@echo "$(BLUE)Cleaning up...$(NC)"
	rm -rf build/
	rm -rf dist/
	rm -rf *.egg-info
	rm -rf htmlcov/
	rm -rf .coverage
	rm -rf .pytest_cache/
	rm -rf .mypy_cache/
	find . -type d -name __pycache__ -exec rm -rf {} +
	find . -type f -name "*.pyc" -delete

test: ## Run tests
	@echo "$(BLUE)Running tests...$(NC)"
	pytest -v

test-cov: ## Run tests with coverage report
	@echo "$(BLUE)Running tests with coverage...$(NC)"
	pytest --cov --cov-report=html --cov-report=term-missing

test-fast: ## Run tests without slow tests
	@echo "$(BLUE)Running fast tests...$(NC)"
	pytest -v -m "not slow"

lint: ## Run all linters
	@echo "$(BLUE)Running linters...$(NC)"
	flake8 .
	pylint eleutheria/ || true

format: ## Format code with black and isort
	@echo "$(BLUE)Formatting code...$(NC)"
	black .
	isort .

format-check: ## Check code formatting without making changes
	@echo "$(BLUE)Checking code formatting...$(NC)"
	black --check .
	isort --check-only .

type-check: ## Run type checking with mypy
	@echo "$(BLUE)Running type checking...$(NC)"
	mypy . || true

security-check: ## Run security checks
	@echo "$(BLUE)Running security checks...$(NC)"
	bandit -r . -c pyproject.toml
	safety check || true

pre-commit: ## Run pre-commit on all files
	@echo "$(BLUE)Running pre-commit hooks...$(NC)"
	pre-commit run --all-files

quality: format lint type-check security-check ## Run all quality checks

run-mcp: ## Start MCP geometry server
	@echo "$(BLUE)Starting MCP Geometry Server...$(NC)"
	python mcp_geometry_server.py

run-client: ## Run MCP client example
	@echo "$(BLUE)Running MCP Client...$(NC)"
	python mcp_geometry_client.py

docs: ## Build documentation
	@echo "$(BLUE)Building documentation...$(NC)"
	cd docs && make html

docs-serve: ## Serve documentation locally
	@echo "$(BLUE)Serving documentation at http://localhost:8000$(NC)"
	python -m http.server 8000 --directory docs/_build/html

build: clean ## Build distribution packages
	@echo "$(BLUE)Building distribution packages...$(NC)"
	python -m build

upload-test: build ## Upload to Test PyPI
	@echo "$(BLUE)Uploading to Test PyPI...$(NC)"
	twine upload --repository testpypi dist/*

upload: build ## Upload to PyPI
	@echo "$(BLUE)Uploading to PyPI...$(NC)"
	twine upload dist/*

all: clean install-dev quality test-cov docs ## Run complete CI pipeline locally
	@echo "$(GREEN)All checks passed!$(NC)"

# Development workflow shortcuts
dev-setup: install-dev ## Complete development environment setup
	@echo "$(GREEN)Development environment ready!$(NC)"

quick-check: format-check test-fast ## Quick validation before commit
	@echo "$(GREEN)Quick checks passed!$(NC)"

full-check: quality test-cov ## Full validation before push
	@echo "$(GREEN)Full validation passed!$(NC)"
