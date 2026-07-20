# Plan de Implementación: Rediseñar la Home Principal

**Rama**: `003-redisenar-home` | **Fecha**: 2026-07-18 | **Spec**: [spec.md](./spec.md)

**Entrada**: Especificación de feature en `.specify/specs/003-redisenar-home/spec.md`

## Resumen

Rediseñar la Home (`GET /`) como una portada de cuatro bloques jerarquizados
—cabecera de bienvenida, métricas, accesos rápidos y actividad reciente—
**consumiendo el sistema de diseño canónico sin tocarlo**. Es una prueba de
fuego del andamiaje de las specs 001–002: una evolución visual sustancial que
debe pasar el guardarraíl de tokens (spec 002) sin romperlo.

Las cinco clarificaciones dejaron el trabajo determinado: **cero tokens
nuevos**, **cero iconos nuevos**, la plantilla se renombra a `index.html`, se
crea **un** componente (`_actividad_reciente.html`) y la cabecera va inline. El
plan, por tanto, es de composición y verificación, no de decisiones abiertas.

## Contexto Técnico

**Lenguaje/Versión**: Python 3.13 (heredado). Sin cambios de backend salvo el
renombrado de plantilla y los datos de ejemplo de la actividad.

**Dependencias principales**: **ninguna nueva**. Jinja2 + HTMX + CSS propio, ya
presentes.

**Almacenamiento**: N/A. La Home no consulta base de datos (FR-003).

**Pruebas**: `pytest` con `httpx.AsyncClient` + `ASGITransport` (heredado). Se
amplían las pruebas de humo de la Home para cubrir los 4 bloques y los dos
estados de la actividad.

**Calidad estática**: Ruff, mypy y —clave para esta spec— la comprobación de
tokens de la spec 002 (`tests/test_tokens_canonicos.py`), que debe seguir en
verde.

**Plataforma objetivo**: aplicación web renderizada en servidor.

**Tipo de proyecto**: rediseño de presentación dentro del monolito.

**Objetivos de rendimiento**: Home utilizable en <2s (SC-005); sin peticiones
externas (SC-004).

**Restricciones**: cero tokens y cero iconos nuevos (VTG); solo tokens de
`:root` en el CSS (FR-006, FR-008); responsive 1024/640 sin desbordamiento
(FR-010); accesibilidad con un único `h1` y elementos semánticos (FR-011); todo
en español (Principio VI).

**Alcance/Escala**: 1 plantilla renombrada y rediseñada, 1 componente nuevo, 2
componentes reutilizados, reglas CSS en `app.css`, datos de ejemplo de
actividad, pruebas de humo ampliadas. Cero cambios en el catálogo de tokens.

## Chequeo de Constitución

*PUERTA: debe pasar antes de la Fase 0. Reevaluado tras la Fase 1.*

Verificación contra la **constitución v1.2.0** (ocho principios).

| Principio | Veredicto | Sustento |
|---|---|---|
| **I. Solución única** | ✅ PASA | Rediseño dentro del mismo proyecto y layout. No crea servicios ni repos paralelos. |
| **II. Spec-Driven Development** | ✅ PASA | Todo rastrea a esta spec. El renombrado, el componente y los datos se trazan a tareas. |
| **III. Vertical Slice** | ✅ PASA | No añade código de negocio ni carpetas por capa. El componente nuevo es presentación transversal, no un módulo. |
| **IV. Stack obligatorio** | ✅ PASA | Cero dependencias nuevas. Jinja2 + HTMX + CSS propio. Iconos solo del conjunto vendoreado (cero altas). |
| **V. Calidad de dominio** | ✅ PASA (N/A) | Sin dominio ni endpoints nuevos; `GET /` no consulta base de datos. |
| **VI. Idioma** | ✅ PASA | Toda la documentación y los comentarios, en español. |
| **VII. Async-First** | ✅ PASA | El endpoint `GET /` sigue `async`; el render es cómputo puro sin I/O. |
| **VIII. Blindaje de Tokens Visuales** | ✅ PASA | **Cero altas de token** (VTG). La comprobación de la spec 002 verifica objetivamente que no se toca el catálogo. |

**Nota sobre el Principio VIII**: esta spec es la primera que **consume** el
sistema de diseño bajo el blindaje sin modificarlo. La VTG está cerrada en cero
altas y la prueba de tokens de la 002 es el gate que lo garantiza. No es una
excepción: es el caso de uso normal que el blindaje debe permitir sin fricción.

**Resultado de la puerta**: **PASA los ocho principios, sin violaciones**. La
tabla de Seguimiento de Complejidad queda vacía.

**Reevaluación tras la Fase 1**: sin cambios. El diseño no introdujo tokens,
iconos, dependencias ni capas. Sigue pasando los ocho principios.

## Estructura del Proyecto

### Documentación (esta feature)

```text
.specify/specs/003-redisenar-home/
├── spec.md
├── plan.md                 # Este archivo
├── research.md             # 6 decisiones técnicas (D-001 a D-006)
├── data-model.md           # Entidades de presentación (bloque, actividad)
├── quickstart.md           # Cómo ver y verificar la Home rediseñada
├── contracts/
│   └── home.md             # Contrato de GET / (bloques, estados, a11y, responsive)
├── checklists/
│   └── requirements.md
└── tasks.md                # Lo crea /speckit-tasks
```

### Código Fuente (raíz del repositorio)

```text
app/
├── main.py                              # MODIFICADO: renombra dashboard.html -> index.html
│                                        #   en GET /; añade ACTIVIDAD_DEMO
├── templates/
│   ├── index.html                       # RENOMBRADO desde dashboard.html + rediseño
│   │                                    #   (4 bloques; cabecera inline)
│   └── components/
│       ├── _actividad_reciente.html     # NUEVO: bloque de actividad (2 estados)
│       ├── _tarjeta_metrica.html        # reutilizado, sin cambios
│       └── _accesos_rapidos.html        # reutilizado, sin cambios
└── static/css/
    └── app.css                          # MODIFICADO: reglas de los bloques de la Home
                                         #   (secciones 4/5), solo tokens de :root

tests/
└── test_smoke.py                        # AMPLIADO: 4 bloques + 2 estados de actividad

# NO SE TOCAN (verificación objetiva de la VTG):
#   .github/instructions/frontend.instructions.md  (catálogo de tokens)
#   app/static/icons/                              (conjunto de iconos)
```

**Decisión de estructura**: no se crean carpetas nuevas. Un solo componente
nuevo en `components/` (la actividad reciente), la cabecera inline en
`index.html`, y reglas CSS en las secciones existentes de `app.css`. El
renombrado conserva el historial (`git mv`).

## Seguimiento de Complejidad

> Se llena **solo** si el Chequeo de Constitución tiene violaciones que justificar.

**No aplica.** El Chequeo de Constitución pasa los ocho principios sin
violaciones. No hay complejidad que justificar.

## Orden de Implementación

Derivado de las prioridades de la spec (P1 → P3). `/speckit-tasks` lo desarrolla
en tareas.

| # | Bloque | Entrega | Historia |
|---|---|---|---|
| 1 | **Renombrado y datos** | `git mv dashboard.html index.html`; actualizar `GET /` en `main.py`; añadir `ACTIVIDAD_DEMO` (filas de ejemplo) | Prerrequisito |
| 2 | **Componente de actividad** | `_actividad_reciente.html` con sus dos estados (lista y vacío), solo tokens e iconos existentes | US1 (P1) |
| 3 | **Rediseño de la Home** | `index.html`: cabecera inline + los 4 bloques en orden, extendiendo `base.html` | US1 (P1) 🎯 MVP |
| 4 | **Estilos de la Home** | Reglas en `app.css` (secciones 4/5) para los bloques, consumiendo solo tokens `:root` | US1 (P1) |
| 5 | **Responsive** | Rejillas de métricas/accesos a una columna <640px; layout sin desbordamiento en 360–2560px | US2 (P2) |
| 6 | **Accesibilidad** | Único `h1`, jerarquía de encabezados, foco visible, elementos semánticos, atributos de asistencia | US3 (P3) |
| 7 | **Pruebas y cierre** | Ampliar humo (4 bloques + 2 estados); las 4 puertas + comprobación de tokens en verde | US1–US3 |

## Riesgos

| Riesgo | Impacto | Mitigación |
|---|---|---|
| El rediseño introduce un color/sombra hardcodeado sin querer | Rompe FR-006 y, si se «tokeniza» mal, la VTG | La comprobación de tokens de la spec 002 lo atrapa; verificar en el bloque 7 |
| El renombrado rompe la prueba de humo de la spec 001 | `test_smoke.py` falla | La prueba verifica contenido (sidebar, 3 tarjetas), no el nombre del archivo; se mantiene al conservar esos marcadores (D-001) |
| La jerarquía «se ve» pero no es verificable | SC-001/SC-006 sin evidencia | Verificar por marcadores en el HTML (4 bloques, un solo `h1`) y por navegador en los 4 anchos (bloque 5) |
| Un icono de actividad no está en el conjunto | Alta de icono no prevista | Verificado en research (D-002): `users`, `wallet`, `file-text`, `info` ya están. Si surgiera otro, se detiene y se traza (Principio IV) |
