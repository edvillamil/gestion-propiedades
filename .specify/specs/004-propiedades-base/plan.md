# Plan de Implementación: Base Inicial de Propiedades

**Rama**: `004-propiedades-base` | **Fecha**: 2026-07-19 | **Spec**: [spec.md](./spec.md)

**Entrada**: Especificación de feature en `.specify/specs/004-propiedades-base/spec.md`

## Resumen

Crear el primer módulo de dominio, `app/modules/propiedades/`, con la entidad
Propiedad persistente, su catálogo cerrado de estados y una migración escrita a
mano que crea la tabla y siembra **10 propiedades de Miami** de forma
idempotente. Es backend y datos: no expone endpoints ni vistas y no toca el
sistema visual.

El prompt fijó las reglas de gobernanza técnica como firmes (FR-G-001 a
FR-G-015); el plan decide **cómo** cumplirlas sin reabrirlas. Las tres decisiones
de más peso, todas verificadas contra el estado real (ver [research.md](./research.md)):

- **Migración a mano, no autogenerate** (D-001): controla el enum-una-vez, el
  seed con `ON CONFLICT` y el `downgrade` real, y **esquiva de raíz** el peligro
  D-016 (autogenerate borraría las tablas ajenas de Supabase).
- **Blindar `env.py` con `include_object`** (D-002): defensa para que cualquier
  autogenerate futuro nunca toque las tablas ajenas.
- **Timestamps server-side con `timestamptz` + trigger** (D-004): elimina el
  error *naive vs aware* (SC-005) y hace `updated_at` genuinamente gestionado por
  la base de datos.

## Contexto Técnico

**Lenguaje/Versión**: Python 3.13 (heredado).

**Dependencias principales**: **ninguna nueva**. SQLAlchemy 2.x async, asyncpg,
Alembic, Pydantic v2 — ya presentes. Auxiliares de BD vía `create_async_engine`
(asyncpg); prohibido psycopg2/psycopg (FR-G-015).

**Almacenamiento**: PostgreSQL gestionado (Supabase). Nueva tabla `propiedades`
encadenada sobre la baseline `b616af20a429`. Migraciones por el session pooler
(5432), heredado de la spec 001 (D-015 de aquella).

**Pruebas**: pytest + pytest-asyncio + httpx.AsyncClient. Pruebas del dominio en
`app/modules/propiedades/tests/` (Principio III). Idempotencia y catálogo se
prueban contra la base de datos.

**Calidad estática**: Ruff sin hallazgos (FR-016); mypy `--strict` sobre
`app/modules/propiedades` sin errores (FR-017, SC-006) — el ámbito ya cubre
`app/modules`.

**Plataforma objetivo**: servidor; capa de datos del monolito.

**Tipo de proyecto**: primer módulo de dominio (vertical slice).

**Objetivos de rendimiento**: N/A (seed de 10 filas). La operabilidad manda:
`upgrade`/`downgrade` en verde en un paso (SC-001, SC-004).

**Restricciones**: todas las FR-G (enum una vez, SQL enlazado parametrizado,
`CAST(:p AS uuid)`, sin `stamp`, downgrade real, timestamps server-side, async,
enum tipado, Pydantic frozen, vertical slice, sin exponer entidades ORM, asyncpg
en auxiliares); imagen local determinista (FR-008); todo en español (FR-019).

**Alcance/Escala**: 1 módulo nuevo, 1 migración con seed, 10 propiedades, 1 enum
de 4 valores, 1 filtro en `env.py`, pruebas de dominio. Sin endpoints ni vistas.

## Chequeo de Constitución

*PUERTA: debe pasar antes de la Fase 0. Reevaluado tras la Fase 1.*

Verificación contra la **constitución v1.2.0** (ocho principios).

| Principio | Veredicto | Sustento |
|---|---|---|
| **I. Solución única** | ✅ PASA | Módulo dentro del mismo monolito. No crea servicios ni repos paralelos. |
| **II. Spec-Driven Development** | ✅ PASA | Todo rastrea a la spec 004; cada regla y restricción es un FR/FR-G/SC numerado. |
| **III. Vertical Slice** | ✅ PASA | `app/modules/propiedades/` con models/schemas/repository/service/tests. Sin carpetas por capa técnica (FR-G-012, D-010). |
| **IV. Stack obligatorio** | ✅ PASA | SQLAlchemy 2.x async, Pydantic v2, Alembic, asyncpg. Cero dependencias nuevas. |
| **V. Calidad de dominio** | ✅ PASA | Lógica en `service.py`; `repository.py` solo datos; DTO `frozen=True`; estado como Enum tipado, sin strings mágicos; entidades ORM no expuestas (FR-G-009 a FR-G-013). |
| **VI. Idioma** | ✅ PASA | Documentación, docstrings y comentarios en español (FR-019). |
| **VII. Async-First** | ✅ PASA | `AsyncSession`, `AsyncEngine`; auxiliares con `create_async_engine`. `def` síncrono solo para cómputo puro (FR-G-014). |
| **VIII. Blindaje de Tokens Visuales** | ✅ PASA | Feature de backend; **cero** cambios de token (VTG-001). La comprobación de la spec 002 lo verifica (VTG-002, SC-009). |

**Resultado de la puerta**: **PASA los ocho principios, sin violaciones**. La
tabla de Seguimiento de Complejidad queda vacía.

**Reevaluación tras la Fase 1**: sin cambios. El diseño no introdujo
dependencias, capas fuera del slice, ni tokens. Sigue pasando los ocho
principios.

## Estructura del Proyecto

### Documentación (esta feature)

```text
.specify/specs/004-propiedades-base/
├── spec.md
├── plan.md                 # Este archivo
├── research.md             # 10 decisiones técnicas (D-001 a D-010)
├── data-model.md           # Entidad Propiedad, enum, timestamps, seed
├── quickstart.md           # Aplicar, verificar, recuperar (reset, nunca stamp)
├── contracts/
│   └── migracion-seed.md   # Contrato de la evolución de esquema + seed
├── checklists/
│   └── requirements.md
└── tasks.md                # Lo crea /speckit-tasks
```

### Código Fuente (raíz del repositorio)

```text
app/
├── modules/
│   ├── __init__.py                  # ya existe (vacío)
│   └── propiedades/                 # NUEVO módulo (vertical slice)
│       ├── __init__.py
│       ├── models.py                # Propiedad (Mapped[...], timestamptz)
│       ├── schemas.py               # DTO Pydantic v2 frozen
│       ├── repository.py            # acceso async (select/insert), sin lógica
│       ├── service.py               # validación de estado, construcción de las 10
│       └── tests/
│           └── test_propiedades.py  # catálogo, idempotencia, ciclo migración

alembic/
├── env.py                           # MODIFICADO: include_object (D-002) + import del modelo
└── versions/
    ├── b616af20a429_linea_base.py   # baseline (sin cambios)
    └── <rev>_crea_propiedades.py    # NUEVO: tabla + enum + trigger + seed idempotente

# NO SE TOCAN (verificación objetiva de la VTG):
#   app/static/css/app.css, .github/instructions/frontend.instructions.md
```

**Decisión de estructura**: vertical slice del Principio III para lo que la spec
entrega (capa de datos). `routes.py` y `templates/` no se crean con contenido
(FR-020). El seed vive en la migración, no en el módulo (D-005, D-010).

## Seguimiento de Complejidad

> Se llena **solo** si el Chequeo de Constitución tiene violaciones que justificar.

**No aplica.** El Chequeo de Constitución pasa los ocho principios sin
violaciones.

## Orden de Implementación

Derivado de las prioridades de la spec (P1 → P3). `/speckit-tasks` lo desarrolla
en tareas.

| # | Bloque | Entrega | Historia |
|---|---|---|---|
| 0 | **Preflight de base de datos** | Ejecutar la skill `db-preflight` (`scripts/db_preflight.py`) antes de aplicar cualquier migración: valida el estado de la base y decide upgrade/reset/abort. Automatiza la recuperación de FR-G-005 (reset ante drift, nunca `stamp`). Requiere `DATABASE_URL_DIRECT` apuntando al **session pooler** (5432), no al host directo IPv6-only (D-015 de la spec 001) | Prerrequisito operativo |
| 1 | **Blindar Alembic** | `include_object` en `env.py` (D-002) + import del modelo; confirmar `script.py.mako` versionado (D-008) | Prerrequisito (D-016) |
| 2 | **Modelo y enum** | `models.py` (Propiedad, `timestamptz`, UNIQUE de negocio) y `EstadoPropiedad(StrEnum)`; `schemas.py` DTO frozen | US1/US2 |
| 3 | **Migración: estructura** | `<rev>_crea_propiedades.py`: `create_table` que materializa el enum una vez (D-003), UNIQUE (titulo,direccion,ciudad), trigger `updated_at` (D-004); `downgrade` real que dropea trigger, tabla y tipo | US1/US3 |
| 4 | **Migración: seed idempotente** | En el `upgrade()`, `op.get_bind().execute(sa.text(INSERT ... ON CONFLICT DO UPDATE), params)` con las 10 propiedades de Miami e imagen local determinista (D-005, D-006) | US1 (P1) |
| 5 | **Capa de dominio async** | `repository.py` (acceso async) y `service.py` (validación de estado por el Enum, sin strings mágicos); DTO no exponen la entidad ORM | US2 |
| 6 | **Pruebas** | `tests/`: catálogo cerrado rechaza estado inválido; seed idempotente (2× → 10); ciclo upgrade→downgrade→upgrade; sin error naive/aware | US1–US3 |
| 7 | **Cierre de calidad** | `alembic upgrade head` en verde sobre limpio; ruff, mypy `--strict propiedades`, pytest; comprobación de tokens de la 002 en verde | US1–US3 |

**El bloque 1 es prerrequisito**: sin el filtro `include_object`, cualquier
`autogenerate` (aunque no lo usemos) deja la trampa D-016 activa.

## Riesgos

| Riesgo | Impacto | Mitigación |
|---|---|---|
| Autogenerate borra las tablas ajenas de Supabase (D-016) | Pérdida de datos ajenos | Migración a mano (D-001) + filtro `include_object` (D-002). No se ejecuta autogenerate |
| El reset de recuperación borra las tablas ajenas de la instancia compartida | Destruye datos de otro proyecto | `db-preflight` exige `--allow-reset` explícito y bloquea `APP_ENV=production`; documentar en quickstart; recomendar instancia/esquema dedicado (D-009) |
| `db-preflight` reporta `CONN_FAIL` | `implement` bloqueado (exit 20) | Corregir `DATABASE_URL_DIRECT` al session pooler 5432 (D-015). No es un fallo del script: es la puerta funcionando |
| `updated_at` no se gestiona server-side en el upsert | Viola FR-005 | Trigger `BEFORE UPDATE` (D-004), no `onupdate` de SQLAlchemy |
| Mezcla naive/aware en timestamps | Rompe SC-005 | `timestamptz` en ambos y `now()` server-side (D-004) |
| El enum choca por doble creación | Rompe SC-008 | Creación única vía `create_table`; drop explícito en downgrade (D-003) |
| Se toca un token sin querer | Rompe VTG | La comprobación de la spec 002 lo atrapa (bloque 7) |
