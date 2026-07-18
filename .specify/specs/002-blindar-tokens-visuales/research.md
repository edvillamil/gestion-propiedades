# Investigación — Fase 0: Blindar los Tokens Visuales

**Spec**: [spec.md](./spec.md) | **Plan**: [plan.md](./plan.md) | **Fecha**: 2026-07-17

Resuelve las incógnitas técnicas del blindaje. Cada decisión se verificó
inspeccionando los archivos reales, no por suposición.

---

## D-001: La fuente canónica es el `:root` de `frontend.instructions.md`

**Decisión**: el **registro canónico no es un archivo nuevo**. Es el bloque
`:root` que ya vive en la sección 4 de `.github/instructions/frontend.instructions.md`.
La comprobación extrae los tokens de ahí y verifica que `app/static/css/app.css`
los reproduce con idéntico valor.

**Rationale**: es la lectura literal de FR-002 y del Principio VIII —«la fuente
operativa y autoridad es frontend.instructions.md»—. Introducir un lockfile
aparte (un JSON de tokens) crearía un **tercer** lugar donde los valores pueden
divergir, y habría que blindar también su sincronía. Con el bloque `:root` de
las instrucciones como única referencia, la cadena es: instrucciones (autoridad)
→ app.css (materialización) → comprobación (que verifica que la segunda copia la
primera). Sin intermediarios.

**Alternativas consideradas**:

- **Lockfile dedicado** (`tokens.lock.json`): rechazada. Duplica los valores y
  desplaza la pregunta «¿quién manda?» al lockfile, contradiciendo que la
  autoridad sea las instrucciones.
- **Snapshot de `app.css`**: rechazada. Haría de `app.css` su propia referencia;
  un cambio no autorizado que actualizara el snapshot pasaría inadvertido.

---

## D-002: La comprobación es una prueba de pytest, no un gate nuevo

**Decisión**: la comprobación de integridad se implementa como una prueba en
`tests/test_tokens_canonicos.py`, que corre bajo el `uv run pytest` ya existente.

**Rationale**: FR-004 exige que sea una puerta de calidad más, y US3 que bloquee
la integración. pytest ya es una de las cuatro puertas de la spec 001 y ya
bloquea la integración si falla. Añadir la comprobación como prueba la incorpora
a esa puerta **sin un comando nuevo** y sin dependencias nuevas: el parseo usa
`re` de la librería estándar. Encaja en el Principio IV sin fricción.

**Ubicación en `tests/` raíz**: coherente con el precedente de la spec 001
(D-010): las pruebas transversales que no cubren un módulo de `app/modules/`
viven en `tests/` raíz. Esta comprobación es un invariante transversal del
proyecto, no dominio.

**Alternativas consideradas**:

- **Script suelto invocado como gate aparte** (`tools/check_tokens.py`):
  rechazada. Añade un comando de gate nuevo y una carpeta fuera de la estructura
  de la constitución, para algo que pytest ya orquesta.
- **Hook de git (pre-commit)**: rechazada. Un hook local es evadible con
  `--no-verify` y no protege la integración en CI. pytest como gate es la
  barrera objetiva que pide US3.

---

## D-003: Familias protegidas identificadas por prefijo

**Decisión**: un token está protegido si su nombre empieza por uno de estos
prefijos de las cinco familias:

| Familia | Prefijos |
|---|---|
| Color | `--color-` |
| Espaciado | `--space-` |
| Radio | `--radius-` |
| Sombra | `--shadow-` |
| Tipografía | `--font-`, `--font-size-`, `--line-height-` |

Quedan **fuera** los tokens de maquetación: `--ancho-sidebar`,
`--ancho-max-contenido`, `--alto-navbar` (verificados en el `:root` actual).

**Rationale**: FR-003 y el Principio VIII delimitan el catálogo a las cinco
familias y excluyen el layout. Clasificar por prefijo es determinista y no
requiere mantener una lista a mano: cualquier token nuevo de una familia
protegida entra automáticamente en el radar de la comprobación (habilita la
detección de altas, FR-007).

**Alternativas consideradas**:

- **Lista explícita de nombres protegidos**: rechazada. Habría que actualizarla
  a mano en cada alta, y un olvido dejaría un token sin blindar en silencio —
  justo lo que esta spec combate.

---

## D-004: Comparación por valor literal normalizado

**Decisión**: la comprobación compara los valores como **cadenas normalizadas**
(espacios colapsados, sin punto y coma final), no por equivalencia cromática o
métrica computada. `--color-accent: #2563eb` y `--color-accent: rgb(37,99,235)`
se consideran **distintos**.

**Rationale**: lo fija el supuesto de la spec —«en caso de duda, detectar de más
antes que dejar pasar un cambio real»—. Calcular equivalencia de color (hex ↔
rgb ↔ hsl) añade complejidad y superficie de error para cubrir un caso que en la
práctica es también un cambio que merece revisión: reescribir un color en otra
notación **sí** es un cambio del archivo, y pasar por el procedimiento no cuesta
nada. Un falso positivo aquí es revisable en segundos; un falso negativo deja
pasar justo lo que se blinda.

**Alternativas consideradas**:

- **Equivalencia cromática/métrica computada**: rechazada por lo anterior:
  complejidad desproporcionada para relajar una detección que conviene estricta.

---

## D-005: Resolución de `--color-text-inverse` (token huérfano)

**Decisión**: **incorporar `--color-text-inverse` al catálogo canónico** de
`frontend.instructions.md`, como parte de esta spec y trazado a una tarea de su
`tasks.md`.

**Contexto**: el `:root` de `app.css` contiene `--color-text-inverse: #ffffff`
—usado por los badges para texto sobre superficies de color— que **no** figura
en el bloque canónico de las instrucciones. Es un token de la familia color
(prefijo `--color-`), así que la comprobación lo detectaría como **alta no
registrada** (FR-007) y fallaría desde el primer día.

**Por qué incorporarlo y no excluirlo**: es un token de diseño legítimo y en
uso, no un accidente. Excluirlo con una lista de excepciones abriría un agujero
en el blindaje. Incorporarlo al catálogo es la aplicación correcta del propio
Principio VIII: un alta de token descrita en una spec (esta), trazada a una tarea
y reflejada en la fuente operativa. **La spec 002 se vuelve así autodemostrativa**:
usa el procedimiento que establece para regularizar el único token fuera de
norma que dejó la 001.

**Alternativas consideradas**:

- **Lista de exclusiones**: rechazada. Un token de color que la comprobación
  ignora es un token sin blindar; contradice el objetivo.
- **Eliminar `--color-text-inverse` y hardcodear `#ffffff` en el badge**:
  rechazada. Reintroduce el hardcodeo que FR-014 de la spec 001 prohibió.

---

## D-006: Estrategia de parseo

**Decisión**: extraer los pares `--nombre: valor;` de los bloques `:root`
mediante expresión regular, construir un diccionario por archivo y compararlos.
El parseo ignora orden de declaración y comentarios.

**Rationale**: satisface FR-008 (determinismo: un diccionario es
orden-independiente) y FR-009 (sin falsos positivos por reordenar o comentar).
No hace falta un parser CSS completo: los bloques `:root` del proyecto son
planos, sin anidamiento ni `@media`. `re` de la stdlib basta.

**Detección de las tres operaciones** (FR-005, FR-006, FR-007):

| Operación | Cómo se detecta |
|---|---|
| Modificación | Token presente en ambos, valores distintos |
| Eliminación / renombrado | Token canónico ausente en `app.css` |
| Alta no registrada | Token de familia protegida en `app.css`, ausente del canónico |

---

## D-007: Discrepancia menor entre la constitución y las instrucciones (hallazgo)

**Hallazgo, no decisión.** La edición manual de `frontend.instructions.md`
introdujo un procedimiento de **cuatro** puntos para cambiar un token, que
incluye «actualización explícita de `.specify/memory/constitution.md`». El
Principio VIII de la constitución fija **tres** condiciones y **no** exige
enmendar la constitución por cada cambio de valor.

**Por qué importa**: exigir una enmienda constitucional (con bump de versión)
para, por ejemplo, ajustar un color, es desproporcionado —las enmiendas son para
gobernanza, no para valores— y las dos fuentes de gobernanza quedarían
contradiciéndose. **Recomendación**: alinear el texto de las instrucciones con
las tres condiciones del Principio VIII. Queda fuera del alcance de código de
esta spec; se señala para que se resuelva en documentación, idealmente en la
misma tarea que incorpora `--color-text-inverse`.
