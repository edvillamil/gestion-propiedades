# Research — Página de Propiedades en Cards

**Spec**: [spec.md](./spec.md) | **Plan**: [plan.md](./plan.md)

Decisiones técnicas específicas de esta feature. No repite la gobernanza vigente;
solo resuelve lo propio de la 006. Las decisiones de alcance ya cerradas en la
spec (ruta única, formato, imagen faltante, breakpoints) se referencian, no se
reabren.

## D-001 — Ruta única server-rendered `GET /propiedades`

- **Decisión**: una sola ruta server-rendered en `app/main.py` (mismo patrón que
  `home`) que consulta y renderiza HTML. No hay endpoint JSON/API ni `routes.py`
  nuevo.
- **Rationale**: consistente con el precedente del proyecto (spec 005, la página
  resuelve en su render) y con «sin alcance no solicitado». «Endpoint» y
  «página» son dos pasos de construcción de la misma ruta, no dos superficies
  HTTP.
- **Alternativas**: endpoint JSON + página que lo consume → rechazada (superficie
  extra, contrato JSON, más pruebas; nadie lo pidió).

## D-002 — Reutilizar el acceso a datos existente; presenter en el servicio

- **Decisión**: reutilizar `repository.listar` y `service.listar_propiedades`
  (spec 004) para obtener las propiedades reales. Añadir en el servicio de
  propiedades un **presenter** `listar_para_cards(sesion) -> Sequence[PropiedadCard]`
  y una función pura `_a_card(PropiedadOut) -> PropiedadCard`.
- **Rationale**: additivo, sin nuevas consultas; la lógica de presentación
  (formateo, mapeo de estado) vive en Python, nunca en la plantilla (FR-011).
- **Alternativas**: formatear en la plantilla → rechazada (lógica en template);
  nueva consulta dedicada → innecesaria (ya existe `listar`).

## D-003 — DTO de presentación `PropiedadCard`

- **Decisión**: DTO Pydantic **frozen** en `schemas.py` con los campos ya listos
  para pintar: `titulo`, `direccion`, `habitaciones`, `banos`, `imagen`,
  `tiene_imagen` (bool), `precio` (str, p. ej. `"$1,200/mes"`), `area` (str,
  p. ej. `"120 m²"`), `estado_etiqueta` (str), `estado_variante` (str).
- **Rationale**: la plantilla solo interpola strings; el formateo (D-004) y el
  mapeo de estado (D-005) se resuelven al construir el DTO. Coherente con la
  frontera de DTO del dominio (no se expone la entidad ORM).

## D-004 — Formato de precio y área

- **Decisión**: precio = `"$" + miles(precio_mensual) + "/mes"` (separador de
  miles `,`, sin decimales); área = `str(area) + " m²"`. Formateo en `_a_card`.
- **Rationale**: decidido en clarificación (Q2). Legible y consistente con el
  ejemplo previo del panel.

## D-005 — Mapeo estado → variante de píldora

- **Decisión** (reutiliza `_badge_estado.html` y sus variantes existentes):
  `disponible → exito`, `rentada → acento`, `mantenimiento → advertencia`,
  `inactiva → neutro`. La etiqueta visible es el valor capitalizado
  (`Disponible`, `Rentada`, …).
- **Rationale**: el badge no conoce el dominio; cada feature mapea su Enum. Cubre
  el catálogo cerrado completo (incluye estados ≠ disponible/rentada).

## D-006 — Grid responsive y rework de la card (maquetación)

- **Decisión**: clase `.propiedades__grid` con `grid-template-columns:
  repeat(3,1fr)` y los mismos `@media` existentes (`max-width: 1023.98px` → 2
  columnas; `max-width: 639.98px` → 1 columna). Rework de `.card-propiedad`
  (imagen dominante arriba, bloque de info debajo) y estilos del marcador de
  imagen. Solo **maquetación**; consume tokens existentes vía `var(--…)`; no se
  toca el bloque `:root`.
- **Rationale**: replica el patrón ya probado de `home__metricas` (3/2/1). La
  comprobación de tokens (`test_tokens_canonicos.py`) solo vigila `:root`, así
  que añadir clases de layout es seguro (VTG).
- **Alternativas**: breakpoints nuevos → rechazada en clarificación (Q1).

## D-007 — Imagen faltante: doble red

- **Decisión**: si `imagen` viene vacía/ausente → `tiene_imagen = False` y el
  servidor pinta el bloque marcador (verificable en render). Si hay ruta, se
  emite `<img>` con `onerror` que sustituye por el marcador al fallar la carga.
  Icono del set vendoreado; sin recursos externos.
- **Rationale**: decidido en clarificación (Q3). Cubre dato vacío (testeable) y
  archivo inexistente (red de seguridad en el navegador).

## D-008 — Navegación del sidebar y estado activo

- **Decisión**: en `_sidebar.html`, cambiar el destino de la entrada
  «Propiedades» de `"#"` a `"/propiedades"`. La ruta pasa `seccion_activa =
  "propiedades"` en el contexto; `base.html` ya incluye el sidebar y Jinja
  propaga la variable al `include`, así que no hay que editar `base.html`.
- **Rationale**: cambio mínimo y localizado; la activación ya está soportada por
  el componente (`seccion_activa | default("panel")`).

## D-009 — Estado vacío

- **Decisión**: si no hay propiedades, la página renderiza un bloque de estado
  vacío explícito (sin grid). Se reutiliza el patrón de mensaje/estado vacío ya
  presente en el sistema (mismas clases utilitarias/tokens), sin CTA nuevo.
- **Rationale**: FR-008; verificable con una prueba de render sin propiedades.
