# Organizational Structure API

Учебный backend-проект на FastAPI, SQLAlchemy async, PostgreSQL, Alembic и Docker Compose.

## Стек

- Python 3.11
- FastAPI
- SQLAlchemy 2.0 (async)
- PostgreSQL 16
- Alembic
- Docker + Docker Compose
- Ruff, mypy, pre-commit, pytest

## Реализованные методы API

- `POST /departments/` — создать подразделение
- `POST /departments/{id}/employees/` — создать сотрудника в подразделении
- `GET /departments/{id}` — получить подразделение, сотрудников и поддерево
- `PATCH /departments/{id}` — переименовать или переместить подразделение
- `DELETE /departments/{id}` — удалить подразделение (`cascade` или `reassign`)
- `GET /health` — проверка доступности сервиса

## Быстрый старт

1. Требуется создать локальный env-файл:

```bash
cp .env.example .env
```

2. Требуется запустить контейнеры (один из вариантов):

```bash
make up
```

или без `make`:

```bash
docker compose up -d
```

3. Требуется применить миграции (один из вариантов):

```bash
make mig-up
```

или без `make`:

```bash
docker compose run --rm api uv run --no-sync alembic upgrade head
```

4. Проверка сервиса:

```bash
curl http://localhost:8000/health
```

Ожидаемый ответ:

```json
{"status":"ok"}
```

## Проверка качества и тесты

Через `make`:

```bash
make check
make test
```

Без `make`:

```bash
uv run --no-sync pre-commit run --all-files
uv run --no-sync pytest -q
```

Тесты в контейнере:

```bash
docker compose run --rm api sh -lc "uv sync --dev && uv run --no-sync pytest -q"
```

## Полезные команды

Через `make`:

```bash
make up
make down
make logs
make mig-current
make mig-new MIG_MSG="message"
```

Без `make`:

```bash
docker compose up -d
docker compose down
docker compose logs -f api
docker compose run --rm api uv run --no-sync alembic current
docker compose run --rm api uv run --no-sync alembic revision --autogenerate -m "message"
```

## Примеры запросов

Создание подразделения:

```bash
curl -X POST "http://localhost:8000/departments/" \
  -H "Content-Type: application/json" \
  -d '{"name":"Engineering"}'
```

Создание сотрудника:

```bash
curl -X POST "http://localhost:8000/departments/1/employees/" \
  -H "Content-Type: application/json" \
  -d '{"full_name":"Ivan Ivanov","position":"Backend Developer","hired_at":"2025-06-01"}'
```

Получение дерева подразделения:

```bash
curl "http://localhost:8000/departments/1?depth=2&include_employees=true"
```

Обновление подразделения:

```bash
curl -X PATCH "http://localhost:8000/departments/1" \
  -H "Content-Type: application/json" \
  -d '{"name":"Engineering HQ"}'
```

Удаление подразделения:

```bash
curl -X DELETE "http://localhost:8000/departments/1?mode=cascade"
```
