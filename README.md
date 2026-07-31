# Realtor

Sistema de gestión inmobiliaria. Monolito modular único en Python: backend
FastAPI y vista Jinja2 + HTMX renderizada en servidor, en un mismo proyecto.

El estado y el rumbo del proyecto viven en `.specify/`, la única fuente de
verdad. El documento rector es
[`.specify/memory/constitution.md`](.specify/memory/constitution.md).

## Funcionalidades

Construidas de forma incremental con Spec-Driven Development (specs 001–008):

- **Home / tablero** (`/`): portada rediseñada con métricas reales de
  propiedades —**Disponibles** y **Rentadas** desde la base de datos; Ingresos y
  Vencidos quedan no operativos— y actividad reciente. Degrada con seguridad si
  la base no responde.
- **Listado de propiedades** (`/propiedades`): cuadrícula responsive de cards
  (3/2/1 según el dispositivo) con datos reales; imagen, título, dirección,
  habitaciones, baños, área, precio y estado.
- **Alta de propiedad** (`/propiedades/nueva`): formulario con validación de
  dominio (campos obligatorios, rangos), id autogenerado, estado inicial
  `disponible` e **imagen generada** (descargada de picsum y guardada en local;
  con reemplazo local si el servicio falla).
- **Edición de propiedad** (`/propiedades/{id}/editar`): formulario precargado
  con los datos actuales y el estado como desplegable; guarda con
  POST-Redirect-GET y confirmación en el listado.
- **Salud** (`/health`): estado de la aplicación y de la base de datos.

Validación de dominio consistente entre alta y edición: los envíos inválidos
desde la UI web responden con **HTML** y errores inline por campo (nunca un JSON
técnico), y no persisten datos parciales.

## Rutas

| Ruta | Método | Descripción |
|------|--------|-------------|
| `/` | GET | Home con métricas reales y actividad reciente |
| `/propiedades` | GET | Listado de propiedades en cards |
| `/propiedades/nueva` | GET · POST | Formulario de alta · crear |
| `/propiedades/{id}/editar` | GET · POST | Formulario de edición · guardar |
| `/health` | GET | Healthcheck (app + base de datos) |

## Arranque rápido

Requiere [`uv`](https://docs.astral.sh/uv/) y credenciales de un proyecto
PostgreSQL en Supabase.

```bash
cp .env.example .env          # y rellena tus credenciales
uv sync                       # instala dependencias (descarga Python 3.13 si falta)
uv run alembic upgrade head   # aplica el esquema (tabla de propiedades + seed)
uv run uvicorn app.main:app --reload
```

El servidor queda en `http://127.0.0.1:8000`. Comprueba `/health` (estado de la
app y la base de datos) y `/` (home).

Guía detallada, incluidos los problemas frecuentes de conexión con Supabase, en
[`.specify/specs/001-bootstrap-proyecto/quickstart.md`](.specify/specs/001-bootstrap-proyecto/quickstart.md).

## Puertas de calidad

```bash
uv run ruff check .
uv run ruff format --check .
uv run mypy --strict app/modules/
uv run pytest
uv run pytest tests/test_tokens_canonicos.py   # blindaje de tokens visuales (Principio VIII)
```

## Estructura

```text
app/
├── main.py            # ensamblado FastAPI y rutas transversales
├── modules/           # vertical slices de dominio (p. ej. propiedades, dashboard)
├── templates/         # vistas Jinja2 + componentes reutilizables
└── static/            # CSS propio, iconos vendoreados, JS
alembic/               # migraciones (esquema y seed)
tests/                 # pruebas de humo y de integridad de tokens
.specify/              # constitución, specs y planes (fuente de verdad)
```

Cada feature vive en su vertical slice (`app/modules/<feature>/`) con modelo,
repositorio, servicio y pruebas. Los **tokens visuales** (color, espaciado,
radio, sombra, tipografía) están blindados por el Principio VIII: cualquier
cambio requiere autorización en una spec y se verifica con
`tests/test_tokens_canonicos.py`.

## Flujo de trabajo (Spec-Driven Development)

El proyecto se construye con la metodología de Spec Kit: cada feature pasa por
`specify → clarify → plan → tasks → implement`, y sus artefactos quedan en
`.specify/specs/<NNN-feature>/`. Specs completadas: `001-bootstrap-proyecto`,
`002-blindar-tokens-visuales`, `003-redisenar-home`, `004-propiedades-base`,
`005-dashboard-datos-reales`, `006-pagina-propiedades-cards`,
`007-crear-propiedad`, `008-editar-propiedad`.

## Stack

Python 3.13 · FastAPI · SQLAlchemy 2 async · asyncpg · Alembic · Pydantic v2 ·
Jinja2 + HTMX · httpx · PostgreSQL (Supabase). Inmutable según el Principio IV de
la constitución.
