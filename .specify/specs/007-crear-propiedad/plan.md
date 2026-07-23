# Plan de Implementación: Alta de Propiedad

**Rama**: `007-crear-propiedad` | **Fecha**: 2026-07-22 | **Spec**: [spec.md](./spec.md)

**Entrada**: Especificación en `.specify/specs/007-crear-propiedad/spec.md` y sus
Clarificaciones (Session 2026-07-22).

> Aplica la **gobernanza vigente** (constitución + instrucciones del repo). Este
> plan no la repite; sólo decide lo específico de la feature. Por indicación
> explícita, este `speckit.plan` genera **únicamente `plan.md`** (sin
> research/data-model/contracts/quickstart ni tasks).

## 1. Resumen técnico

Añadir el **alta de propiedad** como un flujo server-rendered dentro del vertical
slice `propiedades`:

```
navbar «Nueva propiedad» ─► GET /propiedades/nueva (formulario)
                            POST /propiedades/nueva
                              │  valida (PropiedadCrear, Pydantic v2)
                              │  ├─ inválido ─► re-render del form con errores por campo (no persiste)
                              │  └─ válido   ─► service.crear_propiedad
                              │                   ├─ genera imagen (picsum → guarda local; fallback local)
                              │                   ├─ repository.crear (INSERT) + commit
                              │                   └─ POST-Redirect-GET 303 ─► /propiedades
```

- **id** autogenerado (UUID); **estado** por defecto `disponible`.
- **Imagen**: se descarga de `picsum.photos` en el servidor y se **guarda
  localmente**; se persiste una **ruta local** (nunca URL http), preservando el
  invariante de imágenes de la spec 004 (SC-006). Ante fallo de picsum, imagen de
  **reemplazo local**; el alta no se rompe.
- **Cero cambios de token** (VTG): el CSS nuevo es maquetación de formulario y
  botón; se reutilizan `_form_field.html` y `_alerta.html`.

## 2. Contexto técnico

- **Stack**: FastAPI + Jinja2 + HTMX (vendoreado) + SQLAlchemy 2.x async +
  Pydantic v2 + asyncpg/PostgreSQL. Formularios: `python-multipart` (ya presente).
- **Cliente HTTP**: `httpx` **ya está en el entorno** (transitivo de
  `fastapi[standard]`, v0.28.x). Para no depender de un transitivo en código de
  runtime, se **declara explícitamente** `httpx` en `pyproject.toml` (no es un
  paquete nuevo: ya está resuelto e instalado; no se descarga nada nuevo).
- **Sesión**: `get_session` cede una `AsyncSession` pero **no** hace commit
  (`expire_on_commit=False`); el **servicio** define el límite transaccional
  (`add` + `commit`, `rollback` ante error).
- **Rutas**: viven en `app/main.py` (el proyecto **no** tiene `routes.py` por
  módulo; se sigue el patrón de `home`/`pagina_propiedades`).
- **Plantillas**: en `app/templates/` (no per-módulo). Componentes reutilizables:
  `_form_field.html` (label + input + error inline + aria), `_alerta.html`,
  `_navbar.html`, `base.html` (zona flash).
- **Restricciones**: server-rendered; sin frameworks CSS/JS externos; sin
  recursos externos servidos al navegador; imágenes **locales**; vertical slice
  (lógica en servicio/repositorio, no en plantillas); async-first.

## 3. Artefactos y archivos a tocar (por vertical slice)

> Nota de estructura: el prompt menciona `routes.py` y
> `app/modules/propiedades/templates/`. En este proyecto **no** existen; el mapeo
> real es `app/main.py` para rutas y `app/templates/` para plantillas. Se respeta
> la arquitectura vigente en lugar de inventar carpetas nuevas.

| Archivo | Acción | Responsabilidad |
|---|---|---|
| `app/modules/propiedades/schemas.py` | **modificar** (aditivo) | Añadir `PropiedadCrear` (entrada validada: requeridos, rangos, normalización) |
| `app/modules/propiedades/repository.py` | **modificar** (aditivo) | Añadir `crear(sesion, propiedad) -> Propiedad` (`add` + `flush`/`refresh`); no toca funciones previas |
| `app/modules/propiedades/imagenes.py` | **nuevo** | `generar_imagen(id) -> str`: descarga picsum (async, con timeout), guarda en `app/static/img/propiedades/<id>.jpg`, devuelve ruta local; fallback a placeholder local |
| `app/modules/propiedades/service.py` | **modificar** (aditivo) | `crear_propiedad(sesion, datos) -> PropiedadOut`: genera imagen, construye `Propiedad` (estado `disponible`, id UUID), persiste vía repositorio, **commit**, devuelve DTO |
| `app/main.py` | **modificar** | Rutas `GET /propiedades/nueva` (form) y `POST /propiedades/nueva` (valida → error re-render / éxito PRG 303 a `/propiedades`) |
| `app/templates/propiedad_nueva.html` | **nuevo** | Formulario server-rendered; usa `_form_field.html` por campo; muestra errores y conserva valores; `seccion_activa="propiedades"` |
| `app/templates/components/_navbar.html` | **modificar** | Botón/enlace «Nueva propiedad» en `navbar__acciones` → `/propiedades/nueva` |
| `app/static/css/app.css` | **modificar** (maquetación) | Estilos del formulario de alta y del botón «Nueva propiedad»; sólo `var(--…)`, sin tocar `:root` |
| `app/static/img/placeholder-propiedad.svg` | **nuevo** (asset local) | Imagen de reemplazo ante fallo de picsum |
| `app/static/img/propiedades/.gitkeep` + `.gitignore` | **nuevo/modificar** | Carpeta destino de imágenes generadas; se ignoran los archivos generados (no se commitean), se conserva la carpeta |
| `pyproject.toml` | **modificar** | Declarar `httpx` explícitamente (ya resuelto vía `fastapi[standard]`) |
| `app/modules/propiedades/tests/test_propiedades.py` | **modificar** | Unit de validación (`PropiedadCrear`), fallback de imagen (mock), e integración de creación (con base) |
| `tests/test_smoke.py` | **modificar** | Render del form, POST inválido (errores, no persiste), POST válido (303 a `/propiedades`), botón del navbar |

**No se tocan**: `models.py` (la entidad ya sirve; `id`/timestamps tienen
defaults), el listado `/propiedades` (spec 006), el bloque `:root` de `app.css`.

## 4. Contratos de creación (entrada/salida y errores)

**`GET /propiedades/nueva`** → `200` HTML con el formulario vacío.

**`POST /propiedades/nueva`** (form-urlencoded):

- Campos: `titulo`, `direccion`, `ciudad`, `precio_mensual`, `habitaciones`,
  `banos`, `area`.
- **Éxito** (datos válidos): se crea la propiedad (id UUID, `estado=disponible`,
  imagen local) y se responde **`303`** con `Location: /propiedades` (PRG).
- **Error de validación**: **no** persiste nada; re-render del formulario con los
  **mensajes por campo** y los **valores introducidos** conservados. Código
  `422` (o `200` con errores; se fija en implementación, verificable por «no se
  creó y hay error»).

**Servicio** `crear_propiedad(sesion, datos: PropiedadCrear) -> PropiedadOut`:

- Entrada: DTO ya validado. Salida: `PropiedadOut` (no la entidad ORM).
- Efecto: inserta una fila y hace commit; ante excepción, `rollback` y propaga
  un error tipado que la ruta traduce a mensaje.

## 5. Diseño de validaciones (`PropiedadCrear`, Pydantic v2)

| Campo | Regla |
|---|---|
| `titulo` | str, `strip_whitespace`, `min_length=1` (solo-espacios ⇒ vacío ⇒ error) |
| `direccion` | str, `strip_whitespace`, `min_length=1` |
| `ciudad` | str, `strip_whitespace`, `min_length=1` |
| `precio_mensual` | `Decimal`, `gt=0` (no numérico o ≤ 0 ⇒ error) |
| `habitaciones` | `int`, `ge=1`, `le=20` |
| `banos` | `int`, `ge=1`, `le=10` |
| `area` | `int`, `gt=0` |

- **Normalización**: los strings se recortan (`strip`) antes de validar; un valor
  con solo espacios cae por `min_length=1`.
- **Coerción**: Pydantic convierte `"1200.50"`→`Decimal`, `"3"`→`int`; cadenas no
  numéricas o vacías en campos numéricos producen `ValidationError`.
- **Mapa de errores**: la ruta captura `ValidationError` y proyecta
  `error.errors()` a un dict `{campo: mensaje}` en español, que la plantilla pinta
  con `_form_field.html` (que ya soporta `error` y `valor`).

## 6. Diseño de generación de imagen con picsum

- **Estrategia**: en el alta, `imagenes.generar_imagen(id)` hace una petición
  **async** (`httpx.AsyncClient`) a `https://picsum.photos/seed/<id>/800/500`,
  con **timeout** (p. ej. ~5 s, patrón del `TIEMPO_LIMITE_SALUD_S`), y **guarda
  los bytes** en `app/static/img/propiedades/<id>.jpg`. Devuelve la **ruta
  local** `/static/img/propiedades/<id>.jpg`.
- **Fallback ante error** (timeout, red, HTTP ≠ 200, escritura): se registra
  `logger.warning` (sin datos sensibles) y se devuelve la ruta del **placeholder
  local** `/static/img/placeholder-propiedad.svg`. El alta **se completa** igual.
- **Impacto en consistencia (SC-006)**: como el campo `imagen` siempre guarda una
  **ruta local**, el invariante «ninguna imagen es URL http» (prueba de la spec
  004) **sigue en verde**, y el navegador nunca carga un recurso externo.
- **Archivos generados**: viven bajo `app/static/img/propiedades/` y se
  **ignoran** en git (no se commitean); se conserva la carpeta con `.gitkeep`.

## 7. Navegación y UX post-creación

- **Entrada**: botón «Nueva propiedad» en `navbar__acciones` → `/propiedades/nueva`
  (estilo de botón primario, maquetación con tokens existentes).
- **Post-creación**: **POST-Redirect-GET** → `303` a `/propiedades`, de modo que
  una recarga no reenvíe el formulario (evita alta duplicada) y el usuario vea de
  inmediato la nueva card.
- **Errores**: la misma página de creación se re-renderiza con los mensajes por
  campo y los valores conservados; opcionalmente un `_alerta.html` de resumen.
- **Accesibilidad**: `_form_field.html` ya asocia `label`, `aria-invalid` y
  `aria-describedby`; se reutiliza tal cual.

## 8. Fases de implementación (con criterios de salida)

### Fase 1 — Validación y persistencia
- **Precondición**: dominio propiedades (spec 004) aplicado.
- **Tareas**: `PropiedadCrear` (schema), `repository.crear`, `service.crear_propiedad`
  (sin imagen todavía: la imagen se inyecta en Fase 2).
- **Criterio de salida**: unit de validación (requeridos/rangos/normalización) e
  integración de creación (con base: `count` +1, id UUID, `estado=disponible`)
  en verde; `ruff`/`mypy --strict` limpios.

### Fase 2 — Generación de imagen
- **Precondición**: Fase 1.
- **Tareas**: `imagenes.generar_imagen` (descarga + guardado local + timeout +
  fallback), placeholder local, carpeta + `.gitignore`, declarar `httpx`;
  integrar en `crear_propiedad`.
- **Criterio de salida**: unit de fallback (picsum simulado que falla ⇒ ruta de
  placeholder, sin excepción); la imagen persistida es una ruta local.

### Fase 3 — Rutas + formulario + errores
- **Precondición**: Fases 1–2.
- **Tareas**: `GET/POST /propiedades/nueva` en `main.py`; `propiedad_nueva.html`
  con `_form_field.html`; mapeo de errores; PRG en éxito.
- **Criterio de salida**: render del form (`200`); POST inválido no persiste y
  muestra errores; POST válido responde `303` a `/propiedades`.

### Fase 4 — Navbar y navegación
- **Precondición**: Fase 3 (la ruta existe).
- **Tareas**: botón «Nueva propiedad» en `_navbar.html`; CSS de maquetación del
  botón/form.
- **Criterio de salida**: el navbar enlaza a `/propiedades/nueva`;
  `test_tokens_canonicos.py` en verde.

### Fase 5 — Validación final
- **Precondición**: Fases 1–4.
- **Tareas**: puertas + tokens + verificación en vivo.
- **Criterio de salida**: ver «Definición de listo».

## 9. Estrategia de pruebas

| Nivel | Qué | Cómo |
|---|---|---|
| Unitario | `PropiedadCrear` | Casos válidos/inválidos: faltantes, solo-espacios, no numérico, precio ≤ 0, rangos hab/baños/area (sin base) |
| Unitario | Fallback de imagen | `generar_imagen` con picsum simulado que lanza/timeout ⇒ ruta de placeholder; con éxito simulado ⇒ ruta local (mock de `httpx`, sin red) |
| Integración | `repository.crear` / `crear_propiedad` | Con base (se salta sin ella): inserta, `count` +1, id/estado/imagen local |
| Render/UI | Formulario y flujos | `httpx.AsyncClient`+`ASGITransport`: GET form `200`; POST inválido ⇒ errores y no persiste; POST válido ⇒ `303` a `/propiedades` (servicio/imagen mockeados, sin red ni base); botón del navbar presente |
| Regresión | Tokens (VTG) | `tests/test_tokens_canonicos.py` en verde |

## 10. Riesgos, dependencias y mitigaciones

| Riesgo | Mitigación |
|---|---|
| `httpx` como transitivo de `fastapi[standard]` | Declararlo explícito en `pyproject` (ya instalado; no se descarga paquete nuevo) |
| HTTP saliente en la ruta del request (latencia/cuelgue) | `timeout` acotado + fallback a placeholder; el alta nunca depende del éxito de picsum |
| Escritura de archivos en `app/static` en runtime | Carpeta dedicada + `.gitignore`; fallo de escritura ⇒ fallback; sin datos sensibles en logs |
| Romper el invariante de imágenes locales (SC-006) | Persistir **siempre** ruta local; la prueba de la spec 004 lo verifica |
| `get_session` no commitea | El **servicio** hace `commit`/`rollback` explícito |
| Tocar un token al maquetar el form/botón | Sólo `var(--…)`, sin editar `:root`; `test_tokens_canonicos.py` lo atrapa |
| Doble alta por recarga | PRG (`303`) tras crear |

## 11. Complexity Tracking

| Excepción / trade-off | Por qué es necesaria | Alternativa descartada |
|---|---|---|
| **HTTP saliente** en el alta (picsum) | La spec exige imagen generada automáticamente | Imagen fija/local determinística — rechazada en clarificación |
| **Escritura de archivos** en `static` | Para persistir ruta **local** y preservar el invariante de imágenes (SC-006) | Guardar URL externa — rompería la spec 004 y cargaría recurso externo |
| Declarar `httpx` explícito | Código de runtime no debe depender de un transitivo | Usar `urllib` stdlib — es **bloqueante**, viola async-first |

Estas complejidades están acotadas al slice `propiedades` y no alteran otras
features.

## 12. Definición de listo para `tasks.md`

- [ ] `ruff check .` y `ruff format --check .` limpios.
- [ ] `mypy --strict app/modules` sin errores.
- [ ] `pytest` en verde: validación, fallback de imagen, creación (integración),
      render del form, POST inválido/válido, navbar.
- [ ] `tests/test_tokens_canonicos.py` en verde (cero cambios de token).
- [ ] En vivo: «Nueva propiedad» abre el form; alta válida crea la propiedad
      (id/estado/imagen local) y redirige a `/propiedades` mostrando la card;
      alta inválida muestra errores y no crea; con picsum caído, usa placeholder.
- [ ] Trazabilidad: FR-001..FR-012 y SC-001..SC-006/SC-UI-001 cubiertos.

## 13. Decisión técnica de frontera HTTP:

- La validación de negocio para campos requeridos se centraliza en service.
- El endpoint POST no debe bloquear en la capa de validación automática de framework para casos de body vacío.
- El contrato de error para UI web es siempre template HTML con estado de formulario y errores tipados.

## 14. Diseño de implementación:
- Ajustar parámetros de entrada del POST para aceptar vacío y permitir paso al servicio.
- Mantener el mapeo de errores tipados por campo y render inline.
- Garantizar no persistencia en cualquier combinación inválida.

## 15. Estrategia de pruebas (ampliación):
- Integración: POST con payload vacío/incompleto devuelve 400 HTML con errores de dominio.
- Integración: no hay redirección ni persistencia en esos casos.
- Render: se muestran errores inline por cada campo obligatorio.
- Regresión: no reaparece respuesta JSON técnica en flujo UI web.

## 16. Riesgo y mitigación nuevos:
- Riesgo: regresión al comportamiento JSON 422 por cambios en firma del endpoint.
- Mitigación: test de contrato HTTP/UI específico y obligatorio en suite de propiedades.


## No Alcance (anti scope creep)

- **No** editar ni eliminar propiedades; **no** filtros/búsqueda/paginación.
- **No** subir imágenes desde el usuario (se generan automáticamente).
- **No** nuevos frameworks CSS/JS; **no** paquetes nuevos (sólo se explicita uno
  ya instalado).
- **No** rediseño global más allá del botón del navbar y el formulario.
- **No** cambios de token/paleta (VTG).
