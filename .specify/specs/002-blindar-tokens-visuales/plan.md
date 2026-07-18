# Plan de Implementación: Blindar los Tokens Visuales Canónicos

**Rama**: `002-blindar-tokens-visuales` | **Fecha**: 2026-07-17 | **Spec**: [spec.md](./spec.md)

**Entrada**: Especificación de feature en `.specify/specs/002-blindar-tokens-visuales/spec.md`

## Resumen

Convertir la regla de gobernanza del Principio VIII (ya en la constitución) en
una **salvaguarda ejecutable**: una comprobación automatizada que detecta
cualquier cambio no autorizado de los tokens visuales canónicos y bloquea su
integración, más la documentación del procedimiento de cambio legítimo.

El enfoque técnico está determinado por una idea central (ver
[research.md](./research.md), D-001): **el registro canónico no es un archivo
nuevo, sino el bloque `:root` que ya vive en `frontend.instructions.md`**. La
comprobación —una prueba de pytest que se suma a las puertas de la spec 001—
verifica que `app/static/css/app.css` reproduzca ese bloque con idénticos
valores para las cinco familias protegidas.

Un cabo suelto de la spec 001 se cierra aquí: `--color-text-inverse`, un token de
color que la 001 añadió a `app.css` pero no al catálogo de las instrucciones, se
**incorpora al catálogo** por el mismo procedimiento que esta spec establece
(D-005). La 002 se vuelve así autodemostrativa.

## Contexto Técnico

**Lenguaje/Versión**: Python 3.13 (heredado de la spec 001).

**Dependencias principales**: **ninguna nueva**. La comprobación parsea con `re`
de la librería estándar y corre sobre `pytest` ~=8.3.0, ya presente.

**Almacenamiento**: N/A. Esta spec no toca base de datos ni añade migraciones.

**Pruebas**: `pytest` con `asyncio_mode = "auto"` (heredado). La comprobación es
una prueba síncrona más en `tests/`.

**Calidad estática**: Ruff y mypy heredados. La nueva prueba pasa las mismas
puertas que el resto del código.

**Plataforma objetivo**: N/A (comprobación estática de archivos del repo).

**Tipo de proyecto**: gobernanza / tooling interno dentro del monolito.

**Objetivos de rendimiento**: la comprobación completa en **menos de 1 segundo**
(parsea dos archivos pequeños). No añade peso perceptible a la puerta `pytest`.

**Restricciones**: sin dependencias nuevas (Principio IV); comparación
determinista y sin falsos positivos por reordenar o comentar (FR-008, FR-009);
todo en español (Principio VI).

**Alcance/Escala**: 1 prueba nueva con su parser, 1 documento de procedimiento,
1 alta de token regularizada (`--color-text-inverse`), ~19 tokens canónicos bajo
vigilancia.

## Chequeo de Constitución

*PUERTA: debe pasar antes de la Fase 0. Reevaluado tras la Fase 1.*

Verificación contra la **constitución v1.2.0** (ocho principios).

| Principio | Veredicto | Sustento |
|---|---|---|
| **I. Solución única** | ✅ PASA | La comprobación vive en el mismo proyecto, en `tests/`. No crea servicios ni repos paralelos. |
| **II. Spec-Driven Development** | ✅ PASA | Todo rastrea a esta spec. El alta de `--color-text-inverse` se traza a una tarea, cumpliendo la regla que la propia spec instaura. |
| **III. Vertical Slice** | ✅ PASA | No añade código de negocio ni carpetas por capa. La comprobación es tooling transversal en `tests/`, no un módulo de dominio. |
| **IV. Stack obligatorio** | ✅ PASA | Cero dependencias nuevas: `re` (stdlib) + `pytest` existente. |
| **V. Calidad de dominio** | ✅ PASA (N/A) | No hay endpoints ni dominio en esta spec. |
| **VI. Idioma** | ✅ PASA | Toda la documentación producida, en español. |
| **VII. Async-First** | ✅ PASA (N/A) | La comprobación es cómputo puro sobre archivos, sin I/O de red ni base de datos; `def` síncrono es correcto aquí. |
| **VIII. Blindaje de Tokens Visuales** | ✅ PASA | Esta spec **implementa** el Principio VIII. Además lo cumple: su único cambio de token (`--color-text-inverse`) está descrito aquí, trazado a una tarea y actualiza la fuente operativa. |

**Nota sobre el Principio VIII**: es la primera spec que lo aplica a sí misma. El
alta de `--color-text-inverse` no es una violación, sino la demostración de que
el procedimiento funciona: un cambio de token autorizado, trazado y reflejado en
`frontend.instructions.md`.

**Resultado de la puerta**: **PASA los ocho principios, sin violaciones**. La
tabla de Seguimiento de Complejidad queda vacía.

**Reevaluación tras la Fase 1**: sin cambios. El diseño no introdujo
dependencias, capas ni entidades de dominio. Sigue pasando los ocho principios.

## Estructura del Proyecto

### Documentación (esta feature)

```text
.specify/specs/002-blindar-tokens-visuales/
├── spec.md
├── plan.md                 # Este archivo
├── research.md             # 7 decisiones técnicas (D-001 a D-007)
├── data-model.md           # Entidades: token, registro, veredicto
├── quickstart.md           # Cómo correr la comprobación y autorizar un cambio
├── contracts/
│   └── comprobacion-tokens.md   # Contrato de entrada/salida de la comprobación
├── checklists/
│   └── requirements.md
└── tasks.md                # Lo crea /speckit-tasks
```

### Código Fuente (raíz del repositorio)

```text
tests/
└── test_tokens_canonicos.py     # NUEVO: la comprobación de integridad + su parser

.github/instructions/
└── frontend.instructions.md     # MODIFICADO: incorpora --color-text-inverse al
                                 #   catálogo canónico (D-005) y alinea el
                                 #   procedimiento a 3 condiciones (D-007)

app/static/css/app.css           # SIN CAMBIOS de valores: ya está conforme una
                                 #   vez el catálogo incluye --color-text-inverse
```

**Decisión de estructura**: no se crean carpetas nuevas. La comprobación es una
prueba transversal en `tests/` raíz, siguiendo el precedente de las pruebas de
humo de la spec 001. El registro canónico no es un archivo nuevo: es el `:root`
de las instrucciones de frontend (D-001).

## Seguimiento de Complejidad

> Se llena **solo** si el Chequeo de Constitución tiene violaciones que justificar.

**No aplica.** El Chequeo de Constitución pasa los ocho principios sin
violaciones. No hay complejidad que justificar.

## Orden de Implementación

Derivado de las prioridades de la spec (P1 → P3). `/speckit-tasks` lo desarrolla
en tareas.

| # | Bloque | Entrega | Historia |
|---|---|---|---|
| 1 | **Regularizar el catálogo** | Incorporar `--color-text-inverse` al bloque `:root` de `frontend.instructions.md`; alinear el procedimiento a las 3 condiciones del Principio VIII (D-005, D-007) | Prerrequisito |
| 2 | **Parser y comprobación** | `tests/test_tokens_canonicos.py`: parsear ambos `:root`, comparar las 5 familias, reportar token + tipo de cambio + valores | US1 (P1) |
| 3 | **Cobertura de las tres operaciones** | Pruebas que verifican que la comprobación detecta modificación, baja y alta no registrada, y que NO da falso positivo por reordenar/comentar | US1 (P1) |
| 4 | **Procedimiento documentado** | `quickstart.md` con el camino de cambio autorizado; punteros desde la doc a las dos fuentes de autoridad | US2 (P2) |
| 5 | **Integración a las puertas** | Confirmar que la comprobación corre bajo `uv run pytest` y que un token alterado sin autorizar tumba la puerta | US3 (P3) |

**El bloque 1 es prerrequisito**: sin incorporar `--color-text-inverse` al
catálogo, la comprobación del bloque 2 fallaría desde el arranque (D-005).

## Riesgos

| Riesgo | Impacto | Mitigación |
|---|---|---|
| El bloque `:root` de las instrucciones y el de `app.css` divergen en formato (espacios, agrupación en una línea) | El parser podría no casar valores iguales | Normalizar (colapsar espacios, separar declaraciones agrupadas) antes de comparar; cubrir con prueba (D-006) |
| Un token de familia protegida se declara con notación distinta pero equivalente | La comprobación lo marca (falso positivo revisable) | Es intencional (D-004): se prefiere detectar de más. El procedimiento lo despeja en segundos |
| Doble gobernanza contradictoria (constitución 3 condiciones vs. instrucciones 4) | Confusión sobre qué procedimiento rige | Alinear en el bloque 1 (D-007); la constitución es la autoridad |
| `tests/` no está bajo `mypy --strict` (ámbito `app/modules/`) | El parser no se verifica por tipos | Aceptado, coherente con la 001. Tipar el parser igualmente para claridad |
