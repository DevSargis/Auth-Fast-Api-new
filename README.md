# Reliance

FastAPI project structured as a Modular Monolith with Layered Architecture.

## Architecture

- `app/api`: application-level router composition
- `app/core`: shared configuration and database setup
- `app/core/base_*`: shared base classes and types
- `app/user/apis`: request/response schemas and routers
- `app/user/services`: business logic
- `app/user/repositories`: data access
- `app/user/entities`: entities and ORM models
- `app/user/exceptions`: module-specific exceptions
- `app/user/dependencies.py`: dependency wiring

## Run locally

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
uvicorn app.main:app --reload
```

## Run with Docker

```bash
docker build -t reliance .
docker run --env-file .env -p 8000:8000 reliance
```

## DB migrations

```bash
alembic upgrade head
alembic downgrade -1
alembic revision -m "your migration name"
```

Migration files are stored in `alembic/versions`.
# Auth-Fast-Api-new
