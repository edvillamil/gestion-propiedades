# Quickstart — Página de Propiedades en Cards

**Spec**: [spec.md](./spec.md) | **Plan**: [plan.md](./plan.md)

Cómo ver y verificar la página de propiedades con datos reales.

> Describe el estado del repositorio **al terminar** la spec 006.

## Ver la página

```bash
uv run uvicorn app.main:app --reload
```

- Abre `http://127.0.0.1:8000/` y pulsa **«Propiedades»** en el menú lateral, o
  navega directo a `http://127.0.0.1:8000/propiedades`.
- Verás una cuadrícula de cards, una por propiedad de la base, cada una con:
  imagen, título, dirección, habitaciones, baños, área (`m²`), precio (`$…/mes`)
  y una píldora de estado.
- Redimensiona la ventana: 3 columnas en escritorio, 2 en tablet
  (≤1023.98px), 1 en teléfono (≤639.98px).

## Verificar casos límite

- **Sin propiedades**: con la base vacía, la página responde `200` y muestra un
  estado vacío (no un error ni una cuadrícula vacía).
- **Imagen faltante**: una propiedad con `imagen` vacía muestra el marcador de
  reemplazo; una ruta rota se sustituye en el navegador (`onerror`).

## Las cuatro puertas + tokens

```bash
uv run ruff check .
uv run ruff format --check .
uv run mypy --strict app/modules
uv run pytest
uv run pytest tests/test_tokens_canonicos.py   # debe seguir en verde
```

## Qué queda fuera de esta spec

Filtros, búsqueda, paginación, ordenamiento configurable, detalle de propiedad y
acciones CRUD desde la card. Ninguno entra aquí (ver «No Alcance» del plan).
