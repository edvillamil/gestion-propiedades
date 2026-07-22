# Plan de Implementación: Dashboard con Datos Reales

**Rama**: `005-dashboard-datos-reales` | **Fecha**: 2026-07-21 | **Spec**: [spec.md](./spec.md)

**Entrada**: Especificación de feature en `.specify/specs/005-dashboard-datos-reales/spec.md`

> Aplica la **gobernanza vigente** (constitución + instrucciones del
> repositorio). Este plan no la repite; solo decide lo específico de esta
> feature. Ver decisiones en [research.md](./research.md).

## Resumen técnico de la arquitectura

Conectar la Home a datos reales de propiedades con el mínimo de piezas:

```
GET / (main.py)  ──►  servicio de dashboard  ──►  repositorio de propiedades  ──►  BD
   (vista)            (orquesta las métricas)      (contar_por_estado)
```

- La Home server-rendered pide las métricas al **servicio de dashboard**; no
  consulta la base directamente.
- El servicio obtiene los conteos por estado del **repositorio de propiedades**
  (dominio de la spec 004) y compone las 4 tarjetas con el **contrato de contexto
  existente** (misma forma y orden).
- **Disponibles** y **Rentadas** son reales; **Ingresos** y **Vencidos** quedan
  no operativos («—» / «No disponible»).
- Si la consulta falla, el servicio **degrada** las reales a «No disponible» y la
  Home responde `200` (D-004).
- **Sin endpoint nuevo** (FR-008). **Cero cambios visuales** (VTG).

## Chequeo de Constitución

Aplica la gobernanza vigente (ocho principios). Verificación específica de esta
feature:

| Principio | Veredicto | Nota específica |
|---|---|---|
| III. Vertical Slice | ✅ | Módulo `dashboard` de orquestación (sin datos propios); la consulta del dominio vive en propiedades (D-001) |
| IV. Stack / sin deps | ✅ | Cero dependencias nuevas; iconos del set vendoreado (D-003) |
| V. Calidad de dominio | ✅ | Lógica en `service.py`; conteo en `repository.py`; la vista no consulta datos; los valores no exponen la entidad ORM |
| VII. Async-First | ✅ | Consulta y servicio `async` |
| VIII. Tokens | ✅ | **Cero** cambios de token/estilo/componente (VTG-001); la comprobación de la spec 002 lo verifica (SC-006) |

Resto de principios: sin impacto específico. **Puerta: PASA.** Seguimiento de
Complejidad vacío.

## Módulos y archivos afectados (responsabilidad por archivo)

| Archivo | Acción | Responsabilidad concreta |
|---|---|---|
| `app/modules/propiedades/repository.py` | **modificar** (aditivo) | Añadir `contar_por_estado(sesion) -> dict[EstadoPropiedad, int]`: una consulta agrupada `GROUP BY estado`. No toca las funciones existentes (D-002) |
| `app/modules/dashboard/__init__.py` | **nuevo** | Marca el módulo |
| `app/modules/dashboard/service.py` | **nuevo** | `obtener_metricas(sesion) -> tuple[dict, ...]`: compone las 4 tarjetas; reales desde el repositorio, no operativas fijas; **degrada** ante fallo de consulta (D-003, D-004) |
| `app/modules/dashboard/tests/__init__.py` | **nuevo** | — |
| `app/modules/dashboard/tests/test_dashboard.py` | **nuevo** | Pruebas del servicio: conteo real, no operativas, degradación ante fallo |
| `app/main.py` | **modificar** | `home` recibe `SesionDep`, llama al servicio de dashboard para `metricas`; conserva `ACTIVIDAD_DEMO`; retira `METRICAS_DEMO` (D-005) |
| `tests/test_smoke.py` | **modificar** | Actualizar las aserciones de la Home de **3 → 4** tarjetas y ajustar los valores esperados (D-006) |

**No se tocan**: `app/templates/index.html`, `app/templates/components/*`,
`app/static/css/app.css`, `frontend.instructions.md` (cero cambios de UI/tokens).

## Secuencia de implementación por fases

### Fase 1 — Repositorio: conteo por estado

- **Precondición**: dominio propiedades de la spec 004 aplicado (tabla poblada).
- **Tareas**: añadir `contar_por_estado` al repositorio de propiedades.
- **Pruebas**: prueba de integración del conteo (con base): devuelve el dict con
  los conteos correctos por estado.
- **Resultado verificable / criterio de salida**: `contar_por_estado` devuelve
  los conteos reales; `mypy --strict` y `ruff` limpios sobre el módulo.

### Fase 2 — Servicio de dashboard

- **Precondición**: Fase 1 completa.
- **Tareas**: crear el módulo `dashboard` y `obtener_metricas`, que compone las 4
  tarjetas (D-003) y **degrada** ante fallo de consulta (D-004, `logger.warning`).
- **Pruebas**: (a) con conteos conocidos, las tarjetas reales muestran los
  valores; (b) ingresos/vencidos siempre «—»/«No disponible»; (c) ante un fallo
  simulado de la consulta, las reales degradan a «No disponible» (no 0).
- **Resultado verificable**: `obtener_metricas` conserva la forma/orden del
  contrato y cumple los tres casos.

### Fase 3 — Cableado de la Home

- **Precondición**: Fase 2 completa.
- **Tareas**: `home` en `main.py` inyecta `SesionDep`, llama al servicio, pasa
  `metricas` al contexto; conserva `ACTIVIDAD_DEMO`; retira `METRICAS_DEMO`.
- **Pruebas**: actualizar humo de la Home a 4 tarjetas; render con conteos reales
  (US1) y render con base caída → «No disponible», `200` (US3/FR-009).
- **Resultado verificable**: `GET /` muestra 4 tarjetas con Disponibles/Rentadas
  reales; con base caída responde `200` sin romper.

### Fase 4 — Validación

- **Precondición**: fases 1–3 completas.
- **Tareas**: correr las cuatro puertas + la comprobación de tokens de la 002.
- **Resultado verificable**: ver «Validaciones finales».

## Estrategia de pruebas por fase

| Fase | Qué se prueba | Cómo |
|---|---|---|
| 1 | `contar_por_estado` | Integración con base: sembrar/consultar, comparar con `COUNT` real |
| 2 | Composición y degradación | Servicio con conteos inyectados y con fallo simulado (sin base) |
| 3 | Render de la Home | Humo con `httpx.AsyncClient` + `ASGITransport`: 4 tarjetas, valores reales, y base caída → «No disponible» |
| 4 | Regresión visual | `tests/test_tokens_canonicos.py` en verde (cero cambios de token) |

Las pruebas de integración se **saltan** si no hay base (patrón de la spec 004);
las de composición/degradación no requieren base (sesión simulada).

## Riesgos, mitigaciones y criterios de salida

| Riesgo | Mitigación | Criterio de salida |
|---|---|---|
| El cambio 3→4 tarjetas rompe el humo de la 003 | Actualizar las aserciones a 4 (D-006), tarea explícita | Humo verde con 4 tarjetas |
| La Home rompe si la base cae | Degradación en el servicio (D-004, FR-009) | `GET /` responde `200` con base caída |
| Acoplar la vista a la base | El servicio media; la vista no consulta (D-001, D-005) | La vista solo recibe `metricas` ya compuestas |
| Mostrar 0 en un fallo (mentir) | El fallo degrada a «No disponible», no a 0 (D-004) | Prueba de degradación distingue fallo de vacío |
| Tocar tokens/UI sin querer | No se editan plantillas/CSS; iconos del set | Comprobación de tokens de la 002 en verde |

## Validaciones finales (implementación lista)

- [ ] `ruff check .` y `ruff format --check .` limpios.
- [ ] `mypy --strict app/modules` sin errores (incluye `dashboard` y `propiedades`).
- [ ] `pytest` en verde: servicio de dashboard, conteo, humo de la Home (4
      tarjetas, valores reales, base caída → «No disponible»).
- [ ] `tests/test_tokens_canonicos.py` en verde (cero cambios visuales, SC-006).
- [ ] `GET /` en vivo: Disponibles/Rentadas reflejan `COUNT` por estado;
      Ingresos/Vencidos muestran «No disponible».
- [ ] Trazabilidad: SC-001..SC-007 cubiertos por prueba o verificación.

## No Alcance (anti scope creep)

- **No** se crea endpoint HTTP nuevo (FR-008); si una spec futura necesita
  refresco parcial, se añade entonces.
- **No** se calculan ingresos ni vencidos reales: requieren un modelo de
  rentas/pagos inexistente; quedan no operativos (pendiente de spec futura).
- **No** se rediseña UI, ni se tocan tokens, estilos ni componentes de
  presentación (VTG).
- **No** se acopla la actividad reciente a los datos de propiedades; conserva su
  lógica de la spec 003.
- **No** se modifican las funciones existentes del repositorio de propiedades;
  solo se añade `contar_por_estado`.
