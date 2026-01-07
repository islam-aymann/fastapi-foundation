.PHONY: help install install-prod up down destroy shell init migrate upgrade dev lint format check qa test cov

help:
	@echo "Available commands:"
	@echo "  make install   - Install dependencies for development"
	@echo "  make install-prod - Install dependencies for production"
	@echo "  make up        - Start database containers"
	@echo "  make down      - Stop database containers and remove orphans"
	@echo "  make destroy   - Stop and remove containers with volumes"
	@echo "  make shell     - Open PostgreSQL shell"
	@echo "  make init      - Initialize Alembic (one-time setup)"
	@echo "  make migrate   - Generate new migration"
	@echo "  make upgrade   - Apply migrations"
	@echo "  make dev       - Run development server"
	@echo "  make lint      - Run linter (with auto-fix)"
	@echo "  make format    - Format code"
	@echo "  make check     - Check code without fixing"
	@echo "  make qa        - Run all QA checks (lint + format + pre-commit)"
	@echo "  make test      - Run all tests"
	@echo "  make cov       - Run tests with coverage report"

install:
	uv sync --extra postgres-binary

install-prod:
	uv sync --extra postgres-c --no-dev

up:
	docker compose up -d

down:
	docker compose down --remove-orphans

destroy:
	docker compose down -v

shell:
	docker compose exec postgres psql -U $${DB__USERNAME} -d $${DB__NAME}

init:
	uv run alembic init -t async alembic

migrate:
	uv run alembic revision --autogenerate -m "$(m)"

upgrade:
	uv run alembic upgrade head

dev:
	uv run uvicorn app.main:app --reload

lint:
	uv run ruff check . --fix

format:
	uv run ruff format .

check:
	uv run ruff check .
	uv run ruff format --check .

qa:
	uv run pre-commit run --all-files

test:
	uv run pytest

cov:
	uv run coverage run --concurrency=thread,greenlet --source=app -m pytest tests -o addopts=
	uv run coverage report --show-missing
	uv run coverage html
