---
description: "Lista de tareas para la implementación de 007-crear-propiedad"
---

# Tareas: Alta de Propiedad

**Entrada**: Documentos de diseño en `.specify/specs/007-crear-propiedad/`

**Prerrequisitos**: [plan.md](./plan.md), [spec.md](./spec.md)

> **Fuentes**: en esta feature, por indicación del paso de plan, **no** se
> generaron `data-model.md`, `contracts/`, `research.md` ni `quickstart.md`; su
> contenido equivalente (contratos, validaciones, diseño de imagen) vive dentro
> de [plan.md](./plan.md). Se verificó que `spec.md` y `plan.md` **no se
> contradicen** antes de generar estas tareas.

**Pruebas**: **SÍ se incluyen** — unitarias (validación, fallback de imagen),
integración (creación) y render/UI (formulario, errores, éxito, navbar).

**Organización**: por las **5 fases del Orden de Implementación** de `plan.md`,
respetando el orden **datos/validación → imagen → rutas/formulario → navbar →
validación**.

## Formato: `[ID] [P?] [Historia] Descripción` + `→ Done:`

- **[P]**: puede ejecutarse en paralelo — archivo distinto, sin dependencias pendientes
- **[Historia]**: US1 (crear con datos válidos), US2 (guía ante datos inválidos), US3 (navegación desde navbar)
- Cada tarea incluye la ruta exacta del archivo y un **criterio de done verificable** (`→ Done:`)

## Gobernanza (recordatorio)

Aplica la **gobernanza vigente**. Puntos que muerden aquí: vertical slice
(validación/persistencia/imagen en el slice `propiedades`; rutas en `main.py`),
async, **commit explícito** en el servicio (`get_session` no commitea), imagen
siempre **local** (invariante spec 004, SC-006), y **cero cambios de token**: el
CSS nuevo es sólo maquetación con `var(--…)`, sin tocar `:root`.
`test_tokens_canonicos.py` debe seguir en verde.

---

## Fase 1: Validación y persistencia

**Objetivo**: validar la entrada y poder persistir una propiedad nueva (sin imagen todavía).

**Precondición**: dominio propiedades (spec 004) aplicado; base con propiedades; rama 007.

- [X] T1.1 [US1] Añadir el schema `PropiedadCrear` (Pydantic v2) a `app/modules/propiedades/schemas.py`: `titulo`/`direccion`/`ciudad` (str, `strip_whitespace`, `min_length=1`), `precio_mensual` (`Decimal`, `gt=0`), `habitaciones` (`int`, 1–20), `banos` (`int`, 1–10), `area` (`int`, `gt=0`) (FR-003, FR-005, FR-006)
  → **Done**: el schema valida los siete campos con esas reglas; `mypy --strict app/modules` limpio.
- [X] T1.2 [US1] Añadir `crear(sesion, propiedad) -> Propiedad` a `app/modules/propiedades/repository.py` (`add` + `flush` + `refresh`); no modificar funciones previas (FR-002, FR-009)
  → **Done**: la función existe, es `async`, inserta la entidad; funciones previas del repositorio intactas.
- [X] T1.3 [US1] Añadir `crear_propiedad(sesion, datos: PropiedadCrear) -> PropiedadOut` a `app/modules/propiedades/service.py`: construye `Propiedad` con `id` UUID y `estado=disponible`, persiste vía `repository.crear`, hace **commit** (y `rollback` ante error), devuelve `PropiedadOut`. La imagen se integra en Fase 2 (FR-002, FR-004, FR-009, FR-012)
  → **Done**: `crear_propiedad` persiste una fila con estado `disponible` e id autogenerado y devuelve el DTO; commit explícito.
- [X] T1.4 [P] [US1] En `app/modules/propiedades/tests/test_propiedades.py`, prueba **pura** (sin base) de `PropiedadCrear`: acepta datos válidos; rechaza faltantes, solo-espacios, no numéricos, `precio_mensual ≤ 0`, y `habitaciones`/`banos`/`area` fuera de rango (SC-003)
  → **Done**: la prueba pasa sin base y cubre válidos e inválidos por campo.
- [X] T1.5 [P] [US1] En `app/modules/propiedades/tests/test_propiedades.py`, prueba de **integración** (con base, se salta sin conexión) de `crear_propiedad`: el `count` aumenta en 1 y la fila tiene id UUID y `estado=disponible` (SC-001)
  → **Done**: la prueba pasa contra la base real y se salta limpiamente sin ella.

**Punto de control de fase**: se crea y persiste una propiedad válida; puertas limpias sobre el módulo.

---

## Fase 2: Generación de imagen

**Objetivo**: generar la imagen desde picsum y guardarla local, con fallback seguro; integrarla al alta.

**Precondición**: Fase 1 completa.

- [X] T2.1 [US1] Crear `app/modules/propiedades/imagenes.py` con `generar_imagen(id) -> str`: petición **async** (`httpx.AsyncClient`) a `picsum.photos` con **timeout**, guarda los bytes en `app/static/img/propiedades/<id>.jpg` y devuelve la ruta local `/static/img/propiedades/<id>.jpg`; ante fallo (timeout/red/HTTP≠200/escritura) registra `logger.warning` y devuelve la ruta del placeholder local, sin propagar excepción (FR-007, FR-008)
  → **Done**: `generar_imagen` devuelve **siempre** una ruta local; ante fallo devuelve el placeholder sin lanzar.
- [X] T2.2 [US1] Añadir el asset `app/static/img/placeholder-propiedad.svg`, crear la carpeta `app/static/img/propiedades/` con `.gitkeep`, y actualizar `.gitignore` para ignorar los archivos generados en esa carpeta (conservando `.gitkeep`) (FR-007, FR-008)
  → **Done**: existe el placeholder y la carpeta; `git status` no muestra imágenes generadas como cambios (salvo `.gitkeep`).
- [X] T2.3 [US1] Declarar `httpx` explícitamente en `pyproject.toml` (ya resuelto vía `fastapi[standard]`; no se descarga paquete nuevo)
  → **Done**: `httpx` aparece en `dependencies`; `uv run python -c "import httpx"` funciona.
- [X] T2.4 [US1] Integrar `generar_imagen` en `service.crear_propiedad`: la propiedad persiste con la **ruta local** de imagen devuelta (FR-007, SC-002, SC-006)
  → **Done**: la propiedad creada guarda una ruta local de imagen; nunca una URL `http`.
- [X] T2.5 [P] [US1] En `app/modules/propiedades/tests/test_propiedades.py`, prueba **unitaria** de `generar_imagen` con `httpx` simulado: si falla/timeout ⇒ ruta del placeholder (sin excepción); si responde 200 ⇒ ruta local `/static/img/propiedades/...`. Sin red (SC-002, SC-006)
  → **Done**: la prueba pasa sin red y afirma ambos caminos; ninguna ruta empieza por `http`.

**Punto de control de fase**: el alta genera imagen local o placeholder; el invariante de imágenes se mantiene.

---

## Fase 3: Rutas + formulario + manejo de errores

**Objetivo**: `GET/POST /propiedades/nueva` con formulario, validación visible y PRG en éxito.

**Precondición**: Fases 1–2 completas.

- [X] T3.1 [US1] Añadir `GET /propiedades/nueva` en `app/main.py`: renderiza `propiedad_nueva.html` con el formulario vacío y `seccion_activa="propiedades"` (FR-001)
  → **Done**: `GET /propiedades/nueva` responde `200` con el formulario.
- [X] T3.2 [US1] Crear `app/templates/propiedad_nueva.html`: extiende `base.html`, `h1` «Nueva propiedad», formulario `POST` a `/propiedades/nueva` que usa `_form_field.html` por cada campo (título, dirección, ciudad, precio, habitaciones, baños, área), con soporte de `error` y `valor` (FR-001, FR-010)
  → **Done**: la plantilla renderiza los siete campos y un botón de envío; sin lógica de negocio en el template.
- [X] T3.3 [US1] Añadir `POST /propiedades/nueva` en `app/main.py`: parsea el formulario, valida con `PropiedadCrear`; en **éxito** llama a `crear_propiedad` y responde **`303`** a `/propiedades` (PRG); en **error** re-renderiza el formulario con los mensajes por campo y los valores introducidos, **sin persistir** (FR-009, FR-010)
  → **Done**: éxito ⇒ `303` a `/propiedades`; error ⇒ re-render con errores y sin alta.
- [X] T3.4 [P] [US1] En `tests/test_smoke.py`, prueba de render del formulario: `GET /propiedades/nueva` responde `200` y contiene los campos del formulario (SC-005)
  → **Done**: la prueba pasa y afirma `200` + presencia de los campos.
- [X] T3.5 [P] [US2] En `tests/test_smoke.py`, prueba de `POST` **inválido**: con un campo faltante/solo-espacios o numérico inválido, responde re-render con al menos un error por campo, **no** crea nada, y conserva los valores (SC-003)
  → **Done**: la prueba pasa; afirma error visible, sin creación y valores conservados.
- [X] T3.6 [P] [US1] En `tests/test_smoke.py`, prueba de `POST` **válido**: con `crear_propiedad`/imagen simulados (sin red ni base), responde **`303`** con `Location: /propiedades` (SC-001)
  → **Done**: la prueba pasa y afirma `303` a `/propiedades`.

**Punto de control de fase**: el formulario crea con datos válidos (PRG) y guía con datos inválidos.

---

## Fase 4: Navbar y navegación

**Objetivo**: acceso evidente al alta desde el navbar.

**Precondición**: Fase 3 completa (la ruta existe).

- [X] T4.1 [US3] En `app/templates/components/_navbar.html`, añadir en `navbar__acciones` un botón/enlace «Nueva propiedad» que apunta a `/propiedades/nueva` (FR-011)
  → **Done**: el navbar contiene el enlace a `/propiedades/nueva`.
- [X] T4.2 [US1] En `app/static/css/app.css`, añadir **solo maquetación** para el botón «Nueva propiedad» y el formulario de alta; usar exclusivamente `var(--…)` y **no** tocar `:root` (FR-UI-001, FR-UI-002)
  → **Done**: el botón/formulario tienen estilo coherente; `test_tokens_canonicos.py` sigue en verde; sin cambios en `:root`.
- [X] T4.3 [P] [US3] En `tests/test_smoke.py`, prueba de navegación: el HTML del navbar contiene el enlace `href="/propiedades/nueva"` con el texto «Nueva propiedad» (SC-004)
  → **Done**: la prueba pasa y afirma el `href` y el texto.

**Punto de control de fase**: desde el navbar se llega al formulario de alta.

---

## Fase 5: Validación (checklist final de calidad)

**Objetivo**: puertas en verde y verificación en vivo.

**Precondición**: fases 1–4 completas.

- [X] T5.1 Ejecutar `uv run ruff check .` y `uv run ruff format --check .`
  → **Done**: ambos reportan limpio.
- [X] T5.2 Ejecutar `uv run mypy --strict app/modules`
  → **Done**: «Success: no issues found».
- [X] T5.3 Ejecutar `uv run pytest` (validación, fallback de imagen, creación, render form, POST inválido/válido, navbar)
  → **Done**: toda la suite en verde; integración corre con base o se salta sin ella.
- [X] T5.4 Ejecutar `uv run pytest tests/test_tokens_canonicos.py` (VTG)
  → **Done**: en verde; cero cambios de token (SC-UI-001).
- [X] T5.5 Verificación en vivo: `uv run uvicorn app.main:app` (SC-001..SC-006)
  → **Done**: «Nueva propiedad» abre el form; alta válida crea (id/estado `disponible`/imagen local) y redirige a `/propiedades` mostrando la card; alta inválida muestra errores y no crea; con picsum inaccesible se usa el placeholder local.

**Punto de control de fase**: spec 007 cerrada; todas las validaciones finales en verde.

## Fase 6: Hardening de contrato HTTP/UI en validación

> **Mapeo de estructura**: `routes.py` → `app/main.py`;
> `test_propiedades_create_routes.py` / `test_propiedades_create_render.py` →
> `tests/test_smoke.py` (render/rutas) y `app/modules/propiedades/tests/test_propiedades.py`
> (dominio). Se respeta la arquitectura real del proyecto.

- [X] T6.1 Ajustar la firma del endpoint POST de alta para evitar el rechazo automático del framework ante body vacío, en `app/main.py` (`_leer_formulario` con `request.form()` tolerante; sin parámetros `Form(...)`)
  → **Done**: un body vacío/inesperado no produce 422 automático; el control pasa al dominio.
- [X] T6.2 Garantizar que el payload vacío/incompleto pase por la validación de dominio y retorne el formulario HTML con errores, en `app/main.py` + `service.validar_alta` (FR-013)
  → **Done**: el POST delega en `validar_alta`; inválido ⇒ re-render HTML `400`, sin persistir.
- [X] T6.3 Test de integración de `POST` con body vacío/incompleto: respuesta HTML `400` y sin persistencia, en `tests/test_smoke.py` (`test_post_alta_body_vacio_devuelve_html_400_sin_persistir`)
  → **Done**: la prueba afirma `400`, `content-type` HTML y que `crear_propiedad` no se invoca.
- [X] T6.4 Test de contrato para evitar respuesta JSON 422 en el flujo UI de alta, en `tests/test_smoke.py` (`test_post_alta_invalida_no_expone_json_422`)
  → **Done**: la prueba afirma `status != 422`, HTML, sin `"detail"` JSON.
- [X] T6.5 Test de render de errores inline para todos los requeridos con payload vacío, en `tests/test_smoke.py` (`test_post_alta_body_vacio_error_en_cada_requerido`) + unidad de dominio en `test_propiedades.py` (`test_validar_alta_valido_y_vacio`)
  → **Done**: la prueba afirma un `campo__error` por cada uno de los 7 requeridos.
- [X] T6.6 Ejecutar la suite y documentar evidencia de no regresión
  → **Done**: `ruff`/`ruff format`/`mypy --strict` limpios; **49 passed** (suite completa); `test_tokens_canonicos.py` en verde; verificación en vivo: `POST` vacío ⇒ `400 text/html`, 7 errores inline, sin JSON `detail`.

**Punto de control de fase**: El submit inválido desde UI nunca muestra JSON técnico; siempre muestra formulario con errores inline y no persistencia. **Alcanzado.**


---

## Cobertura (trazabilidad)

**Requisitos funcionales**: FR-001 (T3.1/T3.2), FR-002 (T1.2/T1.3), FR-003 (T1.1), FR-004 (T1.3), FR-005 (T1.1), FR-006 (T1.1), FR-007 (T2.1/T2.2/T2.4), FR-008 (T2.1/T2.2/T2.5), FR-009 (T1.3/T3.3), FR-010 (T3.2/T3.3), FR-011 (T4.1), FR-012 (T1.3), FR-UI-001/002 (T4.2/T5.4).

**Criterios de éxito**: SC-001 (T1.5/T3.6/T5.5), SC-002 (T2.4/T2.5/T5.5), SC-003 (T1.4/T3.5), SC-004 (T4.3/T5.5), SC-005 (T1.4/T1.5/T2.5/T3.4/T3.5/T3.6/T4.3), SC-006 (T2.4/T2.5/T5.4), SC-UI-001 (T4.2/T5.4).

## Dependencias y Orden de Ejecución

### Entre fases

- **Fase 1 (Datos/validación)**: sin dependencias (aditivo sobre propiedades). Bloquea la 2 y la 3
- **Fase 2 (Imagen)**: depende de la Fase 1 (integra en `crear_propiedad`)
- **Fase 3 (Rutas/formulario)**: depende de las Fases 1–2 (usa `crear_propiedad`)
- **Fase 4 (Navbar)**: depende de la Fase 3 (la ruta debe existir)
- **Fase 5 (Validación)**: depende de todo lo anterior

### Entre historias

- **US1** (crear válido): T1.1, T1.2, T1.3, T1.5, T2.1–T2.5, T3.1, T3.2, T3.3, T3.6, T4.2 — el MVP
- **US2** (guía ante inválidos): T1.4, T3.5
- **US3** (navegación navbar): T4.1, T4.3

### Paralelismo

- Pruebas independientes: T1.4/T1.5, T2.5, T3.4/T3.5/T3.6, T4.3 (coordinar orden dentro del mismo archivo)

---

## Estrategia de Implementación

### MVP primero (US1)

1. Fase 1 — validación + persistencia.
2. Fase 2 — imagen local con fallback.
3. Fase 3 — rutas + formulario (crear con datos válidos, PRG).
4. **PARAR Y VALIDAR**: alta válida crea la propiedad y redirige a `/propiedades`.
5. Fase 4 — acceso desde el navbar.

### Anti scope creep (No Alcance, del plan)

- **No** editar/eliminar propiedades; **no** filtros/búsqueda/paginación.
- **No** subir imágenes desde el usuario (se generan automáticamente, locales).
- **No** paquetes nuevos (sólo se explicita `httpx`, ya instalado).
- **No** rediseño global más allá del botón del navbar y el formulario.
- **No** cambios de token/paleta (VTG).

### Riesgos que pueden detener la ejecución

| Riesgo | Fase | Qué hacer |
|---|---|---|
| Guardar URL externa de picsum | T2.1/T2.4 | Persistir **siempre** ruta local; SC-006/spec 004 lo atrapa |
| Cuelgue por HTTP saliente | T2.1 | `timeout` + fallback a placeholder |
| `get_session` no commitea | T1.3 | Commit/rollback explícito en el servicio |
| Tocar un token al maquetar | T4.2 | Solo `var(--…)`, sin `:root`; T5.4 lo verifica |

---

## Notas

- Cada tarea lleva su **`→ Done:`** verificable: listo para `speckit.implement` sin ambigüedad.
- Tareas `[P]` = archivos o casos independientes.
- Marcar cada tarea completada como `[X]`, según exige la constitución.
- **Cero UI/tokens fuera de maquetación**: la plantilla nueva y el CSS solo consumen tokens existentes (VTG).
