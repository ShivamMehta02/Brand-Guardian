.PHONY: help install dev-install test lint format clean run docs

help:
	@echo "Brand Guardian - Available Commands"
	@echo "====================================="
	@echo "make install      - Install dependencies"
	@echo "make dev-install  - Install dev dependencies"
	@echo "make test         - Run tests"
	@echo "make test-cov     - Run tests with coverage"
	@echo "make lint         - Run linting checks"
	@echo "make format       - Format code"
	@echo "make clean        - Clean cache and build files"
	@echo "make run          - Run development server"
	@echo "make docs         - Open API documentation"

install:
	pip install -r requirements.txt

dev-install:
	pip install -e .
	pip install -e ".[dev]"

test:
	pytest

test-cov:
	pytest --cov=app --cov-report=html --cov-report=term-missing

lint:
	ruff check app/
	mypy app/

format:
	black app/ tests/
	isort app/ tests/

clean:
	find . -type d -name __pycache__ -exec rm -rf {} +
	find . -type d -name .pytest_cache -exec rm -rf {} +
	find . -type d -name .mypy_cache -exec rm -rf {} +
	find . -type d -name htmlcov -exec rm -rf {} +
	find . -name .coverage -delete
	rm -rf build/ dist/ *.egg-info

run:
	uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

docs:
	@echo "API documentation available at: http://localhost:8000/docs"
