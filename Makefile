.PHONY: mig-new mig-up mig-current check check-docker qa stage commit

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
