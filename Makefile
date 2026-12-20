
.PHONY: help install dev test lint format clean
.PHONY: infra-up infra-down infra-stop infra-logs infra-status infra-reset infra-validate

help:
	@echo "Application:"
	@echo "  make install         - Install backend dependencies"
	@echo "  make dev             - Run backend development server"
	@echo "  make test            - Run backend tests"
	@echo "  make lint            - Run backend lint checks"
	@echo "  make format          - Format backend code"
	@echo ""
	@echo "Infrastructure:"
	@echo "  make infra-validate  - Validate Docker Compose configuration"
	@echo "  make infra-up        - Start local infrastructure"
	@echo "  make infra-down      - Stop and remove containers"
	@echo "  make infra-stop      - Stop containers without removing them"
	@echo "  make infra-logs      - Follow infrastructure logs"
	@echo "  make infra-status    - Show service status"
	@echo "  make infra-reset     - Delete local infrastructure and volumes"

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

infra-validate:
	docker compose config --quiet

infra-up:
	docker compose up -d

infra-down:
	docker compose down

infra-stop:
	docker compose stop

infra-logs:
	docker compose logs -f

infra-status:
	docker compose ps

infra-reset:
	docker compose down --volumes --remove-orphans

clean:
	find backend -type d -name __pycache__ -prune -exec rm -rf {} +
	rm -rf backend/.pytest_cache backend/.ruff_cache

