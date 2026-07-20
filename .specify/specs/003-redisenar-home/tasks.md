---
description: "Lista de tareas para la implementación de 003-redisenar-home"
---

# Tareas: Rediseñar la Home Principal

**Entrada**: Documentos de diseño en `.specify/specs/003-redisenar-home/`

**Prerrequisitos**: [plan.md](./plan.md), [spec.md](./spec.md), [research.md](./research.md), [data-model.md](./data-model.md), [contracts/](./contracts/)

**Pruebas**: **SÍ se incluyen.** Se amplían las pruebas de humo de la Home (spec 001) para cubrir los 4 bloques y los dos estados de la actividad, y se conserva en verde la comprobación de tokens (spec 002).

**Organización**: por los **7 bloques del Orden de Implementación** de `plan.md`. Cada bloque traza a una historia de usuario, salvo el bloque 1, que es prerrequisito transversal.

## Formato: `[ID] [P?] [Historia] Descripción`

- **[P]**: puede ejecutarse en paralelo — archivo distinto, sin dependencias pendientes
- **[Historia]**: a qué historia de usuario pertenece (US1–US3). El bloque 1 no lleva etiqueta
- Cada tarea incluye la ruta exacta del archivo

## Convención de rutas

Monolito modular único (Principio I): plantillas en `app/templates/`, componentes en `app/templates/components/`, estilos en `app/static/css/app.css`, pruebas en `tests/`. No se crean carpetas nuevas.

## Gobernanza visual (recordatorio transversal)

**Cero altas de token, cero iconos nuevos** (VTG cerrada). Ninguna tarea toca `.github/instructions/frontend.instructions.md` ni `app/static/icons/`. Todo valor visual se consume desde los tokens de `:root`. La comprobación `tests/test_tokens_canonicos.py` (spec 002) es el guardarraíl que lo verifica en el bloque 7.

---

## Fase 1: Renombrado y datos (prerrequisito)

**Propósito**: dejar la plantilla renombrada y los datos de ejemplo listos antes de rediseñar.

**⚠️ PRERREQUISITO**: los bloques 2–7 trabajan sobre `index.html` y `ACTIVIDAD_DEMO`.

- [X] T1.1 Renombrar `app/templates/dashboard.html` a `app/templates/index.html` con `git mv` (conservar historial). Sin cambios de contenido todavía (FR-001a, D-001)
- [X] T1.2 Actualizar `app/main.py`: la ruta `GET /` DEBE referenciar `"index.html"` en `plantillas.TemplateResponse(...)` en lugar de `"dashboard.html"` (FR-001a)
- [X] T1.3 Añadir en `app/main.py` la constante `ACTIVIDAD_DEMO` junto a `METRICAS_DEMO`, con **3 filas** de ejemplo según `data-model.md`: `users`/«Nuevo inquilino registrado»/«hace 2 horas», `wallet`/«Pago mensual recibido»/«ayer», `file-text`/«Contrato firmado»/«hace 3 días`. Pasar la lista al contexto de la plantilla en `GET /` (FR-003, FR-003a, D-004)
- [X] T1.4 Verificar que la app sigue arrancando y `GET /` responde `200`: `uv run pytest tests/test_smoke.py` sigue en verde tras el renombrado (FR-001b, D-001)

**Punto de control**: `GET /` sirve `index.html`, `ACTIVIDAD_DEMO` disponible, pruebas de humo de la 001 en verde.

---

## Fase 2: Componente de actividad reciente (US1 — P1)

**Objetivo**: el único componente nuevo, con sus dos estados.

**Prueba independiente**: renderizar el componente con una lista de filas y con una lista vacía, y ver cada estado.

- [X] T2.1 [US1] Crear `app/templates/components/_actividad_reciente.html` que reciba por contexto una colección `actividad`. Si tiene filas, renderiza la **lista** (por fila: icono vía la macro `icon()`, texto y marca de tiempo relativa). Si viene vacía, renderiza el **estado vacío**: icono `info` + mensaje + una llamada a la acción (`<a>`). Consumir **solo tokens** de `:root`; iconos **solo** del conjunto vendoreado (`users`, `wallet`, `file-text`, `info`) (FR-003a, FR-004a, FR-006, FR-007, D-003)
- [X] T2.2 [US1] Verificar el render aislado del componente en ambos estados (con 3 filas y con lista vacía), confirmando que aparece el marcador de cada estado y que los SVG se incrustan inline (FR-003a)

**Punto de control**: el componente renderiza sus dos estados sin tokens ni iconos nuevos.

---

## Fase 3: Rediseño de la Home (US1 — P1) 🎯 MVP

**Objetivo**: la portada de cuatro bloques jerarquizados.

**Prueba independiente**: abrir `GET /` y ver los cuatro bloques en orden. Ver [contracts/home.md](./contracts/home.md).

- [X] T3.1 [US1] Rediseñar `app/templates/index.html` extendiendo `base.html`, con los **cuatro bloques en orden**: (1) cabecera de bienvenida **inline** (`h1` + subtítulo), (2) métricas (3 × `_tarjeta_metrica.html`), (3) accesos rápidos (`_accesos_rapidos.html`), (4) actividad reciente (`_actividad_reciente.html`, pasando `actividad=ACTIVIDAD_DEMO`). Extender `base.html` **sin alterar su contrato** (sidebar + contenido + zona flash): la Home no modifica el layout base (FR-001, FR-002, FR-004, FR-005)
- [X] T3.2 [US1] Garantizar que el rediseño **preserva los marcadores de las pruebas de humo**: la sidebar (de `base.html`) sigue presente y hay **exactamente tres** `tarjeta-metrica__valor` (FR-001b)
- [X] T3.3 [US1] Verificar en vivo que `GET /` renderiza los 4 bloques en orden y que la página no depende de la base de datos (renderiza con la DB caída), coherente con la spec 001 (FR-001, FR-003, contrato regla 2)

**Punto de control**: US1 mínima entregada. La Home rediseñada se ve y se sirve. **Es el MVP.**

---

## Fase 4: Estilos de la Home (US1 — P1)

**Objetivo**: la jerarquía visual, solo con tokens existentes.

**Prueba independiente**: inspeccionar que ningún valor visual está hardcodeado.

- [X] T4.1 [US1] Añadir en `app/static/css/app.css` las reglas de los bloques de la Home en las secciones que correspondan de su organización de 7 secciones (layout en la 4, componentes en la 5). Consumir **únicamente** tokens de `:root`: espaciado entre bloques con la escala `--space-*`, superficies con `--color-surface`/`--color-border`, radios con `--radius-*`, sombras con `--shadow-*` (FR-006, FR-008, D-005)
- [X] T4.2 [US1] Estilar el componente de actividad reciente (lista y estado vacío) en la sección 5 de `app.css`, coherente con las tarjetas (superficie, borde, `--radius-lg`), consumiendo solo tokens (FR-006, FR-008)
- [X] T4.3 [US1] Lograr la jerarquía visual (cabecera/`h1` destacada sobre el resto) con **tamaño, peso y espaciado** de tokens existentes, sin introducir sombras ni colores nuevos (FR-001, SC-001, D-005)
- [X] T4.4 [US1] Verificar que no hay ningún valor visual hardcodeado en `index.html`, `_actividad_reciente.html` ni las reglas nuevas de `app.css`: cero colores hex, cero px sueltos donde debería haber token (SC-002, FR-006)

**Punto de control**: la Home se ve jerarquizada y todos sus valores vienen de tokens.

---

## Fase 5: Responsive (US2 — P2)

**Objetivo**: la portada se adapta a todo ancho, sin desbordamiento.

**Prueba independiente**: reducir el ancho por los cortes del proyecto y verificar el reflujo.

- [X] T5.1 [US2] Asegurar en `app/static/css/app.css` (sección 7) que las rejillas de los bloques nuevos (métricas ya heredan de la 001; actividad y cualquier grid nuevo) reflujan: a una columna por debajo de **640px**, y la navegación lateral colapsa por debajo de **1024px** (heredado de la 001). Reutilizar los cortes existentes, sin inventar nuevos (FR-010, D-005)
- [X] T5.2 [US2] Verificar en navegador los **cuatro tramos** de SC-003 —360px, 640px, 1024px, 1920px— que no hay desbordamiento horizontal ni elementos cortados, y que los bloques quedan en una columna a 360px (FR-010, SC-003)

**Punto de control**: US2 completa. La Home funciona de 360px a 2560px sin desbordamiento.

---

## Fase 6: Accesibilidad (US3 — P3)

**Objetivo**: navegable con teclado y lector de pantalla.

**Prueba independiente**: recorrer con teclado y revisar la estructura de encabezados.

- [X] T6.1 [US3] Garantizar en `app/templates/index.html` un **único `h1`** (la cabecera de bienvenida) y encabezados jerárquicos coherentes en los bloques (`h2`/`h3` sin saltos de nivel) (FR-011, SC-006)
- [X] T6.2 [US3] Asegurar que todas las acciones de la Home (accesos, CTA del estado vacío) son `<button>` o `<a>` con etiqueta accesible; **cero** elementos no semánticos con manejador de clic. Foco visible heredado del reset de `app.css` (FR-011, SC-006)
- [X] T6.3 [US3] Añadir los atributos de asistencia donde apliquen (p. ej. `aria-label` en secciones, `aria-hidden` en iconos decorativos vía la macro) y verificar contraste suficiente de los textos sobre sus superficies (FR-011)
- [X] T6.4 [US3] Verificar en navegador: recorrido con teclado con foco visible en orden natural, y estructura de encabezados con un solo `h1` (SC-006, FR-011)

**Punto de control**: US3 completa. La Home es accesible por teclado y lector de pantalla.

---

## Fase 7: Pruebas y cierre (US1–US3)

**Objetivo**: dejar las pruebas ampliadas y las puertas —incluida la de tokens— en verde.

**Prueba independiente**: ejecutar la suite y las cuatro puertas.

- [X] T7.1 [US1] Ampliar `tests/test_smoke.py`: actualizar/añadir la prueba de la Home para verificar los **cuatro bloques** en el HTML (marcadores de cabecera, 3 métricas, accesos y actividad) y el **único `h1`**, sin base de datos (patrón de la 001) (SC-001, SC-006, contrato)
- [X] T7.2 [US1] Añadir a `tests/test_smoke.py` la cobertura de los **dos estados** de la actividad: renderizar con `ACTIVIDAD_DEMO` (muestra las filas) y con lista vacía (muestra el marcador de estado vacío) (FR-003a, contrato)
- [X] T7.3 Ejecutar la **comprobación de tokens** `uv run pytest tests/test_tokens_canonicos.py` y confirmar que sigue **en verde**: cero altas, cero cambios en el catálogo. Es la verificación objetiva de que no se modificó ni añadió ningún token (FR-UI-001, FR-UI-002, FR-012, SC-007)
- [X] T7.4 Ejecutar las **cuatro puertas** completas —`ruff check`, `ruff format --check`, `mypy --strict app/modules/`, `pytest`— y confirmar que todas pasan. Verificar de paso: **cero peticiones externas** en la carga de la Home (FR-009, SC-004), tiempo de carga <2s (SC-005), y que toda la documentación de esta spec está **en español** (FR-013, SC-008)

**Punto de control**: US1–US3 cerradas. Home rediseñada, puertas en verde, tokens intactos.

---

## Cobertura

Los 19 requisitos funcionales tienen al menos una tarea. Los 8 criterios de éxito se verifican: SC-001 (T3.1/T7.1), SC-002 (T4.4), SC-003 (T5.2), SC-004 (T7.4), SC-005 (T7.4), SC-006 (T6.1/T6.4/T7.1), SC-007 (T7.3), SC-008 (T7.4).

## Dependencias y Orden de Ejecución

### Dependencias entre fases

- **Fase 1 (Renombrado y datos)**: sin dependencias. **Bloquea todo**: los demás bloques trabajan sobre `index.html` y `ACTIVIDAD_DEMO`
- **Fase 2 (Componente)**: depende de la Fase 1 (necesita `ACTIVIDAD_DEMO` para probar)
- **Fase 3 (Rediseño)**: depende de las fases 1 y 2 (incluye el componente) → MVP de US1
- **Fase 4 (Estilos)**: depende de la Fase 3 (necesita el marcado que estilar)
- **Fase 5 (Responsive)**: depende de la Fase 4 (ajusta el layout ya estilado) → US2
- **Fase 6 (Accesibilidad)**: depende de la Fase 3 (anota la estructura existente) → US3
- **Fase 7 (Pruebas y cierre)**: depende de todo lo anterior → cierra US1–US3

### Dependencias entre historias

- **US1 (P1)**: fases 2, 3, 4 (+ pruebas en 7). Es el MVP: la Home rediseñada
- **US2 (P2)**: fase 5. Depende de que los bloques existan y estén estilados
- **US3 (P3)**: fase 6. Depende de que la estructura exista para anotarla

### Oportunidades de paralelismo

- Dentro de la Fase 1, T1.3 (datos) es independiente del par T1.1→T1.2 (renombrado), aunque ambos tocan `main.py`, así que van en serie por archivo
- Las fases 5 (responsive) y 6 (accesibilidad) **pueden avanzar en paralelo** tras la Fase 4: tocan aspectos distintos (CSS de media queries vs. atributos y encabezados del HTML)

### Ejemplo de paralelismo tras la Fase 4

```bash
# Responsive y accesibilidad son independientes entre si:
Tarea: "Reflujo de rejillas en app.css (seccion 7)"        # Fase 5
Tarea: "Un solo h1 y elementos semanticos en index.html"   # Fase 6
```

---

## Estrategia de Implementación

### MVP primero (US1)

1. Fase 1 — renombrado y datos (**crítica, bloquea todo**)
2. Fases 2–4 — componente, rediseño y estilos
3. **PARAR Y VALIDAR**: `GET /` muestra los 4 bloques, sin valores hardcodeados
4. La Home ya es una portada, aunque falte pulir responsive y a11y

### Entrega incremental

1. Fase 1 → base renombrada
2. Fases 2–4 → **US1: Home rediseñada (MVP)**
3. Fase 5 → US2: responsive
4. Fase 6 → US3: accesibilidad
5. Fase 7 → cierre con puertas y tokens en verde

### Riesgo que puede detener la ejecución

| Riesgo | Fase | Qué hacer |
|---|---|---|
| Se cuela un valor visual hardcodeado | T4.4 / T7.3 | La comprobación de tokens de la 002 lo atrapa; sustituir por token de `:root` |
| El rediseño rompe la prueba de humo de la 001 | T3.2 / T1.4 | Preservar `class="sidebar"` y 3 `tarjeta-metrica__valor` (FR-001b) |
| Aparece la necesidad de un token o icono nuevo | cualquiera | **Detenerse** y abrir el procedimiento del Principio VIII / IV (trazar a tarea); no añadir «sobre la marcha» |

---

## Notas

- Tareas `[P]` = archivos o aspectos independientes, sin dependencias pendientes
- La etiqueta `[Historia]` traza cada tarea a su historia de usuario
- Marcar cada tarea completada como `[X]`, según exige la constitución
- Numeración `T<fase>.<orden>` según lo pedido, reflejando los 7 bloques de `plan.md`
- **Cero altas de token y de icono**: es el corazón de la spec. La comprobación de la 002 (T7.3) lo verifica objetivamente
