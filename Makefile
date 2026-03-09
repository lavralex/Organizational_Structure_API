.PHONY: mig-new mig-up mig-current check check-docker qa stage commit up down logs api-shell run-local test test-docker

MIG_MSG ?= new migration

mig-new:
	docker compose run --rm api uv run --no-sync alembic revision --autogenerate -m "$(MIG_MSG)"

mig-up:
	docker compose run --rm api uv run --no-sync alembic upgrade head

mig-current:
	docker compose run --rm api uv run --no-sync alembic current

check:
	uv run --no-sync pre-commit run --all-files

check-docker:
	docker compose run --rm api uv run --no-sync pre-commit run --all-files

qa: mig-current check

add:
	git add .

commit:
	uv run --no-sync cz commit

up:
	docker compose up -d

down:
	docker compose down

logs:
	docker compose logs -f api

api-shell:
	docker compose run --rm api sh

run-local:
	uv run uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload

test:
	uv run --no-sync pytest -q

test-docker:
	docker compose run --rm api sh -lc "uv sync --dev && uv run --no-sync pytest -q"