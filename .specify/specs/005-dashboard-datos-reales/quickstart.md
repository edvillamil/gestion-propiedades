# Quickstart — Dashboard con Datos Reales

**Spec**: [spec.md](./spec.md) | **Plan**: [plan.md](./plan.md)

Cómo ver y verificar la Home con métricas reales de propiedades.

> Describe el estado del repositorio **al terminar** la spec 005.

## Ver la Home con datos reales

```bash
uv run uvicorn app.main:app --reload
```

Abre `http://127.0.0.1:8000/`. Las tarjetas de métrica ahora muestran:

- **Disponibles**: número real de propiedades en estado `disponible`.
- **Rentadas**: número real en estado `rentada`.
- **Ingresos del mes** y **Vencidos**: «—» con «No disponible» (no operativas en
  esta iteración).

Cambia el estado de una propiedad en la base y recarga: los conteos cambian.

## Verificar la degradación ante base caída

Con la base inaccesible (p. ej. `DATABASE_URL` inválida), la Home **no rompe**:
responde `200` y muestra Disponibles/Rentadas como «No disponible» (no 0). El
fallo queda en el log.

## Las cuatro puertas + tokens

```bash
uv run ruff check .
uv run ruff format --check .
uv run mypy --strict app/modules
uv run pytest
uv run pytest tests/test_tokens_canonicos.py   # debe seguir en verde
```

## Qué queda para una spec futura

**Ingresos y vencidos reales** requieren un modelo de rentas/pagos que hoy no
existe. Cuando exista, se sustituye el modo no operativo por el cálculo real.
