# Plan de Implementación: Editar Propiedad

**Rama**: `008-editar-propiedad` | **Fecha**: 2026-07-23 | **Spec**: [spec.md](./spec.md)

**Entrada**: Especificación en `.specify/specs/008-editar-propiedad/spec.md` y sus
Clarifications (Session 2026-07-23).

> Aplica la **gobernanza vigente** (constitución + instrucciones del repo). Este
> plan no la repite; sólo decide lo específico de la feature. Por indicación
> explícita, genera **únicamente `plan.md`** (sin research/data-model/contracts/
> quickstart ni tasks).

## Nota de precedencia (spec > prompt del plan)

El prompt del plan contradice la **spec ya clarificada**; se resuelve **a favor de
la spec** (autoridad), sin reabrir lo recién clarificado:

| Punto | Prompt del plan | **Decisión (spec)** |
|---|---|---|
| `banos` | `0.5..8.0` en pasos de 0.5 | **entero 1..10**; medios-baños fuera de alcance |
| `id` inexistente | `404 claro` | **redirige a `/propiedades` con aviso** (query flag) |
| Campos editables | omite `ciudad` y `area` | incluyen **`ciudad`** y **`area`** (NOT NULL del modelo) |

## 1. Resumen técnico

Añadir **edición** de una propiedad como flujo server-rendered dentro del vertical
slice `propiedades`, reutilizando la validación y la política UI de crear (007):

```
card «Editar» ─► GET /propiedades/{id}/editar
                   │  carga la propiedad por id
                   │  ├─ no existe ─► 303 /propiedades?no_encontrada=1 (aviso)
                   │  └─ existe    ─► formulario PRECARGADO (estado = dropdown)
                 POST /propiedades/{id}/editar
                   │  valida (dominio compartido con crear + estado)
                   │  ├─ inválido/body vacío ─► HTML 400 con errores inline (no persiste, no JSON 422)
                   │  └─ válido   ─► actualizar + commit ─► 303 /propiedades?actualizada=1
/propiedades ─► lee ?actualizada=1 / ?no_encontrada=1 y muestra alerta (_alerta.html)
```

- Campos editables: `titulo`, `direccion`, `ciudad`, `precio_mensual`,
  `habitaciones`, `banos`, `area` (cajas de texto) y `estado` (dropdown con el
  actual preseleccionado). **No** cambian `id` ni `imagen`.
- **Validación compartida** con crear; se **unifica `habitaciones` a 1..15**
  (impacto cruzado en 007). `banos` sigue entero 1..10.
- **Cero cambios de token** (VTG): CSS sólo maquetación (botón «Editar»,
  dropdown, formulario); se reutilizan `_form_field.html` y `_alerta.html`.

## 2. Contexto técnico y restricciones

- **Stack**: FastAPI + Jinja2 + HTMX + SQLAlchemy 2.x async + Pydantic v2 +
  asyncpg/PostgreSQL. Formularios con `python-multipart` (ya presente).
- **Sesión**: `get_session` **no** commitea; el servicio define el límite
  transaccional (`commit`/`rollback`).
- **Rutas** en `app/main.py` (no hay `routes.py`); **plantillas** en
  `app/templates/` (no per-módulo). Componentes reutilizables: `_form_field.html`,
  `_alerta.html`, `_card_propiedad.html`, `base.html` (zona flash).
- **Restricciones**: server-rendered; sin frameworks/deps nuevos; vertical slice
  (lógica en servicio/repositorio, no en plantillas); async-first; imágenes
  intactas; VTG.

## 3. Artefactos y archivos a tocar

> Mapeo de estructura: el prompt cita `routes.py` y
> `app/modules/propiedades/templates/editar_propiedad.html`; en este proyecto son
> `app/main.py` y `app/templates/editar_propiedad.html`.

| Archivo | Acción | Responsabilidad |
|---|---|---|
| `app/modules/propiedades/schemas.py` | **modificar** | Validación **compartida** (base con `habitaciones` 1..15, `banos` 1..10, `area`>0, `precio>0`, textos obligatorios); `PropiedadEditar` = base + `estado` (validado contra el catálogo). Añadir `id` a `PropiedadCard` |
| `app/modules/propiedades/repository.py` | **modificar** (aditivo) | `obtener_por_id(sesion, id) -> Propiedad \| None`; no toca funciones previas |
| `app/modules/propiedades/service.py` | **modificar** | `validar_edicion(crudos) -> (PropiedadEditar \| None, errores)` (reutiliza el mapeo de errores existente); `actualizar_propiedad(sesion, id, datos) -> PropiedadOut \| None` (carga por id, muta campos editables, **commit**; `None` si no existe); incluir `id` en `_a_card` |
| `app/main.py` | **modificar** | `GET /propiedades/{id}/editar` (precarga o redirect con aviso) y `POST /propiedades/{id}/editar` (validar→400 HTML / éxito→303 con flag). En `pagina_propiedades`, leer `?actualizada=1` / `?no_encontrada=1` y pasar el aviso al template |
| `app/templates/editar_propiedad.html` | **nuevo** | Formulario de edición precargado; `estado` como `<select>` con el actual seleccionado; resto cajas de texto; errores inline con `_form_field.html` |
| `app/templates/components/_card_propiedad.html` | **modificar** | Botón/enlace «Editar» → `/propiedades/{{ propiedad.id }}/editar` |
| `app/templates/propiedades.html` | **modificar** | Renderizar la alerta de confirmación/aviso cuando el listado recibe el flag |
| `app/static/css/app.css` | **modificar** (maquetación) | Estilo del botón «Editar» en la card y del `<select>`; sólo `var(--…)`, sin tocar `:root` |
| `app/modules/propiedades/tests/test_propiedades.py` | **modificar** | Unit de validación compartida (incl. 1..15 y `estado`), `obtener_por_id`, `actualizar_propiedad`; ajustar/añadir la prueba de crear por el cambio 1..15 |
| `tests/test_smoke.py` | **modificar** | GET precarga, POST éxito/inválido/body vacío/id inexistente, botón «Editar» en la card, alerta en el listado |

**No se tocan**: `models.py` (la entidad ya sirve; sin migración — `banos` sigue
entero), el bloque `:root` de `app.css`.

## 4. Contratos GET/POST

**`GET /propiedades/{id}/editar`**
- **id existe** → `200` HTML con el formulario **precargado** (estado
  preseleccionado en el dropdown).
- **id inexistente** → `303` a `/propiedades?no_encontrada=1` (el listado muestra
  el aviso). Sin 404, sin error.

**`POST /propiedades/{id}/editar`** (form-urlencoded)
- Campos: `titulo`, `direccion`, `ciudad`, `precio_mensual`, `habitaciones`,
  `banos`, `area`, `estado`.
- **Éxito** → actualiza y responde `303` a `/propiedades?actualizada=1`.
- **Inválido / body vacío / Content-Type inesperado** → `400` **HTML** con el
  formulario y errores inline por campo; **no** persiste; **no** JSON 422.
- **`estado` fuera del catálogo** → rechazado (error en el campo estado).
- **id inexistente en POST** → `303` a `/propiedades?no_encontrada=1` (mismo
  aviso; no persiste).

**`GET /propiedades`** (listado, 006) — lee `?actualizada=1` / `?no_encontrada=1`
y renderiza la alerta correspondiente con `_alerta.html`; sin flag, sin alerta.

## 5. Diseño de validaciones de dominio

- **Validación compartida** (una sola fuente de reglas para crear y editar):
  - Textos obligatorios (`titulo`, `direccion`, `ciudad`): `strip` + no vacío.
  - `precio_mensual`: `Decimal > 0`. `area`: `int > 0`.
  - `habitaciones`: `int` **1..15** (unificado; **cambia crear 007**).
  - `banos`: `int` **1..10** (sin cambios de tipo; medios-baños fuera de alcance).
- **`PropiedadEditar`** = base compartida **+ `estado`** (tipado con el `Enum` del
  dominio; un valor fuera del catálogo produce error → FR-007).
- **`PropiedadCrear`** pasa a apoyarse en la **misma base** para heredar el
  cambio 1..15; su comportamiento de crear (estado por defecto `disponible`) no
  cambia.
- **Mapeo de errores**: se reutiliza el helper de dominio existente
  (`_errores_por_campo`) que ya produce mensajes en español por campo.
- **No persistencia parcial**: la actualización sólo ocurre tras validar; ante
  error no se toca la base (la ruta ni siquiera carga-muta-commitea).

### Impacto cruzado (obligatorio en tasks)

- **007 (crear)**: al unificar `habitaciones` a 1..15, actualizar la validación y
  su prueba (un valor 16..20 pasa a ser inválido). Verificar que la suite de
  crear sigue verde.
- **006 (card/listado)**: `PropiedadCard` gana `id` (para el enlace «Editar»); el
  listado lee los flags de query para la alerta.

## 6. Diseño de UI del formulario de edición

- **Precarga**: cada caja de texto trae el valor actual; el `<select>` de
  `estado` marca `selected` en el valor actual. Se reutiliza `_form_field.html`
  para los campos de texto; el dropdown es un `<select>` con las opciones del
  catálogo (etiquetas capitalizadas).
- **Errores**: inline por campo (mismo patrón que crear), conservando lo
  introducido; código `400`.
- **Alineación con crear**: mismas clases de formulario y botones (`.boton`,
  `.campo*`), misma disposición; el botón «Editar» de la card usa el estilo de
  botón existente (maquetación).
- **Confirmación**: al volver al listado con `?actualizada=1`, se muestra una
  alerta de éxito «Propiedad actualizada» con `_alerta.html`.

## 7. Fases de implementación (con checkpoints)

### Fase 1 — Validación compartida y acceso a datos
- **Tareas**: base de validación compartida (1..15) + `PropiedadEditar` (con
  `estado`); ajustar `PropiedadCrear` a la base; `repository.obtener_por_id`;
  `service.validar_edicion` y `service.actualizar_propiedad`; `id` en
  `PropiedadCard`/`_a_card`.
- **Checkpoint**: unit de validación (incl. 1..15 y estado inválido),
  `obtener_por_id` y `actualizar_propiedad` (integración: actualiza esa fila,
  conteo total intacto, imagen/id intactos); **crear 007 sigue verde**; `ruff`/
  `mypy --strict` limpios.

### Fase 2 — Rutas + formulario de edición
- **Tareas**: `GET/POST /propiedades/{id}/editar` en `main.py`;
  `editar_propiedad.html` (precarga + dropdown); mapeo de errores → 400 HTML;
  redirecciones con flags.
- **Checkpoint**: GET precarga `200`; GET id inexistente → `303 ?no_encontrada=1`;
  POST válido → `303 ?actualizada=1`; POST inválido/body vacío → `400` HTML con
  errores, sin persistir, sin JSON 422.

### Fase 3 — Card «Editar» + confirmación en el listado
- **Tareas**: botón «Editar» en `_card_propiedad.html`; lectura de flags en
  `pagina_propiedades` + alerta en `propiedades.html`; CSS de maquetación.
- **Checkpoint**: cada card enlaza a `/propiedades/{id}/editar`; el listado con
  `?actualizada=1` muestra la alerta; `test_tokens_canonicos.py` en verde.

### Fase 4 — Validación final
- **Tareas**: puertas (ruff/format/mypy), suite completa, tokens, verificación en
  vivo.
- **Checkpoint**: ver «Criterio de cierre».

## 8. Estrategia de pruebas

| Nivel | Qué | Cómo |
|---|---|---|
| Unitario | Validación compartida | Válidos/inválidos: requeridos, solo-espacios, `precio≤0`, `habitaciones` fuera de 1..15, `banos` fuera de 1..10, `estado` fuera del catálogo (sin base) |
| Unitario/Integración | `obtener_por_id`, `actualizar_propiedad` | Con base (se salta sin ella): carga por id; actualiza campos; conteo total intacto; `id`/`imagen` intactos; `None` si no existe |
| Render/UI | Rutas y formulario | `ASGITransport`: GET precarga `200`; GET id inexistente `303 ?no_encontrada=1`; POST válido `303 ?actualizada=1` (servicio mockeado); POST inválido/vacío `400` HTML sin JSON; botón «Editar» en la card; alerta en el listado |
| Regresión | Crear 007 + Tokens | Suite de crear en verde tras 1..15; `test_tokens_canonicos.py` en verde |

## 9. Riesgos y mitigaciones

| Riesgo | Mitigación |
|---|---|
| El cambio 1..15 rompe crear (007) | Tarea explícita: actualizar validación+prueba de crear; correr su suite |
| `PropiedadCard` sin `id` para el enlace | Añadir `id` al DTO y a `_a_card` (aditivo) |
| Persistencia parcial ante error | Validar antes de cargar/mutar/commitear; sólo se persiste en éxito |
| `get_session` no commitea | `commit`/`rollback` explícito en el servicio |
| Exponer JSON 422 en la UI | Leer el form con tolerancia (patrón de 007) y responder HTML 400 |
| Concurrencia (dos ediciones a la vez) | **Last-write-wins** (sin bloqueo optimista); aceptable para el alcance, documentado |
| Tocar un token al maquetar | Sólo `var(--…)`, sin `:root`; `test_tokens_canonicos.py` lo atrapa |

## 10. Criterio de cierre

- [ ] `ruff check .` + `ruff format --check .` limpios.
- [ ] `mypy --strict app/modules` sin errores.
- [ ] `pytest` en verde: validación compartida, `obtener_por_id`,
      `actualizar_propiedad`, rutas de edición, card, alerta, **y crear 007**.
- [ ] `tests/test_tokens_canonicos.py` en verde (cero cambios de token).
- [ ] En vivo: «Editar» abre el form precargado (estado seleccionado); guardar
      válido actualiza y vuelve al listado con confirmación; inválido/body vacío
      muestra errores sin persistir; id inexistente redirige con aviso.
- [ ] Trazabilidad: FR-001..FR-010 y SC-001..SC-005/SC-UI-001 cubiertos.

## No Alcance (anti scope creep)

- **No** crear ni eliminar propiedades; **no** filtros/búsqueda/paginación.
- **No** cambiar imagen ni `id`; **no** medios-baños (0.5) — `banos` sigue entero.
- **No** dependencias nuevas; **no** rediseño global más allá del botón «Editar»,
  el dropdown y el formulario.
- **No** cambios de token/paleta (VTG).
