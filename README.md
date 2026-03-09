# Organizational Structure API

Backend-проект на FastAPI, SQLAlchemy async, PostgreSQL, Alembic и Docker Compose.

## Стек

- Python 3.11
- FastAPI
- SQLAlchemy 2.0 (async)
- PostgreSQL 16
- Alembic
- Docker + Docker Compose
- Ruff, mypy, pre-commit, pytest

## Реализованные методы API

- `POST /departments/` - создать подразделение
- `POST /departments/{id}/employees/` - создать сотрудника в подразделении
- `GET /departments/{id}` - получить подразделение, сотрудников и поддерево
- `PATCH /departments/{id}` - переименовать или переместить подразделение
- `DELETE /departments/{id}` - удалить подразделение (`cascade` или `reassign`)
- `GET /health` - проверка доступности сервиса

## Бизнес-правила

- `Department.name`: trim, длина `1..200`
- Уникальность `Department.name` в рамках одного `parent_id`
- `Employee.full_name` и `Employee.position`: trim, длина `1..200`
- Нельзя создать сотрудника в несуществующем подразделении (`404`)
- Нельзя сделать подразделение родителем самого себя (`409`)
- Нельзя создавать циклы в дереве подразделений (`409`)
- `GET /departments/{id}`:
  - `depth` по умолчанию `1`, максимум `5`
  - `include_employees` по умолчанию `true`
- `DELETE /departments/{id}`:
  - `mode=cascade` удаляет подразделение с поддеревом и сотрудниками
  - `mode=reassign` переводит сотрудников в `reassign_to_department_id` и удаляет подразделение

## Структура проекта

```text
app/
  api/        # роутеры
  core/       # конфиг
  db/         # engine/session/dependencies
  models/     # ORM-модели
  schemas/    # Pydantic-схемы
  services/   # бизнес-логика
  main.py
alembic/
tests/
```

## Быстрый старт

1. Скопируйте env-файл:

```bash
cp .env.example .env
```

2. Поднимите контейнеры:

```bash
make up
```

3. Примените миграции:

```bash
make mig-up
```

4. Проверьте сервис:

```bash
curl http://localhost:8000/health
```

Ожидаемый ответ:

```json
{"status":"ok"}
```

## Миграции

```bash
make mig-current
make mig-up
make mig-new MIG_MSG="add something"
```

## Проверка качества

```bash
make check
```

Запускаются:

- ruff
- ruff-format
- mypy
- pytest

## Полезные команды Make

```bash
make up          # запустить сервисы
make down        # остановить сервисы
make logs        # смотреть логи api
make api-shell   # shell внутри api-контейнера
make run-local   # локальный запуск без Docker
make add         # git add .
make commit      # commit через commitizen
make test        # запустить тесты локально
make test-docker # запустить тесты в контейнере
```

## Примеры запросов

Создать подразделение:

```bash
curl -X POST "http://localhost:8000/departments/" \
  -H "Content-Type: application/json" \
  -d '{"name":"Engineering"}'
```

Создать сотрудника:

```bash
curl -X POST "http://localhost:8000/departments/1/employees/" \
  -H "Content-Type: application/json" \
  -d '{"full_name":"Ivan Ivanov","position":"Backend Developer","hired_at":"2025-06-01"}'
```

Получить дерево подразделения:

```bash
curl "http://localhost:8000/departments/1?depth=2&include_employees=true"
```

Обновить подразделение:

```bash
curl -X PATCH "http://localhost:8000/departments/1" \
  -H "Content-Type: application/json" \
  -d '{"name":"Engineering HQ"}'
```

Удалить с каскадом:

```bash
curl -X DELETE "http://localhost:8000/departments/1?mode=cascade"
```

Удалить с переводом сотрудников:

```bash
curl -X DELETE "http://localhost:8000/departments/1?mode=reassign&reassign_to_department_id=2"
```
