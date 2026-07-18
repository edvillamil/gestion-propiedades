---
description: "Lista de tareas para la implementación de 002-blindar-tokens-visuales"
---

# Tareas: Blindar los Tokens Visuales Canónicos

**Entrada**: Documentos de diseño en `.specify/specs/002-blindar-tokens-visuales/`

**Prerrequisitos**: [plan.md](./plan.md), [spec.md](./spec.md), [research.md](./research.md), [data-model.md](./data-model.md), [contracts/](./contracts/)

**Pruebas**: **SÍ se incluyen.** El entregable central de esta spec **es** una prueba (la comprobación de integridad, FR-004), más las pruebas que verifican que esa comprobación detecta las tres operaciones sin falsos positivos.

**Organización**: por los **5 bloques del Orden de Implementación** de `plan.md`. Cada bloque traza a una historia de usuario, salvo el bloque 1, que es prerrequisito transversal.

## Formato: `[ID] [P?] [Historia] Descripción`

- **[P]**: puede ejecutarse en paralelo — archivo distinto, sin dependencias pendientes
- **[Historia]**: a qué historia de usuario pertenece (US1–US3). El bloque 1 no lleva etiqueta
- Cada tarea incluye la ruta exacta del archivo

## Convención de rutas

Monolito modular único (Principio I): la comprobación vive en `tests/` raíz, siguiendo el precedente de las pruebas de la spec 001. No se crean carpetas nuevas.

---

## Fase 1: Regularizar el catálogo (prerrequisito)

**Propósito**: dejar el catálogo canónico y `app.css` en un estado conforme **antes** de escribir la comprobación. Sin esto, la comprobación fallaría desde el arranque por `--color-text-inverse` (D-005).

**⚠️ PRERREQUISITO**: los bloques 2–5 dependen de que el catálogo y `app.css` ya coincidan.

- [X] T1.1 Incorporar `--color-text-inverse: #ffffff` al bloque `:root` del catálogo canónico en `.github/instructions/frontend.instructions.md`, en la familia de color, con un comentario que indique su uso (texto sobre superficies de color, badges). Es un alta de token autorizada por esta spec (D-005, Principio VIII)
- [X] T1.2 Alinear el procedimiento de cambio de token en `.github/instructions/frontend.instructions.md` a las **tres** condiciones del Principio VIII (spec aprobada + tarea en `tasks.md` + actualización de este archivo), eliminando la exigencia de enmendar `constitution.md` en cada cambio de valor (D-007)
- [X] T1.3 Verificar que el conjunto de tokens de familia protegida en `app/static/css/app.css` coincide **exactamente** con el catálogo de `frontend.instructions.md` tras T1.1: mismos nombres y mismos valores. No debe quedar ningún token de color, espaciado, radio, sombra o tipografía en `app.css` que no esté en el catálogo, ni viceversa. Esto establece el registro canónico y su coincidencia con `app.css` (FR-001, FR-002)

**Punto de control**: catálogo y `app.css` conformes. La única diferencia restante entre ambos son los tokens de layout, que quedan fuera del blindaje.

---

## Fase 2: Parser y comprobación (US1 — P1) 🎯 MVP

**Objetivo**: la comprobación de integridad que detecta cualquier divergencia entre `app.css` y el catálogo canónico.

**Prueba independiente**: alterar un token en `app.css`, correr la comprobación y ver que la señala; revertir y verla en verde. Ver [contracts/comprobacion-tokens.md](./contracts/comprobacion-tokens.md).

- [X] T2.1 [US1] Crear `tests/test_tokens_canonicos.py` con un parser tipado que extraiga los pares `--nombre: valor` del bloque `:root` de un archivo, normalizando valores (colapsar espacios, quitar `;` final) y separando declaraciones agrupadas en una misma línea (p. ej. `--space-1: 4px; --space-2: 8px;`). Ignora comentarios y orden (D-006, FR-008, FR-009)
- [X] T2.2 [US1] Añadir en el mismo archivo la función que clasifica un token en su familia por prefijo —`--color-`, `--space-`, `--radius-`, `--shadow-`, `--font-`/`--font-size-`/`--line-height-`— y devuelve `None` para los tokens de layout (`--ancho-*`, `--alto-*`), que quedan fuera (D-003, FR-003)
- [X] T2.3 [US1] Añadir la comparación que produce el veredicto según `data-model.md`: recorre el catálogo (extraído de `frontend.instructions.md`) y el `:root` de `app.css`, y emite discrepancias de tipo `modificado`, `eliminado` y `alta_no_registrada` (esta última solo para familias protegidas). Rutas resueltas relativas a la raíz del repo (FR-004, FR-005, FR-006, FR-007)
- [X] T2.4 [US1] Añadir la prueba principal `test_tokens_conformes` que ejecuta la comparación sobre los archivos reales del repo y **falla con un mensaje enumerando cada discrepancia** (token, tipo, valor canónico, valor actual) más un puntero a `quickstart.md`, según el formato del contrato. Con el repo conforme tras la Fase 1, esta prueba pasa (FR-004, contrato)

**Punto de control**: US1 mínima entregada. La comprobación existe, corre y protege el conjunto real de tokens.

---

## Fase 3: Cobertura de las tres operaciones (US1 — P1)

**Objetivo**: demostrar que la comprobación detecta de verdad las tres operaciones y que no da falsos positivos.

**Prueba independiente**: correr la suite y ver que cada caso sintético produce el veredicto esperado.

- [X] T3.1 [P] [US1] Añadir en `tests/test_tokens_canonicos.py` un caso que, con catálogo y `app.css` sintéticos en memoria, altera el valor de un token y verifica que la comprobación reporta `modificado` con el valor canónico y el actual (FR-005, SC-001)
- [X] T3.2 [P] [US1] Añadir un caso que elimina un token canónico del `app.css` sintético y verifica que reporta `eliminado` (FR-006, SC-001)
- [X] T3.3 [P] [US1] Añadir un caso que agrega al `app.css` sintético un token de familia protegida ausente del catálogo y verifica que reporta `alta_no_registrada`; y otro que agrega un token de layout (`--ancho-*`) y verifica que **no** se reporta (FR-007, FR-003, SC-001)
- [X] T3.4 [P] [US1] Añadir un caso que reordena declaraciones y añade comentarios sin cambiar valores, y verifica que la comprobación **no** reporta discrepancias (FR-009, SC-002)
- [X] T3.5 [P] [US1] Añadir un caso que reescribe un valor en notación equivalente (`#2563eb` → `rgb(37,99,235)`) y verifica que la comprobación **sí** lo reporta como `modificado`, documentando en el propio test que es intencional (D-004, caso límite de la spec)

**Punto de control**: US1 completa. La comprobación está probada en sus tres operaciones y en sus dos garantías (detecta de más, cero falsos positivos por forma).

---

## Fase 4: Procedimiento documentado (US2 — P2)

**Objetivo**: que cualquiera sepa dónde viven los tokens y cómo cambiarlos legítimamente, sin preguntar.

**Prueba independiente**: alguien ajeno a la spec, leyendo la documentación, identifica la fuente operativa y describe el procedimiento en menos de 5 minutos (SC-003).

- [X] T4.1 [US2] Verificar que `quickstart.md` de esta spec describe el procedimiento de cambio autorizado (autorizar en spec → trazar a tarea → actualizar `frontend.instructions.md` → alinear `app.css` → comprobación en verde) y remite a las dos fuentes de autoridad. Ajustarlo si el diseño cambió durante la implementación (FR-010, FR-011, US2)
- [X] T4.2 [US2] Confirmar que la documentación de gobernanza deja inequívocas las dos autoridades: `frontend.instructions.md` como fuente operativa (FR-012) y el Principio VIII de `constitution.md` como regla de trazabilidad (FR-013). Ambas ya existen tras la actualización de gobernanza; esta tarea verifica su coherencia con lo implementado

**Punto de control**: US2 completa. El camino legítimo está documentado y las autoridades son inequívocas.

---

## Fase 5: Integración a las puertas de calidad (US3 — P3)

**Objetivo**: que la comprobación no dependa de ejecutarse a mano; un cambio no autorizado no puede integrarse.

**Prueba independiente**: alterar un token sin autorizar y ver que `uv run pytest` falla, deteniendo la integración.

- [X] T5.1 [US3] Verificar que la comprobación corre bajo `uv run pytest` sin configuración extra (ya la recoge `testpaths = ["tests"]`) y que su tiempo de ejecución es inferior a 1 segundo (objetivo de rendimiento del plan)
- [X] T5.2 [US3] Prueba de bloqueo end-to-end: alterar temporalmente un token en `app/static/css/app.css`, ejecutar `uv run pytest` y confirmar que **falla** identificando el token; revertir y confirmar que vuelve a **pasar**. Deja constancia de que la puerta bloquea la integración (SC-004, US3)
- [X] T5.3 [US3] Ejecutar las cuatro puertas completas sobre el repo —`ruff check`, `ruff format --check`, `mypy --strict app/modules/`, `pytest`— y confirmar que todas pasan con la comprobación de tokens ya incorporada. Verificar además que toda la documentación producida por esta spec está en español (FR-014, SC-005, SC-006, cierre de la spec)

**Punto de control**: US3 completa. El blindaje es automático e insaltable, al nivel de las demás puertas.

---

## Cobertura

Los 14 requisitos funcionales tienen al menos una tarea. Los 6 criterios de éxito se verifican: SC-001 (T3.1–T3.3), SC-002 (T3.4), SC-003 (T4.1), SC-004 (T5.2), SC-005 (T5.3), SC-006 (todas las tareas producen documentación en español, verificado en T5.3 junto al resto).

## Dependencias y Orden de Ejecución

### Dependencias entre fases

- **Fase 1 (Regularizar)**: sin dependencias. **Bloquea todo**: sin catálogo y `app.css` conformes, la comprobación de la Fase 2 falla desde el arranque (D-005)
- **Fase 2 (Parser y comprobación)**: depende de la Fase 1 → cierra el MVP de US1
- **Fase 3 (Cobertura)**: depende de la Fase 2 (necesita el parser y la comparación) → completa US1
- **Fase 4 (Procedimiento)**: depende solo de que el diseño esté estable; puede ir en paralelo con las fases 2–3
- **Fase 5 (Integración)**: depende de la Fase 2 (la comprobación debe existir) → cierra US3

### Dependencias entre historias

- **US1 (P1)**: fases 2–3. Es el MVP: la comprobación que detecta cambios
- **US2 (P2)**: fase 4. Independiente de US1; documenta el camino legítimo
- **US3 (P3)**: fase 5. Depende de US1 (la comprobación debe existir para bloquear)

### Oportunidades de paralelismo

- **Fase 3**: T3.1 a T3.5 son casos de prueba independientes; pueden escribirse en paralelo, aunque conviven en el mismo archivo (coordinar el orden de escritura)
- **Fase 4** puede avanzar en paralelo con las fases 2–3, por tocar solo documentación

### Ejemplo de paralelismo: Fase 3

```bash
# Casos de prueba independientes de la comprobacion:
Tarea: "caso modificacion -> reporta modificado"
Tarea: "caso eliminacion -> reporta eliminado"
Tarea: "caso alta protegida -> reporta alta; alta de layout -> no reporta"
Tarea: "caso reordenar/comentar -> no reporta (sin falso positivo)"
Tarea: "caso notacion equivalente -> reporta (detecta de mas)"
```

---

## Estrategia de Implementación

### MVP primero (US1)

1. Fase 1 — regularizar el catálogo (**crítica, bloquea todo**)
2. Fases 2–3 — la comprobación y su cobertura
3. **PARAR Y VALIDAR**: alterar un token, ver que la comprobación lo detecta
4. Ya hay blindaje: los tokens están protegidos de cambios silenciosos

### Entrega incremental

1. Fase 1 → base conforme
2. Fases 2–3 → **US1: comprobación funcional (MVP)**
3. Fase 4 → US2: procedimiento documentado
4. Fase 5 → US3: blindaje automático e insaltable

### Riesgo que puede detener la ejecución

| Riesgo | Fase | Qué hacer |
|---|---|---|
| El parser no casa valores por diferencias de formato entre los dos `:root` | T2.1 | Normalizar y separar declaraciones agrupadas; cubrir con T3.4 |
| `app.css` tiene un token de familia protegida no previsto además de `--color-text-inverse` | T1.3 | Regularizarlo también (alta autorizada) o corregir `app.css`; no dejar tokens fuera del catálogo |

---

## Notas

- Tareas `[P]` = archivos distintos o casos independientes, sin dependencias pendientes
- La etiqueta `[Historia]` traza cada tarea a su historia de usuario
- Marcar cada tarea completada como `[X]`, según exige la constitución
- Numeración `T<fase>.<orden>` según lo pedido, reflejando los 5 bloques de `plan.md`
- Esta spec es autodemostrativa: la Fase 1 usa el procedimiento del Principio VIII (alta de `--color-text-inverse` trazada a T1.1) que el resto de la spec blinda
