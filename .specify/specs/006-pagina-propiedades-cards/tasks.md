---
description: "Lista de tareas para la implementación de 006-pagina-propiedades-cards"
---

# Tareas: Página de Propiedades en Cards

**Entrada**: Documentos de diseño en `.specify/specs/006-pagina-propiedades-cards/`

**Prerrequisitos**: [plan.md](./plan.md), [spec.md](./spec.md), [research.md](./research.md), [data-model.md](./data-model.md), [contracts/](./contracts/)

**Pruebas**: **SÍ se incluyen** — unitarias (presenter), integración (listado) y render (página, estado vacío, imagen, navegación).

**Organización**: por las **4 fases del Orden de Implementación** de `plan.md`, respetando el orden obligatorio **endpoint → página/cards → navegación sidebar**: Endpoint de lectura (presenter + DTO) → Ruta + página + cards responsive → Navegación del sidebar → Validación.

## Formato: `[ID] [P?] [Historia] Descripción` + `→ Done:`

- **[P]**: puede ejecutarse en paralelo — archivo distinto, sin dependencias pendientes
- **[Historia]**: US1 (ver listado real), US2 (navegación sidebar), US3 (responsive/estado vacío/imagen)
- Cada tarea incluye la ruta exacta del archivo y un **criterio de done verificable** (`→ Done:`)

## Gobernanza (recordatorio)

Aplica la **gobernanza vigente** (constitución + instrucciones). Puntos que muerden aquí: vertical slice (presenter y DTO en el slice `propiedades`; la ruta de página se cablea en `main.py`), async, presentación en Python (no en la plantilla), y **cero cambios de token**: el CSS nuevo es solo **maquetación** (grid/card) con `var(--…)`, sin tocar `:root`. `test_tokens_canonicos.py` debe seguir en verde.

---

## Fase 1: Endpoint de lectura — presenter y DTO de vista

**Objetivo**: obtener propiedades reales y proyectarlas a un contrato de card listo para pintar.

**Precondición**: dominio propiedades (spec 004) aplicado; base con propiedades; preflight verde.

- [X] T1.1 [US1] Añadir el DTO `PropiedadCard` (Pydantic `frozen`) a `app/modules/propiedades/schemas.py`: campos `titulo`, `direccion`, `habitaciones`, `banos`, `area: str`, `precio: str`, `estado_etiqueta: str`, `estado_variante: str`, `imagen: str`, `tiene_imagen: bool` (FR-004, FR-011, D-003)
  → **Done**: el DTO existe, es `frozen`, con exactamente esos campos; `mypy --strict app/modules` limpio.
- [X] T1.2 [US1] Añadir a `app/modules/propiedades/service.py` la función pura `_a_card(propiedad: PropiedadOut) -> PropiedadCard` (formatea precio `"$1,200/mes"` y área `"120 m²"`, mapea estado→variante/etiqueta según D-005, calcula `tiene_imagen`) y `listar_para_cards(sesion) -> Sequence[PropiedadCard]` que reutiliza `listar_propiedades` (FR-002, FR-004, FR-005, FR-009, D-002, D-004, D-005, D-007)
  → **Done**: ambas funciones existen; `listar_para_cards` es `async` y reutiliza `listar_propiedades`/`listar` sin nuevas consultas; `ruff` y `mypy --strict` limpios.
- [X] T1.3 [P] [US1] En `app/modules/propiedades/tests/test_propiedades.py`, prueba **pura** (sin base) de `_a_card`: precio y área formateados, mapeo de los cuatro estados a su variante/etiqueta, y `tiene_imagen=False` con `imagen=""` (SC-002)
  → **Done**: la prueba pasa sin base y afirma formato, mapeo de estado y `tiene_imagen`.
- [X] T1.4 [P] [US1] En `app/modules/propiedades/tests/test_propiedades.py`, prueba de **integración** (con base, se salta sin conexión) de `listar_para_cards`: devuelve una `PropiedadCard` por propiedad y el conteo coincide con el de la base (SC-001)
  → **Done**: la prueba pasa contra la base real y se salta limpiamente sin ella.

**Punto de control de fase**: `listar_para_cards` devuelve cards reales; puertas limpias sobre el módulo.

---

## Fase 2: Ruta server-rendered + página + cards responsive

**Objetivo**: `GET /propiedades` pinta una card por propiedad, responsive, con estado vacío e imagen faltante resueltos.

**Precondición**: Fase 1 completa.

- [X] T2.1 [US1] Añadir la ruta `GET /propiedades` en `app/main.py` (server-rendered): inyecta `SesionDep`, llama a `propiedades.service.listar_para_cards(session)`, renderiza `propiedades.html` con contexto `{"propiedades": [...], "seccion_activa": "propiedades"}` (FR-001, FR-002, FR-010, D-001)
  → **Done**: `GET /propiedades` responde `200`; no se añadió endpoint JSON ni `routes.py`; `home` no se altera.
- [X] T2.2 [US1] Crear `app/templates/propiedades.html`: extiende `base.html`, único `h1` «Propiedades», y renderiza la grid `.propiedades__grid` con una inclusión de `_card_propiedad.html` por propiedad, **o** un bloque de estado vacío cuando la colección esté vacía (FR-003, FR-008, FR-010)
  → **Done**: con propiedades muestra el grid; sin propiedades muestra el estado vacío; un solo `h1`.
- [X] T2.3 [US1] Reelaborar `app/templates/components/_card_propiedad.html` para consumir `PropiedadCard`: imagen dominante arriba (con `onerror` que sustituye por el marcador; marcador server-side cuando `tiene_imagen` es falso), y debajo título, dirección, habitaciones, baños, área, precio y la píldora de estado vía `_badge_estado.html` con `variante=estado_variante` (FR-004, FR-005, FR-009, FR-012, D-007)
  → **Done**: la card muestra los ocho datos; con `tiene_imagen=False` aparece el marcador; sin lógica de negocio en la plantilla.
- [X] T2.4 [US1] En `app/static/css/app.css`, añadir **solo maquetación**: `.propiedades`, `.propiedades__grid` (`repeat(3,1fr)`; 2 columnas en `@media (max-width:1023.98px)`; 1 en `@media (max-width:639.98px)`), rework de `.card-propiedad` (imagen arriba) y estilos del marcador de imagen; usar exclusivamente `var(--…)` y **no** tocar el bloque `:root` (FR-006, FR-UI-001, FR-UI-002, D-006)
  → **Done**: la grid es 3/2/1 con los cortes existentes; `test_tokens_canonicos.py` sigue en verde; sin altas/cambios en `:root`.
- [X] T2.5 [P] [US1] En `tests/conftest.py`, añadir fixture que inyecte `PropiedadCard` conocidas en `/propiedades` sin base (override del presenter `listar_para_cards` o de la sesión), incluyendo variantes con/sin imagen
  → **Done**: el fixture permite renderizar `/propiedades` con datos controlados y sin conexión.
- [X] T2.6 [P] [US1] En `tests/test_smoke.py`, prueba de render de `/propiedades` con N cards conocidas: hay N cards, cada una con los ocho datos visibles (imagen o marcador, título, dirección, habitaciones, baños, área, precio, estado) y el contrato de contexto se respeta (SC-001, SC-002)
  → **Done**: la prueba pasa sin base y afirma N cards y los datos visibles.
- [X] T2.7 [P] [US3] En `tests/test_smoke.py`, prueba de render de `/propiedades` **sin propiedades**: responde `200` y muestra el bloque de estado vacío, sin grid ni error (SC-005, FR-008)
  → **Done**: la prueba pasa y afirma `200` + marcador de estado vacío.
- [X] T2.8 [P] [US3] En `tests/test_smoke.py`, prueba de render con una card `tiene_imagen=False`: el área de imagen muestra el marcador de reemplazo y el resto de datos se renderiza con normalidad (SC-002, FR-009)
  → **Done**: la prueba pasa y afirma la presencia del marcador de imagen.

**Punto de control de fase**: `GET /propiedades` muestra el grid responsive con datos reales; estado vacío e imagen faltante cubiertos.

---

## Fase 3: Navegación del sidebar

**Objetivo**: el enlace «Propiedades» del menú lateral lleva a la ruta real y queda activo en la página.

**Precondición**: Fase 2 completa (la ruta existe).

- [X] T3.1 [US2] En `app/templates/components/_sidebar.html`, cambiar el destino de la entrada «propiedades» de `"#"` a `"/propiedades"` (sin otros cambios de layout ni de otras entradas) (FR-007, D-008)
  → **Done**: `git diff` de `_sidebar.html` solo cambia ese destino; el resto de entradas siguen igual.
- [X] T3.2 [P] [US2] En `tests/test_smoke.py`, prueba de navegación: el HTML del sidebar contiene `href="/propiedades"`, y al abrir `/propiedades` esa entrada aparece activa (`sidebar__enlace--activo` y `aria-current="page"`) (SC-004)
  → **Done**: la prueba pasa y afirma el `href` correcto y el estado activo en la página.

**Punto de control de fase**: desde el sidebar se navega a `/propiedades`; la entrada queda marcada como activa.

---

## Fase 4: Validación (checklist final de calidad)

**Objetivo**: puertas en verde y verificación en vivo.

**Precondición**: fases 1–3 completas.

- [X] T4.1 Ejecutar `uv run ruff check .` y `uv run ruff format --check .`
  → **Done**: ambos reportan limpio (cero hallazgos).
- [X] T4.2 Ejecutar `uv run mypy --strict app/modules`
  → **Done**: «Success: no issues found».
- [X] T4.3 Ejecutar `uv run pytest` (presenter, listado, render de la página, estado vacío, imagen, navegación)
  → **Done**: toda la suite en verde; las pruebas de integración corren con base o se saltan sin ella.
- [X] T4.4 Ejecutar `uv run pytest tests/test_tokens_canonicos.py` (VTG)
  → **Done**: en verde; cero cambios de token (SC-UI-001, SC-UI-002).
- [X] T4.5 Verificación en vivo: `uv run uvicorn app.main:app` y `GET /propiedades` (SC-001, SC-002, SC-003, SC-004, SC-005)
  → **Done**: una card por propiedad con los ocho datos; grilla 3/2/1 en los tres breakpoints; enlace del sidebar conectado y activo; base vacía → estado vacío.

**Punto de control de fase**: spec 006 cerrada; todas las validaciones finales del plan en verde.

---

## Cobertura (trazabilidad)

**Requisitos funcionales**: FR-001 (T2.1), FR-002 (T1.2/T2.1), FR-003 (T2.2), FR-004 (T1.1/T1.2/T2.3), FR-005 (T1.2/T2.3), FR-006 (T2.4/T4.5), FR-007 (T3.1/T3.2), FR-008 (T2.2/T2.7), FR-009 (T1.2/T2.3/T2.8), FR-010 (T2.1/T2.2), FR-011 (T1.1/T2.3), FR-012 (T2.3), FR-UI-001/002 (T2.4/T4.4).

**Criterios de éxito**: SC-001 (T1.4/T2.6/T4.5), SC-002 (T1.3/T2.6/T2.8/T4.5), SC-003 (T2.4/T4.5), SC-004 (T3.2/T4.5), SC-005 (T2.7/T4.5), SC-006 (T1.3/T1.4/T2.6/T2.7/T2.8/T3.2), SC-UI-001 (T2.4/T4.4), SC-UI-002 (T4.4).

## Dependencias y Orden de Ejecución

### Entre fases

- **Fase 1 (Endpoint/datos)**: sin dependencias (aditivo sobre propiedades). Bloquea la 2
- **Fase 2 (Ruta/página/cards)**: depende de la Fase 1 (usa `listar_para_cards` y `PropiedadCard`)
- **Fase 3 (Sidebar)**: depende de la Fase 2 (la ruta `/propiedades` debe existir)
- **Fase 4 (Validación)**: depende de todo lo anterior

### Entre historias

- **US1** (ver listado real): T1.1, T1.2, T1.3, T1.4, T2.1, T2.2, T2.3, T2.4, T2.5, T2.6 — el MVP
- **US2** (navegación sidebar): T3.1, T3.2
- **US3** (responsive/estado vacío/imagen): T2.4, T2.7, T2.8

### Paralelismo

- Pruebas independientes: T1.3/T1.4 (mismo archivo, coordinar orden), T2.6/T2.7/T2.8 (mismo archivo), T3.2
- Dentro de la Fase 2, T2.5 (fixture) desbloquea T2.6–T2.8

---

## Estrategia de Implementación

### MVP primero (US1)

1. Fase 1 — presenter + DTO con datos reales.
2. Fase 2 — ruta, página y cards responsive.
3. **PARAR Y VALIDAR**: `GET /propiedades` muestra las cards reales.
4. Fase 3 — conectar el sidebar.

### Anti scope creep (No Alcance, del plan)

- **Sin endpoint JSON/API** (D-001): la página resuelve en su render.
- **Sin filtros/búsqueda/paginación/ordenamiento**: orden del repositorio (por título).
- **Sin dominio de rentas/pagos**; **sin dependencias nuevas**.
- **Sin rediseño global**: solo el enlace del sidebar y CSS de maquetación.
- **Sin tocar tokens/paleta** (VTG): `test_tokens_canonicos.py` en verde.

### Riesgos que pueden detener la ejecución

| Riesgo | Fase | Qué hacer |
|---|---|---|
| El esqueleto viejo asume `renta_mensual` | T2.3 | Reelaborar contra `PropiedadCard` (D-003) |
| Se toca un token al añadir CSS | T2.4 | Solo maquetación con `var(--…)`; no tocar `:root`; T4.4 lo atrapa |
| Formateo/estado en la plantilla | T2.3 | Resolver en `_a_card` (Python), no en Jinja |
| Página rompe sin propiedades | T2.2/T2.7 | Estado vacío explícito (FR-008) |

---

## Notas

- Cada tarea lleva su **`→ Done:`** verificable: listo para `speckit.implement` sin ambigüedad.
- Tareas `[P]` = archivos o casos independientes.
- Marcar cada tarea completada como `[X]`, según exige la constitución.
- **Cero UI/tokens fuera de maquetación**: la plantilla nueva y el CSS solo consumen tokens existentes (VTG).
