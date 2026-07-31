---
description: "Lista de tareas para la implementación de 008-editar-propiedad"
---

# Tareas: Editar Propiedad

**Entrada**: Documentos de diseño en `.specify/specs/008-editar-propiedad/`

**Prerrequisitos**: [plan.md](./plan.md), [spec.md](./spec.md)

> **Fuentes/autoridad**: `spec.md` y `plan.md`. El prompt de tasks pide «404 para
> id inexistente» y «conflicto optimista»; ambos **contradicen la spec/plan
> clarificados** y se resuelven a su favor: **id inexistente → redirige a
> `/propiedades` con aviso** (no 404) y **last-write-wins** (sin bloqueo
> optimista; documentado en el plan §9). Contenido de contratos/validaciones vive
> en `plan.md` (no se generaron data-model/contracts/research/quickstart).

**Pruebas**: **SÍ se incluyen** — unitarias (validación/actualización),
integración HTTP (rutas) y render/UI (form, card, alerta).

**Organización**: por las **4 fases del plan**, con orden por dependencias.

## Formato: `[ID] [P?] [Historia] Descripción` + `→ Done:`

- **[P]**: paralelizable — archivo/caso distinto, sin dependencias pendientes.
- **[Historia]**: US1 (editar válido), US2 (guía ante inválidos), US3 (acceso desde la card).
- Cada tarea lleva ruta exacta y **criterio de done verificable** (`→ Done:`).

## Gobernanza (recordatorio)

Vertical slice (validación/actualización en el slice `propiedades`; rutas en
`main.py`), async, **commit explícito** en el servicio, **no persistencia en
inválidos**, imagen/`id` intactos, y **cero cambios de token** (CSS solo
maquetación con `var(--…)`, sin `:root`). `test_tokens_canonicos.py` en verde.

---

## Fase 1: Validación compartida y acceso a datos

**Objetivo**: reglas de dominio compartidas (crear+editar) y poder cargar/actualizar por id.

**Precondición**: dominio propiedades (004), crear (007) y listado (006) aplicados; rama 008.

- [X] T1.1 [US1] En `app/modules/propiedades/schemas.py`, extraer una **base de validación compartida** (textos obligatorios con `strip`+no vacío, `precio_mensual` Decimal>0, `area` int>0, `habitaciones` int **1..15**, `banos` int **1..10**); `PropiedadCrear` pasa a apoyarse en esa base; añadir `PropiedadEditar` = base + `estado` (Enum del catálogo) (FR-004, FR-007; impacto cruzado: crear 007)
  → **Done**: existe la base compartida; `PropiedadEditar` valida los 8 campos (incl. estado del catálogo); `habitaciones` 1..15 aplica a crear y editar; `mypy --strict` limpio.
- [X] T1.2 [US3] En `schemas.py` añadir `id: uuid.UUID` a `PropiedadCard` y en `service._a_card` poblarlo (necesario para el enlace «Editar») (FR-001)
  → **Done**: `PropiedadCard` expone `id`; el listado puede construir `/propiedades/{id}/editar`.
- [X] T1.3 [US1] En `app/modules/propiedades/repository.py`, añadir `obtener_por_id(sesion, id) -> Propiedad | None`; no tocar funciones previas (FR-002)
  → **Done**: la función existe, es `async`, devuelve la entidad o `None`.
- [X] T1.4 [US1] En `app/modules/propiedades/service.py`, añadir `validar_edicion(crudos) -> (PropiedadEditar | None, errores)` (reutiliza el mapeo de errores existente) y `actualizar_propiedad(sesion, id, datos) -> PropiedadOut | None` (carga por id; si no existe devuelve `None`; muta solo campos editables; **commit**/`rollback`; **no** cambia `id` ni `imagen`) (FR-005, FR-006, FR-008, FR-009)
  → **Done**: `actualizar_propiedad` persiste los cambios y devuelve el DTO; `None` si el id no existe; imagen/id intactos; commit explícito.
- [X] T1.5 [P] [US1] En `app/modules/propiedades/tests/test_propiedades.py`, unit de la validación compartida: válidos; rechaza faltantes/solo-espacios, `precio≤0`, `habitaciones` fuera de 1..15, `banos` fuera de 1..10, y `estado` fuera del catálogo (sin base) (SC-002)
  → **Done**: la prueba pasa sin base y cubre los casos por campo, incl. estado inválido.
- [X] T1.6 [P] [US1] En `test_propiedades.py`, integración (con base, se salta sin conexión) de `obtener_por_id` + `actualizar_propiedad`: actualiza esa fila, el conteo total no cambia, `id`/`imagen` intactos, y `None` para id inexistente (SC-001)
  → **Done**: la prueba pasa contra base real y se salta limpiamente sin ella.
- [X] T1.7 [P] Actualizar/añadir la prueba de **crear (007)** por el cambio de rango: un `habitaciones` 16..20 pasa a ser inválido; verificar que la suite de crear sigue verde (impacto cruzado)
  → **Done**: la prueba de crear refleja 1..15 y toda su suite pasa.

**Punto de control de fase**: validación compartida y actualización por id funcionando; crear 007 en verde; puertas limpias.

---

## Fase 2: Rutas + formulario de edición

**Objetivo**: `GET/POST /propiedades/{id}/editar` con precarga, validación visible y PRG con flags.

**Precondición**: Fase 1 completa.

- [X] T2.1 [US1] Añadir `GET /propiedades/{id}/editar` en `app/main.py`: carga por id; si existe renderiza `editar_propiedad.html` **precargado** (con `seccion_activa="propiedades"`); si no existe responde `303` a `/propiedades?no_encontrada=1` (FR-002, FR-010)
  → **Done**: GET con id válido responde `200` con el form precargado; con id inexistente `303` a `/propiedades?no_encontrada=1`.
- [X] T2.2 [US1] Crear `app/templates/editar_propiedad.html`: extiende `base.html`, `h1` «Editar propiedad», `POST` a `/propiedades/{id}/editar`; campos de texto con `_form_field.html` (título, dirección, ciudad, precio, habitaciones, baños, área) precargados; `estado` como `<select>` con las opciones del catálogo y el actual **seleccionado**; errores inline y valores conservados (FR-002, FR-003, FR-006)
  → **Done**: la plantilla precarga los valores y marca el estado actual en el dropdown; sin lógica de negocio en el template.
- [X] T2.3 [US1] Añadir `POST /propiedades/{id}/editar` en `app/main.py`: lee el formulario (tolerante a body vacío), valida con `validar_edicion`; en **éxito** llama a `actualizar_propiedad` y responde `303` a `/propiedades?actualizada=1`; en **inválido/body vacío** re-renderiza `400` **HTML** con errores por campo (sin JSON 422, sin persistir); si el id no existe responde `303` a `/propiedades?no_encontrada=1` (FR-005, FR-006, FR-007)
  → **Done**: éxito ⇒ `303 ?actualizada=1`; inválido ⇒ `400` HTML con errores sin alta; id inexistente ⇒ `303 ?no_encontrada=1`.
- [X] T2.4 [P] [US1] En `tests/test_smoke.py`, render de `GET` precarga: responde `200` y el `<select>` de estado tiene el valor actual `selected` (SC-003)
  → **Done**: la prueba pasa y afirma precarga + estado seleccionado.
- [X] T2.5 [P] [US1] En `tests/test_smoke.py`, `GET` con id inexistente ⇒ `303` a `/propiedades?no_encontrada=1` (FR-010)
  → **Done**: la prueba pasa y afirma el redirect con el flag.
- [X] T2.6 [P] [US1] En `tests/test_smoke.py`, `POST` válido (servicio mockeado, sin base) ⇒ `303` a `/propiedades?actualizada=1` (SC-001)
  → **Done**: la prueba pasa y afirma el redirect con el flag.
- [X] T2.7 [P] [US2] En `tests/test_smoke.py`, `POST` inválido y `POST` body vacío ⇒ `400` HTML con errores inline, sin persistir y sin JSON `detail` (SC-002, FR-006)
  → **Done**: la prueba pasa; afirma `400`, HTML, sin JSON, y que no se invoca la actualización.

**Punto de control de fase**: la edición precarga, guarda con éxito (PRG con flag) y guía ante inválidos sin persistir.

---

## Fase 3: Botón «Editar» en la card + confirmación en el listado

**Objetivo**: acceso desde cada card y alerta de confirmación/aviso en el listado.

**Precondición**: Fase 2 completa (la ruta existe).

- [X] T3.1 [US3] En `app/templates/components/_card_propiedad.html`, añadir un botón/enlace «Editar» que apunta a `/propiedades/{{ propiedad.id }}/editar` (FR-001)
  → **Done**: cada card enlaza a la edición de esa propiedad por su id.
- [X] T3.2 [US1] En `app/main.py` (`pagina_propiedades`) leer `?actualizada=1` / `?no_encontrada=1` y pasar un aviso al contexto; en `app/templates/propiedades.html` renderizar la alerta con `_alerta.html` cuando corresponda (FR-005, FR-010)
  → **Done**: `/propiedades?actualizada=1` muestra alerta de éxito; `?no_encontrada=1` muestra el aviso; sin flag, sin alerta.
- [X] T3.3 [US1] En `app/static/css/app.css`, añadir **solo maquetación** para el botón «Editar» de la card y el `<select>` de estado; usar `var(--…)` y **no** tocar `:root` (FR-UI-001, FR-UI-002)
  → **Done**: estilo coherente con la app; `test_tokens_canonicos.py` en verde; sin cambios en `:root`.
- [X] T3.4 [P] [US3] En `tests/test_smoke.py`, prueba de que la card del listado contiene el enlace «Editar» con `href="/propiedades/<id>/editar"` (SC-004)
  → **Done**: la prueba pasa y afirma el `href` por id.
- [X] T3.5 [P] [US1] En `tests/test_smoke.py`, prueba de que `/propiedades?actualizada=1` muestra la alerta de confirmación (SC-005)
  → **Done**: la prueba pasa y afirma la alerta en el listado.

**Punto de control de fase**: desde la card se llega a la edición; el listado confirma tras guardar.

---

## Fase 4: Validación (checklist final)

**Objetivo**: puertas en verde y verificación en vivo.

**Precondición**: fases 1–3 completas.

- [X] T4.1 Ejecutar `uv run ruff check .` y `uv run ruff format --check .`
  → **Done**: limpio.
- [X] T4.2 Ejecutar `uv run mypy --strict app/modules`
  → **Done**: «Success: no issues found».
- [X] T4.3 Ejecutar `uv run pytest` (validación compartida, actualización, rutas de edición, card, alerta, **y crear 007**)
  → **Done**: suite en verde; integración corre con base o se salta sin ella.
- [X] T4.4 Ejecutar `uv run pytest tests/test_tokens_canonicos.py` (VTG)
  → **Done**: en verde; cero cambios de token (SC-UI-001).
- [X] T4.5 Verificación en vivo: `uv run uvicorn app.main:app`
  → **Done**: «Editar» abre el form precargado (estado seleccionado); guardar válido actualiza y vuelve al listado con confirmación; inválido/body vacío muestra errores sin persistir; id inexistente redirige con aviso.

**Punto de control de fase**: spec 008 cerrada; todas las validaciones finales en verde.

---

## Cobertura (trazabilidad)

**Requisitos funcionales**: FR-001 (T1.2/T3.1/T3.4), FR-002 (T1.3/T2.1/T2.2), FR-003 (T2.2), FR-004 (T1.1/T1.5), FR-005 (T1.4/T2.3/T3.2), FR-006 (T1.4/T2.3/T2.7), FR-007 (T1.1/T1.5/T2.3), FR-008 (T1.4/T1.6), FR-009 (T1.4), FR-010 (T2.1/T2.3/T2.5/T3.2), FR-UI-001/002 (T3.3/T4.4).

**Criterios de aceptación / éxito**: SC-001 (T1.6/T2.6/T4.5), SC-002 (T1.5/T2.7), SC-003 (T2.4/T4.5), SC-004 (T3.4/T4.5), SC-005 (T3.5/T4.5), SC-UI-001 (T3.3/T4.4). AC de precarga/validación/actualización/navegación ⇒ T2.4/T2.7/T1.6/T3.4.

## Dependencias y Orden de Ejecución

- **Fase 1** bloquea 2 y 3 (dominio + acceso a datos + `id` en card).
- **Fase 2** depende de 1 (usa `validar_edicion`/`actualizar_propiedad`).
- **Fase 3** depende de 1 (id en card) y 2 (la ruta debe existir).
- **Fase 4** depende de todo.

**Historias**: US1 = T1.1/T1.3/T1.4/T1.6/T2.1–T2.3/T2.6/T3.2/T3.3 · US2 = T1.5/T2.7 · US3 = T1.2/T3.1/T3.4.

**Paralelismo**: T1.5/T1.6/T1.7; T2.4–T2.7; T3.4/T3.5.

---

## Notas

- Cada tarea lleva su **`→ Done:`** verificable: listo para `speckit.implement`.
- Marcar cada tarea completada como `[X]`.
- **Impacto cruzado obligatorio**: T1.1 cambia la validación de crear (007) a
  1..15 y T1.7 lo verifica; T1.2 añade `id` a `PropiedadCard` (006); T3.2 hace que
  el listado (006) lea los flags de query.
- **Anti scope creep**: sin crear/eliminar, sin filtros, sin migración (banos
  entero), sin bloqueo optimista (last-write-wins), sin cambios de token.

## Evidencia de implementación (2026-07-23)

- `ruff check .` + `ruff format --check .`: limpio.
- `mypy --strict app/modules`: Success (13 files).
- `pytest`: **57 passed** (incluye validación compartida, `actualizar_propiedad`, rutas de edición, card, alerta y **regresión de crear 007** con 16 inválido).
- `pytest tests/test_tokens_canonicos.py`: **6 passed** (VTG, cero cambios de token; `:root` intacto).
- En vivo (con limpieza): GET precarga 200 (estado seleccionado); GET id inexistente → 303 `?no_encontrada=1`; POST inválido → 400 HTML sin JSON; POST válido → 303 `?actualizada=1` y BD refleja título/estado editados con imagen intacta; listado muestra la alerta.
