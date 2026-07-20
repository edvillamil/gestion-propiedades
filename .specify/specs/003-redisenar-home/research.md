# Investigación — Fase 0: Rediseñar la Home

**Spec**: [spec.md](./spec.md) | **Plan**: [plan.md](./plan.md) | **Fecha**: 2026-07-18

Las cinco preguntas de `/speckit-clarify` dejaron el alcance cerrado, así que
esta fase tiene pocas incógnitas: sobre todo, cómo materializar el rediseño sin
tocar tokens, iconos ni el guardarraíl de la spec 002. Cada decisión se verificó
contra los archivos reales.

---

## D-001: Renombrado de `dashboard.html` a `index.html`

**Decisión**: renombrar `app/templates/dashboard.html` a
`app/templates/index.html` y actualizar la referencia en `app/main.py`
(`plantillas.TemplateResponse(request, "index.html", ...)`).

**Rationale**: lo fija la clarificación (FR-001a). Verificado: `GET /` hoy
renderiza `dashboard.html` (línea 254 de `main.py`); es la única referencia al
nombre, así que el renombrado es de bajo riesgo. El endpoint, su nombre de
función y su comportamiento no cambian.

**Nota de higiene**: es un `git mv` conceptual —renombrar, no crear un archivo
nuevo y borrar el otro— para conservar el historial. La prueba de humo del
tablero (spec 001, `test_smoke.py`) verifica el contenido de `GET /`, no el
nombre del archivo, así que sigue siendo válida siempre que los marcadores que
comprueba (sidebar, 3 tarjetas) permanezcan.

**Alternativas consideradas**:

- **Mantener `dashboard.html`**: rechazada en clarificación a favor de alinear
  el nombre con el brief.

---

## D-002: Cero tokens, cero iconos nuevos — el guardarraíl de la 002 como red

**Decisión**: el rediseño es **puramente compositivo**. No añade ni cambia
tokens (VTG cerrada en cero altas) ni iconos (solo los 13 vendoreados). No se
toca `frontend.instructions.md` ni `app/static/icons/`.

**Rationale**: lo fijan las clarificaciones. La consecuencia técnica es
importante y favorable: la prueba `tests/test_tokens_canonicos.py` de la spec
002 actúa como **verificación objetiva** de la VTG. Si el rediseño colara un
color hardcodeado convertido en token, o un token nuevo sin registrar, esa
prueba falla. No hay que inventar una verificación nueva: la 002 ya la provee.

**Comprobación de suficiencia del conjunto de iconos**: los eventos de actividad
mapean a iconos ya presentes —inquilino → `users`, pago → `wallet`, contrato →
`file-text`— y el estado vacío usa `info`. Los cuatro están en el conjunto de 13
(verificado en `app/static/icons/`). Cero altas de icono.

**Alternativas consideradas**:

- **Escribir una verificación de tokens específica para la Home**: rechazada. La
  prueba de la 002 ya cubre todo `app.css`; duplicarla sería redundante.

---

## D-003: Estructura de plantillas del rediseño

**Decisión**: un componente nuevo y la cabecera inline, según la clarificación:

| Bloque | Dónde vive | Origen |
|---|---|---|
| Cabecera de bienvenida | **inline** en `index.html` | nuevo, específico de la Home |
| Métricas (3 tarjetas) | `components/_tarjeta_metrica.html` | **reutilizado** |
| Accesos rápidos | `components/_accesos_rapidos.html` | **reutilizado** |
| Actividad reciente | `components/_actividad_reciente.html` | **nuevo, único componente** |

**Rationale**: la actividad reciente es un patrón reutilizable (puede reaparecer
en vistas futuras), así que merece componente; la cabecera es única de la Home,
así que inline evita un componente de un solo uso. Es coherente con el Principio
III (extraer solo cuando hay reutilización real o previsible) y con cómo la spec
001 organizó los componentes.

**Alternativas consideradas**:

- **Todo inline**: rechazada en clarificación; la actividad reutilizable merece
  componente.
- **Dos componentes (cabecera + actividad)**: rechazada en clarificación; la
  cabecera de un solo uso no justifica un componente.

---

## D-004: Datos de ejemplo y los dos estados de la actividad

**Decisión**: extender `main.py` con los datos de ejemplo de la actividad, como
constantes fijas junto a `METRICAS_DEMO`. El endpoint pasa la lista de actividad
al contexto de la plantilla. El componente `_actividad_reciente.html` renderiza:

- **estado normal**: si la lista tiene filas, las muestra (icono + texto + marca
  de tiempo relativa);
- **estado vacío**: si la lista viene vacía, muestra icono `info` + mensaje + CTA.

**Filas de ejemplo propuestas** (3, del conjunto de iconos existente):

| Icono | Texto | Marca de tiempo |
|---|---|---|
| `users` | Nuevo inquilino registrado | hace 2 horas |
| `wallet` | Pago mensual recibido | ayer |
| `file-text` | Contrato firmado | hace 3 días |

**Rationale**: la clarificación pide **ambos** estados implementados y
verificables (FR-003a). Tener los datos como constante en `main.py` sigue el
patrón de `METRICAS_DEMO` de la spec 001 y mantiene la plantilla sin lógica. La
marca de tiempo es texto fijo («hace 2 horas»), no un cálculo: no hay dominio ni
fechas reales que formatear en esta spec.

**Cómo se prueban los dos estados**: la prueba de humo pasa una lista con filas
(estado normal) y una lista vacía (estado vacío) al renderizado del componente,
y verifica los marcadores de cada uno. No requiere base de datos (patrón de la
spec 001, D-010).

**Alternativas consideradas**:

- **Marca de tiempo calculada desde una fecha real**: rechazada. Introduciría
  manejo de fechas y zona horaria sin dominio que lo respalde; fuera de alcance.

---

## D-005: Jerarquía visual con solo tokens existentes

**Decisión**: la jerarquía (FR-001, SC-001) se logra con **composición y tokens
existentes**, sin valores nuevos:

- La cabecera usa `h1` (28px, ya en la sección tipografía de `app.css`) y un
  subtítulo en `--color-text-muted`.
- Los bloques se separan con la escala de espaciado existente
  (`--space-8`/`--space-12` entre bloques, como ya hace `.panel`).
- Las tarjetas y accesos conservan sus sombras y radios canónicos.
- La actividad reciente usa `--color-surface`, `--color-border` y
  `--radius-lg`, en línea con las tarjetas.

**Rationale**: demuestra la tesis de la spec —evolución visual sustancial sin
tocar el sistema de diseño—. Todos los recursos visuales que la jerarquía
necesita ya existen en el catálogo; el trabajo es de composición, no de tokens.

**Alternativas consideradas**:

- **Un token `--shadow-xl` o `--color-accent-suave` para el bloque destacado**:
  rechazada por la clarificación (cero altas). La jerarquía se consigue con
  tamaño, peso y espaciado, no con sombras o colores nuevos.

---

## D-006: `prefers-reduced-motion` y transiciones

**Decisión**: el rediseño **no introduce transiciones nuevas**. La única
transición del proyecto (deslizamiento de la sidebar, spec 001) ya existe. Si se
añadiera algún efecto de realce, iría envuelto en
`@media (prefers-reduced-motion: no-preference)`.

**Rationale**: el caso límite de la spec pide respetar la preferencia de
movimiento reducido. La forma más simple de cumplirlo es no añadir movimiento;
si más adelante se quisiera, la media query es la vía. Evita trabajo y riesgo de
accesibilidad por una animación que nadie pidió.

**Alternativas consideradas**:

- **Añadir animaciones de entrada a los bloques**: rechazada. Añade complejidad
  y riesgo de accesibilidad sin valor claro para una portada.
