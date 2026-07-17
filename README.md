# Realtor

Sistema de gestión inmobiliaria. Monolito modular único en Python: backend
FastAPI y vista Jinja2 + HTMX renderizada en servidor, en un mismo proyecto.

El estado y el rumbo del proyecto viven en `.specify/`, la única fuente de
verdad. El documento rector es
[`.specify/memory/constitution.md`](.specify/memory/constitution.md).

## Arranque rápido

Requiere [`uv`](https://docs.astral.sh/uv/) y credenciales de un proyecto
PostgreSQL en Supabase.

```bash
cp .env.example .env          # y rellena tus credenciales
uv sync                       # instala dependencias (descarga Python 3.13 si falta)
uv run alembic upgrade head   # aplica la línea base del esquema
uv run uvicorn app.main:app --reload
```

El servidor queda en `http://127.0.0.1:8000`. Comprueba `/health` (estado de la
app y la base de datos) y `/` (tablero de demostración).

Guía detallada, incluidos los problemas frecuentes de conexión con Supabase, en
[`.specify/specs/001-bootstrap-proyecto/quickstart.md`](.specify/specs/001-bootstrap-proyecto/quickstart.md).

## Puertas de calidad

```bash
uv run ruff check .
uv run ruff format --check .
uv run mypy --strict app/modules/
uv run pytest
```

## Stack

Python 3.13 · FastAPI · SQLAlchemy 2 async · asyncpg · Alembic · Pydantic v2 ·
Jinja2 + HTMX · PostgreSQL (Supabase). Inmutable según el Principio IV de la
constitución.
