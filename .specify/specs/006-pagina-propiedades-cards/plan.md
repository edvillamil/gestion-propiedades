# Plan de Implementación: Página de Propiedades en Cards

**Rama**: `006-pagina-propiedades-cards` | **Fecha**: 2026-07-22 | **Spec**: [spec.md](./spec.md)

**Entrada**: Especificación de feature en `.specify/specs/006-pagina-propiedades-cards/spec.md`

> Aplica la **gobernanza vigente** (constitución + instrucciones del
> repositorio). Este plan no la repite; solo decide lo específico de esta
> feature. Ver decisiones en [research.md](./research.md), contrato en
> [contracts/pagina-propiedades.md](./contracts/pagina-propiedades.md) y el DTO
> de vista en [data-model.md](./data-model.md).

## Resumen técnico de la arquitectura

Una página server-rendered que lista propiedades reales en cards, con el mínimo
de piezas y reutilizando el dominio existente:

```
GET /propiedades (main.py)  ──►  propiedades.service.listar_para_cards  ──►  listar_propiedades  ──►  repository.listar  ──►  BD
      (vista + layout)            (presenter: PropiedadOut → PropiedadCard)     (DTO de dominio)         (SELECT ...)
```

- **Ruta única** server-rendered (D-001): sin endpoint JSON, sin `routes.py`.
- El **presenter** (D-002/D-003) proyecta cada `PropiedadOut` a un `PropiedadCard`
  con strings ya formateados (precio, área) y el estado mapeado a variante +
  etiqueta (D-004/D-005). La plantilla solo interpola (FR-011).
- La **página** reelabora el esqueleto `_card_propiedad.html` (imagen arriba,
  info debajo) y usa una **grilla 3/2/1** que replica los cortes existentes
  (D-006). Solo maquetación; cero cambios de token (VTG).
- **Imagen faltante** con doble red (D-007). **Estado vacío** explícito (D-009).
- El **sidebar** pasa a enlazar `/propiedades` con estado activo (D-008).

## Chequeo de Constitución

Aplica la gobernanza vigente (ocho principios). Verificación específica:

| Principio | Veredicto | Nota específica |
|---|---|---|
| III. Vertical Slice | ✅ | Todo vive en el slice `propiedades` (presenter + DTO); la ruta de página se cablea en `main.py`, como `home` |
| IV. Stack / sin deps | ✅ | Cero dependencias nuevas; icono del marcador del set vendoreado |
| V. Calidad de dominio | ✅ | Presentación en Python (presenter/DTO), no en plantilla; no se expone la entidad ORM |
| VII. Async-First | ✅ | Ruta, servicio y consulta `async` |
| VIII. Tokens | ✅ | Solo se añaden clases de **maquetación** (grid/card) que consumen `var(--…)`; no se toca `:root`; `test_tokens_canonicos.py` sigue verde (SC-UI-001) |

Resto de principios: sin impacto específico. **Puerta: PASA.** Seguimiento de
Complejidad vacío.

## Módulos y archivos afectados (responsabilidad por archivo)

| Archivo | Acción | Responsabilidad concreta |
|---|---|---|
| `app/modules/propiedades/schemas.py` | **modificar** (aditivo) | Añadir `PropiedadCard` (DTO frozen de presentación con precio/área ya formateados, estado_variante/estado_etiqueta, `tiene_imagen`) |
| `app/modules/propiedades/service.py` | **modificar** (aditivo) | Añadir `_a_card(PropiedadOut) -> PropiedadCard` (pura: formatea y mapea estado) y `listar_para_cards(sesion) -> Sequence[PropiedadCard]` (reutiliza `listar_propiedades`) |
| `app/main.py` | **modificar** | Añadir ruta `GET /propiedades` (server-rendered): inyecta `SesionDep`, llama a `listar_para_cards`, renderiza `propiedades.html` con `seccion_activa="propiedades"` |
| `app/templates/propiedades.html` | **nuevo** | Extiende `base.html`; `h1` «Propiedades»; grid de cards o bloque de estado vacío |
| `app/templates/components/_card_propiedad.html` | **modificar** (rework) | Reelaborar el esqueleto: imagen dominante arriba (con `onerror` + marcador) y bloque de info debajo; incluye `_badge_estado.html` con la variante recibida |
| `app/templates/components/_sidebar.html` | **modificar** | Cambiar el destino de la entrada «Propiedades» de `#` a `/propiedades` |
| `app/static/css/app.css` | **modificar** (solo maquetación) | Añadir `.propiedades`, `.propiedades__grid` (3/2/1 con los `@media` existentes), rework de `.card-propiedad` (imagen arriba) y estilos del marcador; solo `var(--…)`, sin tocar `:root` |
| `app/modules/propiedades/tests/test_propiedades.py` | **modificar** | Prueba pura de `_a_card` (formato, mapeo, `tiene_imagen`) e integración de `listar_para_cards` (se salta sin base) |
| `tests/test_smoke.py` | **modificar** | Render de `/propiedades`: N cards, contrato de contexto, estado vacío, imagen faltante y navegación del sidebar (enlace + activo) |
| `tests/conftest.py` | **modificar** | Fixture para inyectar cards conocidas en `/propiedades` sin base (override del presenter o de la sesión) |

**No se tocan**: `base.html` (la activación se pasa por contexto), `_navbar.html`,
el bloque `:root` de `app.css`, `frontend.instructions.md`, ni el dominio de datos
(modelos/migraciones).

## Secuencia de implementación por fases

### Fase 1 — Endpoint de lectura: presenter y DTO de vista

- **Precondición**: dominio propiedades (spec 004) aplicado; base con
  propiedades; preflight verde.
- **Tareas**: añadir `PropiedadCard` a `schemas.py`; añadir `_a_card` y
  `listar_para_cards` a `service.py` (reutilizan `listar_propiedades`/`listar`).
- **Pruebas**: unitaria pura de `_a_card` (precio `"$1,200/mes"`, área `"120 m²"`,
  mapeo estado→variante/etiqueta, `tiene_imagen` con imagen vacía); integración
  de `listar_para_cards` (con base, se salta sin ella).
- **Resultado verificable / criterio de salida**: `listar_para_cards` devuelve
  una `PropiedadCard` por propiedad real; `ruff` y `mypy --strict app/modules`
  limpios.

### Fase 2 — Ruta server-rendered + página + cards responsive

- **Precondición**: Fase 1 completa.
- **Tareas**: añadir `GET /propiedades` en `main.py`; crear `propiedades.html`
  (grid o estado vacío); reelaborar `_card_propiedad.html` (imagen arriba + info +
  badge + marcador/onerror); añadir CSS de `.propiedades__grid` (3/2/1) y rework
  de `.card-propiedad` (solo maquetación).
- **Pruebas**: render con cards inyectadas → N cards con los ocho datos; contrato
  de contexto; estado vacío (sin propiedades) → `200` con bloque vacío; imagen
  faltante (`tiene_imagen=False`) → marcador.
- **Resultado verificable**: `GET /propiedades` responde `200` y pinta una card
  por propiedad; la grilla usa los cortes 1024/640; `test_tokens_canonicos.py`
  sigue verde.

### Fase 3 — Navegación del sidebar

- **Precondición**: Fase 2 completa (la ruta existe).
- **Tareas**: en `_sidebar.html`, apuntar «Propiedades» a `/propiedades`; la ruta
  ya pasa `seccion_activa="propiedades"`.
- **Pruebas**: el enlace del sidebar tiene `href="/propiedades"`; al abrir la
  página, la entrada «Propiedades» está activa (`sidebar__enlace--activo`,
  `aria-current="page"`).
- **Resultado verificable**: desde cualquier página, «Propiedades» navega a la
  ruta real; en la página aparece marcada como activa.

### Fase 4 — Validación

- **Precondición**: fases 1–3 completas.
- **Tareas**: correr las cuatro puertas + la comprobación de tokens + verificación
  en vivo.
- **Resultado verificable**: ver «Validaciones finales».

## Estrategia de pruebas por fase

| Fase | Qué se prueba | Cómo |
|---|---|---|
| 1 | `_a_card` y `listar_para_cards` | Unit puro (sin base) del mapeo/formateo; integración del listado (se salta sin base) |
| 2 | Render de la página, estado vacío, imagen faltante | `httpx.AsyncClient` + `ASGITransport`, inyectando cards conocidas (sin base) |
| 3 | Navegación del sidebar | Aserción del `href` y del estado activo en el HTML de `/propiedades` |
| 4 | Regresión visual | `tests/test_tokens_canonicos.py` en verde (cero cambios de token) |

La verificación de los 3 breakpoints (SC-003) se confirma en vivo/estáticamente
sobre el CSS (los `@media` reutilizados); las pruebas automatizadas cubren
estructura (N cards, contrato, estado vacío, imagen, navegación).

## Riesgos, mitigaciones y criterios de salida

| Riesgo | Mitigación | Criterio de salida |
|---|---|---|
| El esqueleto viejo asume campos inexistentes (`renta_mensual`) | Reelaborarlo contra el contrato `PropiedadCard` explícito (D-003) | Render con datos reales sin `KeyError`/campos faltantes |
| Tocar un token al añadir CSS | Limitarse a clases de maquetación con `var(--…)`; no editar `:root` | `test_tokens_canonicos.py` en verde |
| Lógica de formateo/estado colándose en la plantilla | Presenter/DTO en Python (D-002/D-003) | La plantilla solo interpola strings |
| Imagen rota en el navegador | Doble red: marcador server-side + `onerror` (D-007) | Card con `tiene_imagen=False` muestra marcador |
| Página rompe sin propiedades | Bloque de estado vacío (D-009, FR-008) | `GET /propiedades` responde `200` con la base vacía |
| Sidebar sigue en `#` | Cambio localizado en `_sidebar.html` (D-008) | El enlace apunta a `/propiedades` y queda activo |

## Validaciones finales (implementación lista)

- [ ] `ruff check .` y `ruff format --check .` limpios.
- [ ] `mypy --strict app/modules` sin errores.
- [ ] `pytest` en verde: `_a_card`, `listar_para_cards`, render de `/propiedades`
      (N cards, contrato, estado vacío, imagen faltante) y navegación del sidebar.
- [ ] `tests/test_tokens_canonicos.py` en verde (cero cambios de token, SC-UI-001).
- [ ] `GET /propiedades` en vivo: una card por propiedad con los ocho datos;
      grilla 3/2/1 en los tres breakpoints; enlace del sidebar conectado y activo.
- [ ] Trazabilidad: SC-001..SC-006 y SC-UI-001/002 cubiertos por prueba o
      verificación.

## No Alcance (anti scope creep)

- **No** se crea endpoint HTTP JSON/API; la página resuelve en su render (D-001).
- **No** se añaden filtros, búsqueda, paginación ni ordenamiento configurable;
  se conserva el orden del repositorio (por título).
- **No** se crea dominio de rentas/pagos/inquilinos/contratos.
- **No** se añaden dependencias nuevas.
- **No** se rediseña navbar/sidebar/layout global más allá del enlace requerido.
- **No** se tocan tokens ni paleta (VTG); solo se añaden clases de maquetación.
- **No** se añaden acciones CRUD ni edición inline desde la card.
