---
description: "Lista de tareas para la implementación de 005-dashboard-datos-reales"
---

# Tareas: Dashboard con Datos Reales

**Entrada**: Documentos de diseño en `.specify/specs/005-dashboard-datos-reales/`

**Prerrequisitos**: [plan.md](./plan.md), [spec.md](./spec.md), [research.md](./research.md), [data-model.md](./data-model.md), [contracts/](./contracts/)

**Pruebas**: **SÍ se incluyen** — unitarias (servicio) e integración (cálculo y render).

**Organización**: por las **4 fases del Orden de Implementación** de `plan.md`: Repositorio (setup de datos) → Servicio dashboard (implementación) → Cableado Home (implementación) → Validación.

## Formato: `[ID] [P?] [Historia] Descripción` + `→ Done:`

- **[P]**: puede ejecutarse en paralelo — archivo distinto, sin dependencias pendientes
- **[Historia]**: US1 (conteos reales), US2 (no operativas), US3 (estado real/degradación)
- Cada tarea incluye la ruta exacta del archivo y un **criterio de done verificable** (`→ Done:`)

## Gobernanza (recordatorio)

Aplica la **gobernanza vigente** (constitución + instrucciones). Puntos que muerden aquí: vertical slice (dashboard orquesta, propiedades posee la consulta), async, `logger.warning` sin datos sensibles en la degradación, y **cero cambios de token/UI** (VTG). No se tocan plantillas ni `app.css`.

---

## Fase 1: Repositorio — conteo por estado (setup de datos)

**Objetivo**: que el dominio propiedades sepa contar por estado, en una consulta.

**Precondición**: dominio propiedades (spec 004) aplicado; base con propiedades; preflight verde.

- [X] T1.1 [US1] Añadir `contar_por_estado(sesion) -> dict[EstadoPropiedad, int]` a `app/modules/propiedades/repository.py`: consulta agrupada `SELECT estado, count(*) ... GROUP BY estado`, devuelta como dict. **No** modificar las funciones existentes (D-002, FR-007)
  → **Done**: la función existe, es `async`, devuelve un dict por estado; `ruff` y `mypy --strict app/modules` limpios; ninguna función previa del repositorio cambió.
- [X] T1.2 [P] [US1] En `app/modules/propiedades/tests/test_propiedades.py`, prueba de integración (con base, se salta si no hay conexión) que verifica que `contar_por_estado` devuelve los conteos correctos por estado (SC-002)
  → **Done**: la prueba pasa contra la base real y afirma que el dict coincide con `COUNT` por estado; se salta limpiamente sin base.

**Punto de control de fase**: `contar_por_estado` devuelve conteos reales; puertas limpias sobre el módulo.

---

## Fase 2: Servicio de dashboard (implementación)

**Objetivo**: componer las 4 tarjetas y degradar con seguridad ante fallo.

**Precondición**: Fase 1 completa.

- [X] T2.1 [US1] Crear `app/modules/dashboard/__init__.py` y `app/modules/dashboard/tests/__init__.py` (módulo de orquestación, sin datos propios; D-001)
  → **Done**: el paquete `app.modules.dashboard` importa sin error; no contiene `models.py` ni `repository.py` (no posee datos).
- [X] T2.2 [US1] Crear `app/modules/dashboard/service.py` con `obtener_metricas(sesion) -> tuple[dict, ...]` que compone **4** tarjetas en orden (Disponibles, Rentadas, Ingresos, Vencidos) con la forma del contrato (`etiqueta`, `valor`, `icono`, `tendencia`): Disponibles/Rentadas con conteo real (de `contar_por_estado`, 0 si falta el estado), iconos `check-circle-2`/`building-2`; Ingresos/Vencidos con `valor="—"` y `tendencia` «No disponible», iconos `wallet`/`alert-triangle` (FR-001, FR-003, FR-004, FR-005, D-003)
  → **Done**: `obtener_metricas` devuelve una tupla de 4 dicts, en orden, con las claves exactas del contrato; los 4 iconos pertenecen al set vendoreado; `mypy --strict` limpio.
- [X] T2.3 [US3] En `obtener_metricas`, **capturar** el fallo de la consulta y degradar Disponibles/Rentadas a `valor="—"` / «No disponible» (**nunca** 0), con `logger.warning` sin datos sensibles; no propagar la excepción (FR-009, D-004)
  → **Done**: ante una sesión que lanza al consultar, `obtener_metricas` retorna sin excepción, con Disponibles/Rentadas en «No disponible» (no «0»), y emite un `warning`.
- [X] T2.4 [P] [US1] En `app/modules/dashboard/tests/test_dashboard.py`, probar que con conteos conocidos, Disponibles/Rentadas muestran el valor real y Ingresos/Vencidos «—»/«No disponible» (sesión simulada, sin base) (SC-002, SC-003)
  → **Done**: la prueba pasa sin base; afirma los 4 valores y el orden.
- [X] T2.5 [P] [US3] Añadir prueba de **degradación**: ante un fallo simulado de la consulta, Disponibles/Rentadas quedan «No disponible» (no 0), distinguiendo fallo de vacío (SC-007, FR-009)
  → **Done**: la prueba pasa y afirma explícitamente «No disponible» ≠ «0» en el caso de fallo.

**Punto de control de fase**: el servicio compone el contrato y cumple los tres casos (real, no operativo, degradado).

---

## Fase 3: Cableado de la Home (implementación)

**Objetivo**: la Home usa el servicio; deja de usar valores hardcodeados.

**Precondición**: Fase 2 completa.

- [X] T3.1 [US1] Modificar el endpoint `home` en `app/main.py`: inyectar `SesionDep`, llamar a `dashboard.service.obtener_metricas(sesion)` y pasar el resultado como `metricas`; conservar `ACTIVIDAD_DEMO`; **retirar** `METRICAS_DEMO` (FR-001, FR-002, FR-005, FR-008, D-005)
  → **Done**: `METRICAS_DEMO` ya no existe en `main.py`; `home` obtiene las métricas del servicio; no se añadió ningún endpoint nuevo.
- [X] T3.2 [US1] Verificar que `app/templates/index.html` y los componentes siguen consumiendo `metricas` sin cambios (contrato conservado): **no** editar plantilla ni componentes (FR-005, VTG-001)
  → **Done**: `git diff` no muestra cambios en `app/templates/**` ni en `app/static/css/app.css`.
- [X] T3.3 [US1] Actualizar las pruebas de humo de la Home en `tests/test_smoke.py`: cambiar las aserciones de **3 → 4** tarjetas (`tarjeta-metrica__valor`) y ajustar los valores esperados (dejar de exigir `12`/`$24,500` para las reales) (D-006, FR-003)
  → **Done**: las pruebas de la Home afirman `count("tarjeta-metrica__valor") == 4` y ya no exigen los valores mock de las métricas reales.
- [X] T3.4 [US1] Añadir en `tests/test_smoke.py` una prueba de render de la Home con **conteos reales** (sesión simulada que devuelve conteos conocidos): las tarjetas muestran esos valores (SC-001, SC-002)
  → **Done**: la prueba pasa sin base y afirma que Disponibles/Rentadas renderizan los conteos inyectados.
- [X] T3.5 [US3] Añadir en `tests/test_smoke.py` una prueba de render de la Home con **base caída** (sesión que falla): responde `200` y muestra Disponibles/Rentadas como «No disponible», nunca error ni 0 (SC-007, FR-009)
  → **Done**: la prueba pasa; afirma `200` y «No disponible» en el HTML, sin excepción propagada.

**Punto de control de fase**: `GET /` muestra 4 tarjetas con datos reales; con base caída responde `200` degradando.

---

## Fase 4: Validación (checklist final de calidad)

**Objetivo**: puertas en verde y verificación en vivo.

**Precondición**: fases 1–3 completas.

- [X] T4.1 Ejecutar `uv run ruff check .` y `uv run ruff format --check .`
  → **Done**: ambos reportan limpio (cero hallazgos).
- [X] T4.2 Ejecutar `uv run mypy --strict app/modules` (incluye `dashboard` y `propiedades`) (SC-005)
  → **Done**: «Success: no issues found».
- [X] T4.3 Ejecutar `uv run pytest` (servicio, conteo, humo de la Home) (SC-005)
  → **Done**: toda la suite en verde; las pruebas de integración corren con base o se saltan sin ella.
- [X] T4.4 Ejecutar `uv run pytest tests/test_tokens_canonicos.py` (VTG)
  → **Done**: en verde; cero cambios de token (VTG-001, VTG-002, SC-006).
- [X] T4.5 Verificación en vivo: `uv run uvicorn app.main:app` y `GET /` (SC-001, SC-002, SC-003, SC-004, SC-007)
  → **Done**: Disponibles/Rentadas coinciden con `COUNT` por estado; Ingresos/Vencidos muestran «No disponible»; con base vacía muestran 0; con `DATABASE_URL` inválida la Home responde `200` degradando.

**Punto de control de fase**: spec 005 cerrada; todas las validaciones finales del plan en verde.

---

## Cobertura (trazabilidad)

**Requisitos funcionales**: FR-001 (T2.2/T3.1), FR-002 (T3.1), FR-003 (T2.2/T3.3), FR-004 (T2.2), FR-005 (T2.2/T3.1/T3.2), FR-006 (T4.5, base vacía → 0), FR-007 (T1.1/T2.2), FR-008 (T3.1, sin endpoint), FR-009 (T2.3/T3.5).

**Criterios de éxito**: SC-001 (T3.4/T4.5), SC-002 (T1.2/T2.4/T3.4), SC-003 (T2.4/T4.5), SC-004 (T4.5), SC-005 (T4.2/T4.3), SC-006 (T4.4), SC-007 (T2.5/T3.5/T4.5).

## Dependencias y Orden de Ejecución

### Entre fases

- **Fase 1 (Repositorio)**: sin dependencias (aditivo sobre propiedades). Bloquea la 2
- **Fase 2 (Servicio)**: depende de la Fase 1 (usa `contar_por_estado`)
- **Fase 3 (Cableado)**: depende de la Fase 2 (llama al servicio) → US1 visible
- **Fase 4 (Validación)**: depende de todo lo anterior

### Entre historias

- **US1** (conteos reales): T1.1, T2.2, T3.1, T3.3, T3.4 — el MVP
- **US2** (no operativas): T2.2, T2.4 — parte de la misma composición
- **US3** (estado real/degradación): T2.3, T2.5, T3.5

### Paralelismo

- Pruebas independientes: T1.2, y T2.4/T2.5 (mismo archivo, coordinar orden)
- T3.2 (verificación de que no se toca la plantilla) es independiente

---

## Estrategia de Implementación

### MVP primero (US1)

1. Fase 1 — `contar_por_estado`
2. Fase 2 — servicio que compone las 4 tarjetas
3. Fase 3 — cablear la Home y actualizar el humo (3→4)
4. **PARAR Y VALIDAR**: `GET /` muestra Disponibles/Rentadas reales

### Anti scope creep (No Alcance, del plan)

- **Sin endpoint nuevo** (FR-008): la Home resuelve en su render.
- **Sin rediseño de UI ni tokens** (VTG): no se editan plantillas ni `app.css`; T3.2 y T4.4 lo verifican.
- **Sin dependencias nuevas**: solo stdlib + stack existente.
- **Sin dominio de rentas/pagos**: ingresos/vencidos quedan no operativos; su cálculo real es de una spec futura.

### Riesgos que pueden detener la ejecución

| Riesgo | Fase | Qué hacer |
|---|---|---|
| El humo de la 003 falla por el cambio 3→4 | T3.3 | Actualizar aserciones a 4 (D-006); es esperado |
| La Home rompe con base caída | T2.3/T3.5 | Degradar en el servicio, no propagar (FR-009) |
| Se toca un token/plantilla sin querer | T3.2/T4.4 | La comprobación de la 002 lo atrapa |

---

## Notas

- Cada tarea lleva su **`→ Done:`** verificable: listo para `speckit.implement` sin ambigüedad.
- Tareas `[P]` = archivos o casos independientes.
- Marcar cada tarea completada como `[X]`, según exige la constitución.
- **Cero UI/tokens**: solo cambian valores de datos; la plantilla y el CSS no se tocan (VTG).
