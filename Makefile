.PHONY: help up down destroy shell init migrate upgrade dev

help:
	@echo "Available commands:"
	@echo "  make up        - Start database containers"
	@echo "  make down      - Stop database containers and remove orphans"
	@echo "  make destroy   - Stop and remove containers with volumes"
	@echo "  make shell     - Open PostgreSQL shell"
	@echo "  make init      - Initialize Alembic (one-time setup)"
	@echo "  make migrate   - Generate new migration"
	@echo "  make upgrade   - Apply migrations"
	@echo "  make dev       - Run development server"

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
