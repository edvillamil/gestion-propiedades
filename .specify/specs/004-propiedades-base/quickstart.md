# Quickstart — Base Inicial de Propiedades

**Spec**: [spec.md](./spec.md) | **Plan**: [plan.md](./plan.md)

Cómo aplicar la evolución, verificar el seed y recuperar ante un historial roto.

> Describe el estado del repositorio **al terminar** la spec 004. Durante la
> implementación aún no aplica.

## Aplicar la evolución (un solo paso)

```bash
uv run alembic upgrade head
```

Sobre un esquema `public` limpio, esto crea la tabla `propiedades`, su enum de
estados, el trigger de `updated_at` y siembra **10 propiedades de Miami**.
Termina en verde sin intervención manual (SC-001).

> Recuerda (spec 001, D-015): Alembic usa el **session pooler** (puerto 5432),
> no la conexión directa `db.<ref>` (IPv6-only). `DATABASE_URL_DIRECT` en tu
> `.env` debe apuntar al host del pooler con puerto 5432.

## Verificar

Consultando el conteo de propiedades directamente en la base (pseudocódigo; el
repositorio async del módulo expone el acceso real):

```sql
SELECT count(*) FROM propiedades WHERE ciudad = 'Miami';   -- debe dar 10
```

- **10 propiedades** de Miami, todas con estado del catálogo e imagen local
  (SC-002, SC-003).
- **Idempotencia**: volver a ejecutar el seed mantiene la cardinalidad en 10; las
  filas existentes se actualizan en sitio, no se duplican.

## Ciclo de reversibilidad (SC-004)

```bash
uv run alembic downgrade -1   # revierte la creación: dropea trigger, tabla y enum
uv run alembic upgrade head   # vuelve a crear y sembrar
```

El `downgrade` es **real** (no `pass`): deja el esquema como antes de esta
evolución (FR-G-006).

## Puertas de calidad

```bash
uv run ruff check .
uv run ruff format --check .
uv run mypy --strict app/modules/propiedades
uv run pytest
```

Todas en verde, incluida la comprobación de tokens de la spec 002 (que sigue
verde: esta feature no toca el frontend).

## Recuperación ante historial inconsistente (FR-G-005)

Si Alembic reporta una revisión que no existe, o el esquema quedó a medias, la
**única** recuperación permitida es reiniciar el esquema y reaplicar:

```sql
DROP SCHEMA public CASCADE;
CREATE SCHEMA public;
```

```bash
uv run alembic upgrade head
```

Está **PROHIBIDO** `alembic stamp` como atajo (FR-G-005).

> ⚠️ **Cuidado en instancia compartida**: `DROP SCHEMA public CASCADE` borra
> **todas** las tablas del esquema, incluidas las ajenas preexistentes de la
> instancia de Supabase (`User`, `Invoice`, `InvoiceItem`, `messages`; ver D-016
> de la spec 001). Usa un esquema o instancia **dedicada** a Realtor antes de
> ejecutar un reset.

## Problemas frecuentes

| Síntoma | Causa | Solución |
|---|---|---|
| `getaddrinfo failed` al migrar | `DATABASE_URL_DIRECT` apunta a la conexión directa IPv6-only | Usar el session pooler (5432), ver D-015 de la spec 001 |
| `type "estado_propiedad" already exists` | Se intentó crear el enum dos veces | El enum se crea solo por `create_table`; no invocar `CREATE TYPE` aparte (FR-G-001) |
| Error de fecha *naive vs aware* | Timestamp sin zona o enviado desde Python | `timestamptz` + server-side; no enviar fechas (FR-005, D-004) |
| Alembic pide una revisión inexistente | Historial inconsistente | Reset de esquema + `upgrade head`; **nunca** `stamp` (FR-G-005) |
| El seed duplica filas | Falta la UNIQUE de negocio o el `ON CONFLICT` | UNIQUE `(titulo, direccion, ciudad)` + `ON CONFLICT ... DO UPDATE` (D-005) |
