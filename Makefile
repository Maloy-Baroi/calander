.PHONY: help install run test format lint clean

help:
	@echo "Calendar Application - Available Commands:"
	@echo "  make install    - Install dependencies"
	@echo "  make run        - Run the application"
	@echo "  make test       - Run tests"
	@echo "  make test-cov   - Run tests with coverage"
	@echo "  make format     - Format code with black"
	@echo "  make lint       - Lint code with ruff"
	@echo "  make type-check - Run mypy type checker"
	@echo "  make clean      - Clean up generated files"
	@echo "  make dev        - Run in development mode with reload"

install:
	poetry install

run:
	poetry run uvicorn app.main:app --host 0.0.0.0 --port 8000

dev:
	poetry run uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

test:
	poetry run pytest -v

test-cov:
	poetry run pytest --cov=app --cov-report=html --cov-report=term

format:
	poetry run black app tests

lint:
	poetry run ruff check app tests

type-check:
	poetry run mypy app

clean:
	find . -type d -name "__pycache__" -exec rm -rf {} +
	find . -type f -name "*.pyc" -delete
	find . -type f -name "*.pyo" -delete
	find . -type f -name "*.db" -delete
	rm -rf .pytest_cache
	rm -rf .coverage
	rm -rf htmlcov
	rm -rf .mypy_cache
	rm -rf dist
	rm -rf build
	rm -rf *.egg-info

setup-dev:
	cp .env.example .env
	@echo "Please edit .env file with your configuration"
	make install
	@echo "Setup complete! Run 'make dev' to start the server"
