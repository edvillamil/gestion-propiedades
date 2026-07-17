---
description: "Lista de tareas para la implementación de 001-bootstrap-proyecto"
---

# Tareas: Bootstrap del Proyecto

**Entrada**: Documentos de diseño en `.specify/specs/001-bootstrap-proyecto/`

**Prerrequisitos**: [plan.md](./plan.md), [spec.md](./spec.md), [research.md](./research.md), [data-model.md](./data-model.md), [contracts/](./contracts/)

**Pruebas**: **SÍ se incluyen.** FR-025 las exige explícitamente («incluir pruebas de humo que cubran el endpoint de salud y el tablero»). Se limitan a humo: las pruebas de dominio están fuera de alcance.

**Organización**: por los **8 bloques del Orden de Implementación** de `plan.md`. Cada bloque traza a una historia de usuario de `spec.md`, salvo el bloque 1, que las habilita todas.

## Formato: `[ID] [P?] [Historia] Descripción`

- **[P]**: puede ejecutarse en paralelo — archivo distinto, sin dependencias pendientes
- **[Historia]**: a qué historia de usuario pertenece (US1–US4). El bloque 1 no lleva etiqueta: es transversal
- Cada tarea incluye la ruta exacta del archivo

## Convención de rutas

Monolito modular único (Principio I): `app/` en la raíz, `tests/` en la raíz, `alembic/` en la raíz. Ver la Estructura del Proyecto en `plan.md`.

---

## Fase 1: Cimientos (habilita todo)

**Propósito**: dejar el proyecto instalable y con las puertas de calidad configuradas.

**⚠️ BLOQUEANTE**: sin esta fase `uv sync` falla y **ninguna otra fase puede verificarse**. La investigación D-002 demostró que las dependencias no instalan en el Python que trae el andamiaje.

- [X] T1.1 [P] Corregir `.python-version`: cambiar `3.14` por `3.13` (D-001)
- [X] T1.2 Corregir la identidad y el suelo en `pyproject.toml`: `name = "realtor"` en lugar de `"sdd"` (FR-028, D-012), `requires-python = ">=3.13"` en lugar de `">=3.14"` (D-001), y descripción del proyecto en español
- [X] T1.3 Declarar las dependencias de producción en `pyproject.toml` con los rangos exactos de `plan.md`: `fastapi[standard]~=0.136.0`, `sqlalchemy[asyncio]~=2.0.36`, `asyncpg~=0.30.0`, `alembic~=1.14.0`, `pydantic~=2.10.0`, `pydantic-settings~=2.7.0`, `jinja2~=3.1.4`, `python-multipart~=0.0.20` (FR-027)
- [X] T1.4 Declarar las dependencias de desarrollo en `pyproject.toml` como dependency-group `dev`: `pytest~=8.3.0`, `pytest-asyncio~=0.25.0`, `httpx~=0.28.0`, `ruff~=0.8.0`, `mypy~=1.13.0` (FR-027)
- [X] T1.5 Configurar las tres puertas de calidad en `pyproject.toml` con los valores de D-011: `[tool.ruff]` con `target-version = "py313"` y `line-length = 88`; `[tool.ruff.lint]` con `select = ["E", "F", "I", "B", "UP", "ASYNC"]`; `[tool.mypy]` con `strict = true` y `files = ["app/modules"]`; `[tool.pytest.ini_options]` con `asyncio_mode = "auto"` (FR-023, FR-024, FR-025)
- [X] T1.6 Ejecutar `uv sync` y verificar que genera `uv.lock` **sin errores y sin compilar nada desde fuente** (FR-027). Si aparece `Microsoft Visual C++ 14.0 or greater is required`, T1.1 o T1.2 quedaron mal: se está resolviendo contra 3.14 (D-002)
- [X] T1.7 [P] Crear el árbol de carpetas de `app/` según la Estructura del Proyecto de `plan.md`: `app/__init__.py`, `app/modules/__init__.py` (vacío a propósito, FR-001), `app/static/css/`, `app/static/vendor/`, `app/static/icons/`, `app/templates/components/`, `app/templates/macros/`
- [X] T1.8 [P] Verificar que `.gitignore` excluye `.env` y `.venv/`; añadirlos si faltan (FR-004) — ya estaban presentes, sin cambios

**Punto de control**: `uv sync` en verde. El proyecto es instalable en una máquina limpia sin compilador de C++.

---

## Fase 2: Configuración y datos (US1)

**Propósito**: leer configuración validada del entorno y proveer sesión de base de datos por petición.

- [X] T2.1 [US1] Crear `app/config.py` con la clase `Settings(BaseSettings)` y los cuatro campos de `data-model.md`: `database_url` y `database_url_direct` como `PostgresDsn` **sin valor por defecto** (para que su ausencia rompa el arranque, FR-003), `app_env` como `Literal["local","staging","production"]` con defecto `"local"`, y `log_level` como `Literal["DEBUG","INFO","WARNING","ERROR"]` con defecto `"INFO"`. Usar `Literal` y no `str`: el Principio V prohíbe strings mágicos. Instancia única a nivel de módulo (FR-002)
- [X] T2.2 [P] [US1] Crear `.env.example` documentando las cuatro variables **sin valores reales**, indicando el puerto de cada URL: `DATABASE_URL` al 6543 (pooler) y `DATABASE_URL_DIRECT` al 5432 (directa) (FR-004)
- [X] T2.3 [US1] Crear `app/database.py` con `AsyncEngine` sobre `settings.database_url` y `connect_args` según D-003: `statement_cache_size=0`, `prepared_statement_cache_size=0` y `ssl="require"` (FR-006). Declarar `Base` (`DeclarativeBase`) y la dependencia `async def get_session()` que cede un `AsyncSession` y lo libera en `finally`, tanto en éxito como en error (FR-005)

**Punto de control**: `python -c "from app.config import settings"` falla nombrando el campo ausente si `.env` está incompleto, y pasa si está completo.

---

## Fase 3: Salud (US1 — P1) 🎯 MVP

**Objetivo**: un endpoint que distingue «la aplicación responde» de «la base de datos responde».

**Prueba independiente**: levantar el servidor y consultar `/health`. Con la base de datos accesible responde `200`; sin ella, `503`. Ver [contracts/health.md](./contracts/health.md).

- [X] T3.1 [US1] Crear `app/main.py` con la instancia `FastAPI` y la configuración de logging: `logging.getLogger(__name__)` con nivel tomado de `settings.log_level`, y un `INFO` de arranque con entorno y versión, **sin credenciales** (FR-010, D-005)
- [X] T3.2 [US1] Añadir el schema `SaludOut` en `app/main.py` según `data-model.md`: `model_config = ConfigDict(frozen=True)` (Principio IV), campos `status` y `db` como `Literal["ok","error"]`
- [X] T3.3 [US1] Implementar `GET /health` en `app/main.py` cumpliendo [contracts/health.md](./contracts/health.md): ejecutar `SELECT 1` asíncrono envuelto en `asyncio.timeout(3)` (FR-008, D-004); en éxito devolver `200` con `{"status":"ok","db":"ok"}`; al capturar excepción o vencer el plazo devolver `503` con `{"status":"error","db":"error"}` **usando `status_code` explícito y no `HTTPException`** —que serializaría a `{"detail":...}` y rompería la forma que exige FR-009. Registrar el éxito en `DEBUG` y el fallo en `WARNING` con el tipo de excepción, nunca la cadena de conexión (FR-007, FR-009, FR-010, D-005)
- [X] T3.4 [US1] Verificar a mano: `uv run uvicorn app.main:app --reload` levanta, `curl localhost:8000/health` devuelve `200` con la base de datos accesible, y `503` al invalidar `DATABASE_URL` en `.env` — sin que la respuesta filtre credenciales ni trazas (SC-002).
  **Verificado contra Supabase real**: DB sana → `200 {"status":"ok","db":"ok"}` en 0.44s (SC-002 exige <1s); DB inalcanzable → `503 {"status":"error","db":"error"}` en 0.03s. Cero fugas de credenciales en cuerpo y logs. Destapó dos defectos, corregidos: ver D-013 y D-014

**Punto de control**: US1 completa. El sistema arranca, responde y es monitoreable. **Es el MVP: se puede desplegar aquí.**

---

## Fase 4: Sistema visual (US2)

**Propósito**: tokens, recursos estáticos e iconos. Todo servido desde el propio sistema.

- [X] T4.1 [P] [US2] Crear `app/static/css/app.css` con las **siete secciones comentadas** que fija la instrucción de frontend (reset, variables, tipografía, layout, componentes, utilidades, responsive) y los tokens en `:root` con los valores sugeridos de esa instrucción: colores, escala `--space-1..12`, `--radius-sm/md/lg`, `--shadow-sm/md/lg` y tipografía. Las secciones 4–7 pueden quedar como encabezado vacío en esta tarea (FR-014, FR-015)
- [X] T4.2 [P] [US2] Descargar `htmx.min.js` y guardarlo en `app/static/vendor/htmx.min.js`. **Prohibido referenciar un CDN** (FR-016, Principio IV)
- [X] T4.3 [P] [US2] Descargar los **13 SVG oficiales de Lucide** sin alterar su geometría a `app/static/icons/`: `layout-dashboard`, `building-2`, `users`, `file-text`, `wallet`, `wrench`, `settings`, `menu`, `x`, `check-circle-2`, `alert-triangle`, `alert-circle`, `info`. **Está prohibido generar o aproximar el trazado a mano** (FR-017a, D-007). Si no hay acceso a red, detenerse y pedir que se depositen a mano — no inventarlos
- [X] T4.4 [P] [US2] Crear `app/static/icons/LICENSE` con el aviso de copyright ISC de Lucide (FR-017a)
- [X] T4.5 [US2] Crear `app/templates/macros/icons.html` con la macro `icon(nombre, size=20, class="")` que lee el SVG desde `app/static/icons/<nombre>.svg` y lo incrusta inline, preservando `currentColor` para que herede el color del contexto (FR-017, FR-018). Depende de T4.3
- [X] T4.6 [US2] Montar `StaticFiles` en `app/main.py` sobre `/static` apuntando a `app/static`, y configurar `Jinja2Templates` sobre `app/templates` (FR-016)

**Punto de control**: los recursos estáticos se sirven desde `/static` y la macro de iconos resuelve los 13 nombres.

---

## Fase 5: Layout y componentes (US2 — P2)

**Propósito**: el layout base y los ocho componentes que la spec 002 solo consumirá.

- [X] T5.1 [US2] Crear `app/templates/base.html` con el layout de la instrucción de frontend: sidebar lateral fija + área principal + `<div id="flash-zone">` para mensajes efímeros. Enlazar `app.css` y `htmx.min.js` desde `/static` e importar la macro de iconos (FR-019)
- [X] T5.2 [P] [US2] Crear `app/templates/components/_sidebar.html`: navegación principal con iconos, `aria-current` en la sección activa (FR-020, FR-022)
- [X] T5.3 [P] [US2] Crear `app/templates/components/_navbar.html`: barra superior con breadcrumbs y botón de menú con `aria-expanded` y `aria-label` (FR-020, FR-022)
- [X] T5.4 [P] [US2] Crear `app/templates/components/_tarjeta_metrica.html`: KPI con número grande, etiqueta, tendencia e icono (FR-020)
- [X] T5.5 [P] [US2] Crear `app/templates/components/_alerta.html`: banner descartable en 4 variantes (éxito, advertencia, error, info), preparado para `hx-swap-oob` (FR-020)
- [X] T5.6 [P] [US2] Crear `app/templates/components/_badge_estado.html`: píldora con color por estado, recibiendo el estado por contexto (FR-020)
- [X] T5.7 [P] [US2] Crear `app/templates/components/_form_field.html`: `<label for>` asociado + input + error inline + texto de ayuda (FR-020, FR-022)
- [X] T5.8 [P] [US2] Crear `app/templates/components/_accesos_rapidos.html`: grid de atajos a acciones frecuentes (FR-020)
- [X] T5.9 [P] [US2] Crear `app/templates/components/_card_propiedad.html` **como esqueleto**, no terminado: marcado mínimo más un comentario Jinja2 que documente el contrato de datos esperado (`propiedad.direccion`, `propiedad.estado`, `propiedad.renta_mensual`) según `data-model.md`. **Está prohibido inventar aquí la entidad Propiedad**: la define la spec 002 (FR-020a)
- [X] T5.10 [US2] Escribir los estilos de los ocho componentes en la sección 5 de `app/static/css/app.css`, consumiendo **solo** tokens de `:root` — ningún componente fija colores, espaciados ni radios por su cuenta (FR-014). Clases en kebab-case y modificadores con doble guión. Depende de T5.2–T5.9 y va sola: todas escriben en el mismo archivo

**Punto de control**: los 8 componentes existen; 7 terminados y `_card_propiedad` documentado como esqueleto.

---

## Fase 6: Tablero (US2 — P2)

**Objetivo**: la raíz del sistema muestra la identidad visual definitiva de Realtor.

**Prueba independiente**: abrir `/` en un navegador y estrechar la ventana. Ver [contracts/dashboard.md](./contracts/dashboard.md).

- [X] T6.1 [US2] Crear `app/templates/dashboard.html` extendiendo `base.html`, con sidebar, navbar y **exactamente tres** tarjetas de métrica con los valores fijos de D-006: «Propiedades activas / 12 / `building-2`», «Inquilinos / 28 / `users`», «Ingresos del mes / $24,500 / `wallet`» (FR-013)
- [X] T6.2 [US2] Implementar `GET /` en `app/main.py` renderizando `dashboard.html` con `Jinja2Templates`. **Sin consulta a base de datos**: la página debe renderizar aunque la base de datos esté caída (contracts/dashboard.md, regla 3). Registrar la entrada en `INFO` (D-005)
- [X] T6.3 [US2] Escribir el layout de sidebar + main en la sección 4 de `app/static/css/app.css`, desktop-first (FR-015)
- [X] T6.4 [US2] Escribir las media queries en la sección 7 de `app/static/css/app.css` con los **dos cortes** de FR-021: `max-width: 1024px` colapsa la sidebar a menú accionable; `max-width: 640px` apila las tarjetas en una columna y reduce el padding lateral. Sin desbordamiento horizontal en ningún ancho
- [X] T6.5 [US2] Verificar la accesibilidad mínima de FR-022 sobre `/`: foco visible en todo elemento accionable (nunca `outline: none` sin reemplazo), `aria-current` en la sección activa, `aria-expanded` en el botón de menú, `<button>`/`<a>` en vez de `<div onclick>`, contraste AA
- [X] T6.6 [US2] Verificar en navegador los cuatro tramos de SC-004 —360px, 640px, 1024px y 1920px— sin desbordamiento horizontal. En el panel de red confirmar además: **cero peticiones a dominios externos** (SC-005), que el tablero queda utilizable en **menos de 2 segundos** (SC-003), y que **el 100 % de los iconos** son SVG servidos por el propio sistema, sin webfonts, emojis ni imágenes externas (SC-007)

**Punto de control**: US2 completa. El sistema visual es demostrable y consensuable.

---

## Fase 7: Migraciones (US3 — P3)

**Objetivo**: una línea base de esquema versionada sobre la que la spec 002 encadene.

**Prueba independiente**: aplicar migraciones sobre una base de datos limpia y reaplicarlas.

- [X] T7.1 [US3] Inicializar Alembic en modo async: generar `alembic/` y `alembic.ini` en la raíz (FR-011)
- [X] T7.2 [US3] Configurar `alembic/env.py` en modo async para que lea **`DATABASE_URL_DIRECT`** (puerto 5432) desde `app.config.settings`, no `DATABASE_URL`. Importar `Base` de `app.database` como `target_metadata`. Usar el pooler para migrar cuelga o falla (FR-011, D-003)
- [X] T7.3 [US3] Crear la migración de línea base **vacía** en `alembic/versions/`: `upgrade()` y `downgrade()` con `pass`, sin tablas ni extensiones. **Nada de pgcrypto**: `gen_random_uuid()` está en el core desde PostgreSQL 13 (FR-012)
- [X] T7.4 [US3] Ejecutar `uv run alembic upgrade head` contra la base de datos y verificar que termina sin errores dejando `alembic_version` con la revisión baseline; reaplicarlo y confirmar **cero cambios** (SC-009).
  **Verificado contra Supabase real** vía session pooler (D-015): `upgrade head` aplicó `b616af20a429`, `alembic current` la reporta como head, reaplicar no hizo nada. Destapó dos hallazgos: la conexión directa es IPv6-only e inservible en IPv4 (D-015) y la instancia tiene 4 tablas ajenas preexistentes, riesgo para la 002 (D-016)

**Punto de control**: US3 completa. La spec 002 tiene revisión padre.

---

## Fase 8: Cierre de calidad (US4 — P3)

**Objetivo**: las cuatro puertas en verde, con pruebas que no dependen de red ni credenciales.

**Prueba independiente**: ejecutar las cuatro verificaciones sobre el repositorio.

- [X] T8.1 [US4] Crear `tests/__init__.py` y `tests/conftest.py` con la fixture de cliente `httpx.AsyncClient` sobre `ASGITransport` en memoria —sin levantar servidor ni abrir puerto— y una fixture que sustituya `get_session` vía `app.dependency_overrides`, con variantes de sesión sana y sesión que lanza excepción (D-010)
- [X] T8.2 [US4] Escribir en `tests/test_smoke.py` los dos casos de salud de [contracts/health.md](./contracts/health.md): con sesión sana, `200` y `{"status":"ok","db":"ok"}`; con sesión que falla, `503` y `{"status":"error","db":"error"}`. **La prueba no debe tocar una base de datos real** o deja de ser humo y falla sin red (FR-025, D-010)
- [X] T8.3 [US4] Añadir a `tests/test_smoke.py` los dos casos del tablero: `GET /` devuelve `200` con `Content-Type: text/html`, y el cuerpo contiene los marcadores de la sidebar y las tres tarjetas (FR-025). Depende de T8.2: mismo archivo
- [X] T8.4 [US4] Ejecutar `uv run ruff check .` y `uv run ruff format --check .` y dejarlos **limpios** (FR-023)
- [X] T8.5 [US4] Ejecutar `uv run mypy --strict app/modules/` y dejarlo limpio (FR-024). **Advertencia**: pasará en vacío, porque `app/modules/` está vacío por FR-001. No es evidencia de que el código de esta spec esté verificado por tipos (D-009)
- [X] T8.6 [US4] Ejecutar `uv run pytest` y confirmar que los cuatro casos de humo pasan, y que la suite completa corre **sin red ni credenciales** (FR-025, SC-006)
- [X] T8.7 [US4] Verificar FR-026 sobre el ámbito acotado —`.specify/specs/`, `.specify/memory/`, `.github/instructions/`, `.github/prompts/`, `README.md`, `CLAUDE.md`—: todo en español, encabezados incluidos. Los artefactos de Spec Kit quedan **excluidos** (FR-026, SC-008)
- [X] T8.8 [US4] Recorrer [quickstart.md](./quickstart.md) desde cero y confirmar SC-001: el sistema levanta y responde en menos de 10 minutos

**Punto de control**: US4 completa. Las cuatro puertas en verde y la spec 001 cerrada.

---

## Dependencias y Orden de Ejecución

### Dependencias entre fases

- **Fase 1 (Cimientos)**: sin dependencias. **Bloquea absolutamente todo** — sin `uv sync` en verde nada más se puede verificar (D-002)
- **Fase 2 (Configuración)**: depende de la Fase 1
- **Fase 3 (Salud)**: depende de la Fase 2 → **cierra US1, el MVP**
- **Fase 4 (Sistema visual)**: depende de la Fase 1. **No depende de las fases 2–3**: puede ir en paralelo con ellas
- **Fase 5 (Layout)**: depende de la Fase 4
- **Fase 6 (Tablero)**: depende de la Fase 5 → cierra US2
- **Fase 7 (Migraciones)**: depende de la Fase 2 (necesita `config.py` y `database.py`) → cierra US3
- **Fase 8 (Calidad)**: depende de todo lo que se quiera verificar → cierra US4

### Dependencias entre historias

- **US1 (P1)**: fases 2–3. Independiente. **Es el MVP.**
- **US2 (P2)**: fases 4–6. Independiente de US1: el tablero no consulta la base de datos (contracts/dashboard.md, regla 3). Puede desarrollarse en paralelo con US1 tras la Fase 1
- **US3 (P3)**: fase 7. Depende de la Fase 2, no de US1 completa
- **US4 (P3)**: fase 8. Verifica lo que exista; se cierra al final

### Oportunidades de paralelismo

- **Fase 1**: T1.1, T1.7 y T1.8 en paralelo. T1.2 → T1.3 → T1.4 → T1.5 van **en serie**: todas escriben en `pyproject.toml`
- **Fase 4**: T4.1, T4.2, T4.3 y T4.4 en paralelo — archivos distintos
- **Fase 5**: T5.2 a T5.9 en paralelo (ocho archivos distintos). T5.10 va sola al final: escribe en `app.css`
- **Entre historias**: tras la Fase 1, una persona puede tomar US1 (fases 2–3) y otra US2 (fases 4–6) sin pisarse

### Ejemplo de paralelismo: Fase 5

```bash
# Los ocho componentes son archivos independientes:
Tarea: "Crear app/templates/components/_sidebar.html"
Tarea: "Crear app/templates/components/_navbar.html"
Tarea: "Crear app/templates/components/_tarjeta_metrica.html"
Tarea: "Crear app/templates/components/_alerta.html"
Tarea: "Crear app/templates/components/_badge_estado.html"
Tarea: "Crear app/templates/components/_form_field.html"
Tarea: "Crear app/templates/components/_accesos_rapidos.html"
Tarea: "Crear app/templates/components/_card_propiedad.html"

# Y luego, en serie, sus estilos:
Tarea: "Escribir la sección 5 de app/static/css/app.css"
```

---

## Estrategia de Implementación

### MVP primero (solo US1)

1. Completar la Fase 1 — **crítica, bloquea todo**
2. Completar las fases 2–3
3. **PARAR Y VALIDAR**: `/health` responde `200` y `503` según corresponda
4. Desplegable: ya hay un servicio monitoreable

### Entrega incremental

1. Fase 1 → base instalable
2. Fases 2–3 → **US1: MVP desplegable**
3. Fases 4–6 → US2: identidad visual demostrable
4. Fase 7 → US3: migraciones listas para la spec 002
5. Fase 8 → US4: puertas en verde y spec cerrada

### Riesgos que pueden detener la ejecución

| Riesgo | Fase | Qué hacer |
|---|---|---|
| Sin acceso a red para los iconos oficiales | T4.3 | Depositarlos a mano. **Nunca generarlos** (FR-017a) |
| Sin credenciales de Supabase | T3.4, T7.4 | Las fases 1, 2, 4, 5, 6 y 8 no las necesitan: las pruebas sustituyen la sesión (D-010). T3.4 y T7.4 quedan bloqueadas |
| `uv sync` pide compilador de C++ | T1.6 | T1.1 o T1.2 quedaron mal: se resuelve contra 3.14 (D-002) |

---

## Cobertura

Los 30 requisitos funcionales (FR-001 a FR-028, más FR-017a y FR-020a) tienen al menos una tarea que los referencia. De los 10 criterios de éxito, 9 se verifican en alguna tarea.

**SC-010 no tiene tarea, y es correcto que no la tenga**: dice que «la spec 002 puede añadir su primer módulo sin modificar la estructura, el layout base ni los tokens». No es trabajo construible aquí — es un resultado que solo la spec 002 puede comprobar. Queda como criterio de aceptación diferido, no como tarea pendiente.

## Notas

- Tareas `[P]` = archivos distintos, sin dependencias pendientes
- La etiqueta `[Historia]` traza cada tarea a su historia de usuario
- Marcar cada tarea completada como `[X]`, según exige la constitución
- Numeración `T<fase>.<orden>` según lo pedido, en vez del `T001` secuencial de la plantilla: refleja los 8 bloques de `plan.md`
- Se puede parar en cualquier punto de control para validar la historia de forma independiente
- Commit por tarea o por grupo lógico
