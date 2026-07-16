# Plan de Implementación: Bootstrap del Proyecto

**Rama**: `001-bootstrap-proyecto` | **Fecha**: 2026-07-15 | **Spec**: [spec.md](./spec.md)

**Entrada**: Especificación de feature en `.specify/specs/001-bootstrap-proyecto/spec.md`

## Resumen

Levantar el esqueleto técnico y visual de Realtor: una aplicación FastAPI que
arranca, expone `/health` con verificación real de base de datos y `/` con un
tablero de demostración que fija el sistema visual definitivo, más la línea base
de Alembic y las cuatro puertas de calidad. La zona de módulos de dominio queda
preparada y vacía para la spec 002.

El enfoque técnico está determinado casi por completo por el Principio IV de la
constitución, que fija un stack inmutable. El trabajo real de este plan fue por
tanto verificar la viabilidad del stack en el entorno concreto y resolver los
puntos que la spec dejó abiertos. La investigación destapó un **bloqueo real**:
las dependencias que la spec fija no instalan en el Python del andamiaje. Ver
D-001 y D-002 en [research.md](./research.md).

## Contexto Técnico

**Lenguaje/Versión**: Python **3.13** (`requires-python = ">=3.13"`).
Requiere corregir el andamiaje actual, que declara `>=3.14`. Ver D-001.

**Nombre del paquete**: `realtor` (FR-028). Requiere corregir `pyproject.toml`,
que hoy declara `name = "sdd"`. Ver D-012.

**Dependencias principales**: FastAPI `~=0.136.0` (con extra `standard`), SQLAlchemy
`~=2.0.36` (extra `asyncio`), asyncpg `~=0.30.0`, Alembic `~=1.14.0`, Pydantic
`~=2.10.0`, pydantic-settings `~=2.7.0`, Jinja2 `~=3.1.4`, python-multipart
`~=0.0.20`. Rangos conservados sin cambios respecto a la spec — son correctos en
3.13 (D-002).

**Almacenamiento**: PostgreSQL 13+ gestionado en Supabase. Doble ruta: pooler en
modo transacción (`DATABASE_URL`, 6543) para runtime; conexión directa
(`DATABASE_URL_DIRECT`, 5432) para Alembic. Ver D-003.

**Pruebas**: pytest `~=8.3.0` + pytest-asyncio `~=0.25.0` (`asyncio_mode = "auto"`)
+ httpx `~=0.28.0` con `ASGITransport` en memoria. Ver D-010.

**Calidad estática**: Ruff `~=0.8.0` (`target-version = "py313"`,
`line-length = 88`, reglas `E, F, I, B, UP, ASYNC`) y mypy `~=1.13.0` en modo
`--strict` sobre `app/modules/`. Ver D-011 y D-009.

**Plataforma objetivo**: servidor Linux (desarrollo en Windows). Aplicación web
renderizada en servidor.

**Tipo de proyecto**: monolito modular único — FastAPI + Jinja2 + HTMX en un solo
proyecto Python (Principio I).

**Objetivos de rendimiento**: `/health` responde en <1s con la base de datos sana
y <5s reportando fallo (SC-002); tablero utilizable en <2s (SC-003).

**Restricciones**: cero peticiones a dominios externos en runtime (SC-005); sin
autenticación (fuera de alcance); prepared statements desactivados por el pooler
(D-003); plazo de 3s en la comprobación de salud (D-004).

**Escala/Alcance**: 2 endpoints, 8 componentes, 13 iconos, 1 migración vacía,
4 casos de prueba de humo. Sin usuarios concurrentes que dimensionar — es un
bootstrap.

## Chequeo de Constitución

*PUERTA: debe pasar antes de la Fase 0. Reevaluado tras la Fase 1.*

Verificación contra la **constitución v1.0.0** (los siete principios).

| Principio | Veredicto | Sustento |
|---|---|---|
| **I. Solución única y compartida** | ✅ PASA | Un solo proyecto Python, un repositorio. Frontend y backend en el mismo monolito. No se crean servicios paralelos. |
| **II. Spec-Driven Development** | ✅ PASA | Todo el trabajo rastrea a `spec.md` 001. Ninguna spec previa pendiente. Los puntos diferidos se resolvieron en research (D-005, D-006), no en código improvisado. |
| **III. Vertical Slice Architecture** | ✅ PASA | `app/modules/` queda vacío por FR-001; no se crea código de negocio. No se crean carpetas globales por capa técnica. Ver D-008. |
| **IV. Stack Tecnológico Obligatorio** | ✅ PASA | Stack exacto. Cero dependencias fuera de las listadas. Python 3.13 satisface «3.13+» (D-001). HTMX vendoreado, CSS propio, iconos Lucide ISC vendoreados (D-007). |
| **V. Calidad de Dominio y Contratos** | ✅ PASA | Sin dominio que ubicar (no hay `service.py`). Schemas Pydantic con `frozen=True`. Errores con modelo tipado, no `dict` libres. Logging estructurado (D-005). Ver nota abajo. |
| **VI. Idioma y Documentación** | ✅ PASA | Todo `.md`, docstrings y comentarios en español. |
| **VII. Async-First** | ✅ PASA | Todo I/O asíncrono: engine, sesión, `SELECT 1` de salud, `env.py` de Alembic, cliente de pruebas. `def` síncrono solo en cómputo puro. |

**Nota sobre el Principio V (`/health` con 503)**: el principio admite
`HTTPException` **o** «un modelo de error tipado bien definido». Se elige la
segunda vía, con un schema Pydantic y código de estado explícito, porque
FR-009 exige que el cuerpo de error tenga la misma forma que el de éxito y
`HTTPException` serializa a `{"detail": ...}`. No es una excepción al principio:
es la opción que el propio principio contempla. Ver D-004.

**Resultado de la puerta**: **PASA sin violaciones**. La tabla de Seguimiento de
Complejidad queda vacía.

**Reevaluación tras la Fase 1**: sin cambios. El diseño no introdujo entidades,
capas ni dependencias nuevas. Sigue pasando los siete principios.

### Desviaciones respecto a la petición original (no son violaciones)

Dos puntos donde este plan se aparta de lo que decía el prompt inicial, ambos
por hallazgos verificados y ambos a favor de la spec:

1. **Python 3.13 frente al 3.14 del andamiaje**: `pyproject.toml` y
   `.python-version` se corrigen a 3.13. No contradice la spec — la **cumple**;
   lo que se corrige es la plantilla `uv init`. Ver D-001.
2. **pgcrypto descartado**: el prompt planteaba pgcrypto para
   `gen_random_uuid()`. La premisa era falsa (está en el core desde PG 13) y la
   clarificación cerró la baseline como vacía. Ver FR-012.
3. **Nombre del paquete `sdd` → `realtor`**: no lo pedía el prompt, pero lo
   ordena la constitución con plazo «antes de la primera feature». Incorporado
   como FR-028 tras la auditoría de consistencia. Ver D-012.

## Estructura del Proyecto

### Documentación (esta feature)

```text
.specify/specs/001-bootstrap-proyecto/
├── spec.md              # Especificación (con Clarificaciones)
├── plan.md              # Este archivo
├── research.md          # Fase 0: 12 decisiones técnicas (D-001 a D-012)
├── data-model.md        # Fase 1: entidades (sin dominio)
├── quickstart.md        # Fase 1: arranque en 3 comandos
├── contracts/
│   ├── health.md        # Contrato de GET /health
│   └── dashboard.md     # Contrato de GET /
├── checklists/
│   └── requirements.md  # Checklist de calidad de la spec
└── tasks.md             # Fase 2 (lo crea /speckit-tasks, NO este comando)
```

### Código Fuente (raíz del repositorio)

```text
app/
├── __init__.py
├── main.py                      # App FastAPI, montaje de estáticos, GET /health y GET /
├── config.py                    # Settings con pydantic-settings
├── database.py                  # AsyncEngine + Base + get_session
├── modules/
│   └── __init__.py              # Vacío a propósito (FR-001) — la spec 002 lo puebla
├── static/
│   ├── css/
│   │   └── app.css              # 7 secciones + tokens en :root
│   ├── vendor/
│   │   └── htmx.min.js          # Vendoreado, sin CDN
│   └── icons/
│       ├── LICENSE              # Aviso ISC de Lucide (FR-017a)
│       └── *.svg                # 13 iconos oficiales sin alterar
└── templates/
    ├── base.html                # Sidebar + main + #flash-zone
    ├── dashboard.html           # Tablero demo (extiende base.html)
    ├── macros/
    │   └── icons.html           # Macro icon(nombre, size, class)
    └── components/
        ├── _sidebar.html        # ┐
        ├── _navbar.html         # │
        ├── _tarjeta_metrica.html│ 7 terminados (FR-020)
        ├── _accesos_rapidos.html│
        ├── _badge_estado.html   # │
        ├── _form_field.html     # │
        ├── _alerta.html         # ┘
        └── _card_propiedad.html # Esqueleto con contrato documentado (FR-020a)

alembic/
├── env.py                       # Async, lee DATABASE_URL_DIRECT
├── script.py.mako
└── versions/
    └── <rev>_baseline.py        # Vacía: upgrade() y downgrade() con pass (FR-012)

tests/
├── __init__.py
├── conftest.py                  # Fixture de cliente ASGI + override de get_session
└── test_smoke.py                # Salud (200 y 503) + tablero

alembic.ini
pyproject.toml                   # Modificado: name, requires-python, deps, ruff, mypy, pytest
.python-version                  # Modificado: 3.14 → 3.13
.env.example                     # Documenta las 4 variables, sin valores reales
uv.lock                          # Generado por uv sync
```

**Decisión de estructura**: estructura única de monolito modular, tomada literalmente
de la sección «Estructura del Repositorio» de la constitución. No se eligió entre
opciones: el Principio I la impone y el Principio III prohíbe alternativas por
capa técnica.

Dos matices que este plan resuelve y conviene explicitar:

- **`app/modules/` vacío**: es intencional (FR-001, D-008). Los dos endpoints
  viven en `app/main.py` porque ninguno es dominio de negocio. Crear un módulo
  aquí obligaría a inventar `service.py` y `models.py` vacíos, anticipación que
  el Principio III prohíbe.
- **`tests/` en la raíz**: las instrucciones de backend fijan `tests/` dentro de
  cada módulo, pero esa regla aplica a `app/modules/**` y estas pruebas cubren
  `app/main.py`. Sin conflicto. Ver D-010.

## Seguimiento de Complejidad

> Se llena **solo** si el Chequeo de Constitución tiene violaciones que justificar.

**No aplica.** El Chequeo de Constitución pasa los siete principios sin
violaciones, antes y después del diseño. No hay complejidad que justificar.

## Orden de Implementación

Derivado de las prioridades de la spec (P1 → P3) y de las dependencias reales
entre artefactos. `/speckit-tasks` lo desarrollará en tareas.

| # | Bloque | Entrega | Historia |
|---|---|---|---|
| 1 | **Cimientos** | Corregir `pyproject.toml`: suelo a 3.13 (D-001), nombre a `realtor` (D-012), dependencias y configuración de las 4 puertas (D-011); `.python-version` a 3.13; `uv sync` verde | Habilita todo |
| 2 | **Configuración y datos** | `config.py`, `database.py`, `.env.example` | US1 |
| 3 | **Salud** | `GET /health` con contrato 200/503 y plazo de 3s | US1 (P1) |
| 4 | **Sistema visual** | `app.css` con tokens, HTMX vendoreado, 13 iconos + LICENSE, macro de iconos | US2 |
| 5 | **Layout y componentes** | `base.html`, los 7 componentes terminados, el esqueleto de `_card_propiedad` | US2 (P2) |
| 6 | **Tablero** | `GET /` con las 3 tarjetas (D-006) y responsive 1024/640 | US2 (P2) |
| 7 | **Migraciones** | `alembic/` async + baseline vacía | US3 (P3) |
| 8 | **Cierre de calidad** | Pruebas de humo; ruff, mypy y pytest en verde | US4 (P3) |

**El bloque 1 es bloqueante y debe ir primero**: sin la corrección a 3.13, `uv
sync` falla y ningún otro bloque puede verificarse (D-002).

## Riesgos

| Riesgo | Impacto | Mitigación |
|---|---|---|
| No hay acceso a red para descargar los iconos oficiales | Bloquea el bloque 4 | Depositar los 13 SVG a mano en `app/static/icons/`. **Nunca** generarlos (FR-017a) |
| No hay credenciales de Supabase | `/health` no verificable en vivo; bloquea el bloque 7 | Los bloques 1–6 y 8 no las necesitan: las pruebas de humo sustituyen `get_session` (D-010). La baseline exige base de datos real |
| `uv` descarga Python 3.13 en la primera ejecución | Primer `uv sync` más lento | Verificado: `uv venv -p 3.13` funciona sin intervención |
| `mypy --strict app/modules/` pasa en vacío | Falsa sensación de cobertura | Documentado en D-009; ampliar el ámbito en una spec futura |
