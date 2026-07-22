---
description: "Lista de tareas para la implementación de 004-propiedades-base"
---

# Tareas: Base Inicial de Propiedades

**Entrada**: Documentos de diseño en `.specify/specs/004-propiedades-base/`

**Prerrequisitos**: [plan.md](./plan.md), [spec.md](./spec.md), [research.md](./research.md), [data-model.md](./data-model.md), [contracts/](./contracts/)

**Pruebas**: **SÍ se incluyen.** El catálogo, la idempotencia y la reversibilidad se verifican con pytest + pytest-asyncio contra la base de datos (FR-018).

**Organización**: por los **bloques del Orden de Implementación** de `plan.md` (bloque 0 preflight + bloques 1 a 7). Cada bloque traza a una historia de usuario, salvo el 0 y el 1, que son prerrequisitos.

## Formato: `[ID] [P?] [Historia] Descripción`

- **[P]**: puede ejecutarse en paralelo — archivo distinto, sin dependencias pendientes
- **[Historia]**: a qué historia de usuario pertenece (US1–US3). Los bloques 0 y 1 no llevan etiqueta
- Cada tarea incluye la ruta exacta del archivo

## Convención de rutas

Vertical slice (Principio III): módulo en `app/modules/propiedades/`; migración en `alembic/versions/`; `env.py` en `alembic/`. Pruebas del módulo en `app/modules/propiedades/tests/`.

## Gobernanza técnica (recordatorio transversal)

Las FR-G-001 a FR-G-015 son **firmes**, no reabribles. Puntos que muerden en cada tarea de migración: enum una sola vez (FR-G-001), `op.get_bind().execute(sa.text(...), params)` (FR-G-002), `CAST(:p AS uuid)` (FR-G-003), sin `stamp` (FR-G-005), `downgrade` real (FR-G-006), `ON CONFLICT DO UPDATE` (FR-G-007), timestamps server-side (FR-G-008), asyncpg en auxiliares (FR-G-015). **Cero tokens** (VTG).

---

## Fase 0: Preflight de base de datos (prerrequisito operativo)

**Propósito**: no aplicar ninguna migración sin validar antes el estado de la base con la skill `db-preflight`.

**⚠️ BLOQUEANTE**: si el preflight devuelve exit 20, `implement` no continúa.

- [X] T0.1 Confirmar que `DATABASE_URL_DIRECT` del `.env` apunta al **session pooler** (host del pooler, puerto 5432), no al host directo IPv6-only `db.<ref>.supabase.co` (D-015 de la spec 001). Sin esto, el preflight y Alembic dan `CONN_FAIL`
- [X] T0.2 Ejecutar `uv run python scripts/db_preflight.py` e interpretar el JSON (`estado`, `permite_implement`) y el exit code (0/10 continúa; 20 aborta). Ante `DRIFTED` sobre base desechable, y **solo con autorización explícita del usuario**, usar `--allow-reset` (FR-G-005). **Nunca** `alembic stamp`

**Punto de control**: preflight en verde (exit 0/10) y base alineada; `implement` habilitado.

---

## Fase 1: Blindar Alembic (prerrequisito D-016)

**Propósito**: impedir que cualquier `autogenerate` futuro borre las tablas ajenas de Supabase.

- [X] T1.1 Añadir en `alembic/env.py` un `include_object` que devuelva `False` para tablas reflejadas que no estén en `target_metadata.tables`, de modo que autogenerate solo gestione las tablas del proyecto (D-002, D-016). Pasar `include_object` a `context.configure(...)` en las rutas online y offline
- [X] T1.2 Importar el modelo del dominio en `alembic/env.py` (`from app.modules.propiedades import models` o vía un agregador) para que `Base.metadata` incluya `propiedades` (D-002)
- [X] T1.3 Confirmar que `alembic/script.py.mako` está versionado en git (ya lo está desde la spec 001; FR-G-004, D-008). Sin acción si sigue trackeado

**Punto de control**: `env.py` filtra las tablas ajenas y conoce el modelo; `script.py.mako` versionado.

---

## Fase 2: Modelo, enum y schemas (US1/US2)

**Objetivo**: la entidad y su catálogo de estados en estilo SQLAlchemy 2.x async.

- [X] T2.1 [US2] Crear `app/modules/propiedades/__init__.py` y definir `EstadoPropiedad(StrEnum)` con los cuatro valores del catálogo (disponible, rentada, mantenimiento, inactiva) en `app/modules/propiedades/models.py` (FR-003, FR-G-010; sin strings mágicos)
- [X] T2.2 [US1] Definir el modelo `Propiedad` en `app/modules/propiedades/models.py` con `Mapped[...]` + `mapped_column` (FR-G-009): todos los atributos de negocio de `data-model.md`, `id` UUID PK, `estado` como `Enum(EstadoPropiedad, name="estado_propiedad")`, `imagen` como ruta local `String(500)` (FR-001, FR-008), `created_at`/`updated_at` como `timestamptz` con `server_default=func.now()` y **sin** enviarse desde Python (FR-005, FR-G-008, D-004)
- [X] T2.3 [US1] Declarar la restricción UNIQUE de negocio `(titulo, direccion, ciudad)` en el modelo (`UniqueConstraint`), objetivo del `ON CONFLICT` del seed (FR-004, D-005)
- [X] T2.4 [US2] Crear `app/modules/propiedades/schemas.py` con DTO Pydantic v2 `model_config = ConfigDict(frozen=True)` (FR-G-011): un `PropiedadOut` que **no** expone la entidad ORM (FR-G-013), con el estado tipado por el Enum

**Punto de control**: modelo, enum y DTO tipados; `mypy --strict app/modules/propiedades` limpio hasta aquí.

---

## Fase 3: Migración — estructura (US1/US3)

**Objetivo**: crear la tabla, el enum una sola vez, la UNIQUE y el trigger de `updated_at`, con downgrade real.

- [X] T3.1 [US1] Generar la revisión encadenada sobre `b616af20a429` y escribir el `upgrade()` **a mano** (no autogenerate, D-001): `op.create_table("propiedades", ...)` que persiste la entidad como estructura versionada (FR-002) y materializa el enum `estado_propiedad` **una sola vez** por su declaración en la columna (creación implícita, `create_type` por defecto); **sin** `CREATE TYPE` explícito en paralelo (FR-G-001, SC-008)
- [X] T3.2 [US1] En el mismo `create_table`, declarar PK `id`, la UNIQUE `(titulo, direccion, ciudad)` y las columnas `timestamptz` con `server_default=sa.func.now()` (D-004)
- [X] T3.3 [US3] Crear en el `upgrade()` la función y el trigger `BEFORE UPDATE` que fija `updated_at = now()` en cada actualización (server-side, cubre el `DO UPDATE` del seed) (FR-005, D-004)
- [X] T3.4 [US3] Escribir el `downgrade()` **real** (no `pass`, FR-G-006): dropear el trigger, la función, la tabla y **el tipo enum** `estado_propiedad` (PostgreSQL no lo borra al dropear la tabla), en orden inverso

**Punto de control**: `alembic upgrade head` crea la estructura; `downgrade` la revierte por completo.

---

## Fase 4: Migración — seed idempotente (US1 — P1) 🎯 MVP

**Objetivo**: sembrar las 10 propiedades de Miami de forma idempotente, en el mismo `upgrade()`.

**Prueba independiente**: aplicar la migración sobre base limpia deja 10; reejecutar el upsert mantiene 10.

- [X] T4.1 [US1] Definir las **10 propiedades de Miami** como datos fijos (título/dirección distintos, `ciudad="Miami"`, estado del catálogo, `imagen` local determinista por semilla estable) en la migración (FR-006, FR-008, FR-009, D-006)
- [X] T4.2 [US1] Sembrarlas en el `upgrade()` con `op.get_bind().execute(sa.text("INSERT ... ON CONFLICT (titulo, direccion, ciudad) DO UPDATE SET ..."), params)` (FR-G-002, FR-G-007): `CAST(:id AS uuid)` para el UUID (FR-G-003); el `DO UPDATE` **no** toca `created_at`; **no** se envían timestamps desde Python (FR-G-008). Idempotencia por clave de negocio (FR-007). Cardinalidad objetivo: 10 (SC-002)

**Punto de control**: US1 (P1) entregada. `alembic upgrade head` deja 10 propiedades de Miami en un solo paso (SC-001).

---

## Fase 5: Capa de dominio async (US2)

**Objetivo**: acceso a datos y validación de estado, en async, para las features futuras y las pruebas.

- [X] T5.1 [US2] Crear `app/modules/propiedades/repository.py` con funciones **async** que reciben `AsyncSession` como primer parámetro y solo acceden a datos (`select(...)`, conteo, obtención por identidad de negocio); sin lógica de negocio (FR-G-012, FR-G-014)
- [X] T5.2 [US2] Crear `app/modules/propiedades/service.py` con la lógica de dominio: validación de que el estado pertenece al catálogo (por el `Enum`, rechazando cualquier otro valor), y mapeo de la entidad ORM a `PropiedadOut` (FR-003, FR-G-012, FR-G-013). Retorna DTO, nunca la entidad SQLAlchemy

**Punto de control**: la capa de dominio async existe; el estado inválido se rechaza en `service.py`.

---

## Fase 6: Pruebas (US1–US3)

**Objetivo**: verificar catálogo cerrado, idempotencia y reversibilidad.

**Prueba independiente**: ejecutar la suite del módulo contra la base de datos.

- [X] T6.1 [P] [US2] En `app/modules/propiedades/tests/test_propiedades.py`, probar que un estado fuera del catálogo es **rechazado** (por el Enum / la validación de `service.py`) (FR-003, US2, caso límite)
- [X] T6.2 [P] [US1] Probar la **idempotencia**: ejecutar el `INSERT ... ON CONFLICT` dos veces consecutivas y afirmar que la cardinalidad de Miami sigue en **10** y las filas se actualizan en sitio, sin duplicar (SC-002)
- [X] T6.3 [P] [US2] Probar que **el 100 %** de las 10 propiedades tiene estado del catálogo e imagen local no vacía (SC-003, FR-009)
- [X] T6.4 [P] [US3] Probar el ciclo **upgrade → downgrade → upgrade** completo y que termina en éxito con `downgrade` real (SC-004, FR-G-006)
- [X] T6.5 [P] [US3] Probar que los timestamps son `timestamptz` (aware) y que la actualización no produce error *naive vs aware* (SC-005, D-004)

**Punto de control**: US1–US3 verificadas en pruebas.

---

## Fase 7: Cierre de calidad (US1–US3)

**Objetivo**: aplicar la migración en verde y dejar todas las puertas limpias.

- [X] T7.1 Aplicar `uv run alembic upgrade head` sobre `public` limpio (tras el preflight de la Fase 0) y confirmar que termina **en verde**, sin intervención manual y **sin `stamp`** (SC-001, FR-G-005). Verificar que el enum no chocó por doble declaración (SC-008)
- [X] T7.2 Ejecutar `uv run ruff check .` y `uv run ruff format --check .` y dejarlos limpios (FR-016)
- [X] T7.3 Ejecutar `uv run mypy --strict app/modules/propiedades` sin errores (FR-017, SC-006)
- [X] T7.4 Ejecutar `uv run pytest` (incluidas las pruebas del módulo) en verde (FR-018)
- [X] T7.5 Confirmar que **ningún** script auxiliar de mantenimiento usa `psycopg2`/`psycopg`: `scripts/` usa asyncpg vía `create_async_engine` (FR-G-015, SC-007). Verificar de paso que toda la documentación de esta spec está **en español** (FR-019)
- [X] T7.6 Ejecutar `uv run pytest tests/test_tokens_canonicos.py` y confirmar que la comprobación de tokens de la spec 002 sigue **en verde**: cero cambios de token (VTG-001, VTG-002, SC-009)

**Punto de control**: migración aplicada, cuatro puertas + preflight + tokens en verde. Spec 004 cerrada.

---

## Cobertura

**Requisitos funcionales**: FR-001..FR-020 y FR-G-001..FR-G-015 tienen tarea. Trazas clave: FR-G-001 (T3.1), FR-G-002/003/007 (T4.2), FR-G-004 (T1.3), FR-G-005 (T0.2, T7.1), FR-G-006 (T3.4, T6.4), FR-G-008 (T2.2, T4.2), FR-G-009..013 (T2.x, T5.x), FR-G-014 (T5.1), FR-G-015 (T7.5).

**Criterios de éxito**: SC-001 (T4.2/T7.1), SC-002 (T6.2), SC-003 (T6.3), SC-004 (T6.4), SC-005 (T6.5), SC-006 (T7.3), SC-007 (T7.5), SC-008 (T3.1/T7.1), SC-009 (T7.6).

## Dependencias y Orden de Ejecución

### Dependencias entre fases

- **Fase 0 (Preflight)**: sin dependencias. **Bloquea todo**: no se migra sin base validada
- **Fase 1 (Blindar Alembic)**: independiente de la 0 en cuanto a edición de `env.py`, pero debe estar antes de generar la revisión
- **Fase 2 (Modelo)**: depende de la Fase 1 (el import del modelo en `env.py`)
- **Fase 3 (Migración estructura)**: depende de la Fase 2 (el modelo define la tabla)
- **Fase 4 (Seed)**: depende de la Fase 3 (la tabla y la UNIQUE deben existir) → MVP de US1
- **Fase 5 (Dominio async)**: depende de la Fase 2 (el modelo); independiente del seed
- **Fase 6 (Pruebas)**: depende de las fases 3–5 (estructura, seed y dominio)
- **Fase 7 (Cierre)**: depende de todo lo anterior

### Dependencias entre historias

- **US1 (P1)**: fases 2, 3, 4. El MVP: base de propiedades sembrada
- **US2 (P2)**: fases 2, 5. El catálogo cerrado y la capa de dominio
- **US3 (P3)**: fases 3, 6. La reversibilidad y seguridad de la evolución

### Oportunidades de paralelismo

- **Fase 6**: T6.1 a T6.5 son casos independientes; pueden escribirse en paralelo (conviven en el mismo archivo de test)
- La Fase 5 (dominio async) puede avanzar en paralelo con las fases 3–4 (migración), por tocar archivos distintos

---

## Estrategia de Implementación

### MVP primero (US1)

1. Fase 0 — preflight (**bloqueante**)
2. Fase 1 — blindar Alembic
3. Fases 2–4 — modelo, migración y seed
4. **PARAR Y VALIDAR**: `alembic upgrade head` deja 10 propiedades de Miami
5. Ya hay una base de propiedades realista sobre la que construir

### Entrega incremental

1. Fases 0–1 → base validada y Alembic blindado
2. Fases 2–4 → **US1: propiedades sembradas (MVP)**
3. Fase 5 → US2: catálogo y dominio async
4. Fase 6 → US3 + verificación de todas las historias
5. Fase 7 → cierre con puertas, preflight y tokens en verde

### Riesgo que puede detener la ejecución

| Riesgo | Fase | Qué hacer |
|---|---|---|
| Preflight `CONN_FAIL` | T0.1/T0.2 | Corregir `DATABASE_URL_DIRECT` al session pooler 5432 (D-015). No es un fallo del script |
| Historial de Alembic inconsistente | T0.2 | `db_preflight.py --allow-reset` con autorización; **nunca** `stamp` (FR-G-005) |
| El reset borra tablas ajenas de la instancia compartida | T0.2 | Usar esquema/instancia dedicada; `--allow-reset` está bloqueado en `APP_ENV=production` |
| El enum choca por doble creación | T3.1 | Creación única vía `create_table`; drop explícito en downgrade (FR-G-001) |

---

## Notas

- Tareas `[P]` = archivos o casos independientes, sin dependencias pendientes
- La etiqueta `[Historia]` traza cada tarea a su historia de usuario
- Marcar cada tarea completada como `[X]`, según exige la constitución
- Numeración `T<fase>.<orden>` según lo pedido, con Fase 0 para el preflight
- **Migración a mano, no autogenerate** (D-001): es la decisión que evita el peligro D-016 y da control sobre enum-una-vez, seed y downgrade real
