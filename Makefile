
.PHONY: help install dev test lint format clean

help:
	@echo "Available commands:"
	@echo "  make install  - Install backend dependencies"
	@echo "  make dev      - Run backend development server"
	@echo "  make test     - Run backend tests"
	@echo "  make lint     - Run backend lint checks"
	@echo "  make format   - Format backend code"
	@echo "  make clean    - Remove local generated files"

install:
	cd backend && uv sync

dev:
	cd backend && uv run uvicorn agent_harness.main:app --reload --host 0.0.0.0 --port 8000

test:
	cd backend && uv run pytest

lint:
	cd backend && uv run ruff check .

format:
	cd backend && uv run ruff format .

clean:
	find backend -type d -name __pycache__ -prune -exec rm -rf {} +
	rm -rf backend/.pytest_cache backend/.ruff_cache

