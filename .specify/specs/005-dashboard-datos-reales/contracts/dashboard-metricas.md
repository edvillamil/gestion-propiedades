# Contrato: Servicio de dashboard y render de la Home

**Spec**: [spec.md](../spec.md) | **Requisitos**: FR-001, FR-003 a FR-009

No es una interfaz HTTP nueva (FR-008): el «contrato» es el comportamiento del
servicio de dashboard y lo que la Home renderiza en `GET /`.

## `contar_por_estado(sesion) -> dict[EstadoPropiedad, int]`

- **Entrada**: `AsyncSession`.
- **Salida**: conteo por estado presente en `propiedades` (consulta agrupada).
- **Regla**: no modifica datos; solo lee. Estados sin filas no aparecen en el
  dict (el consumidor asume 0).

## `obtener_metricas(sesion) -> tuple[dict, ...]`

- **Salida**: tupla de **4** dicts con la forma del contrato de contexto
  (`etiqueta`, `valor`, `icono`, `tendencia`), en el orden Disponibles →
  Rentadas → Ingresos → Vencidos (FR-003, FR-005).
- **Disponibles/Rentadas**: `valor` = conteo real (str); `tendencia` = `None`.
- **Ingresos/Vencidos**: `valor` = `"—"`; `tendencia` = «No disponible» (FR-004).
- **Ante fallo de la consulta** (base caída): Disponibles/Rentadas degradan a
  `valor="—"` / «No disponible» (NO `"0"`); se registra `logger.warning`; el
  servicio **no** propaga la excepción (FR-009, D-004).

## `GET /` (Home) — comportamiento observable

| Situación | Disponibles / Rentadas | HTTP |
|---|---|---|
| Base con N propiedades | conteos reales por estado | `200` |
| Base sin propiedades | `0` / `0` | `200` |
| Base inaccesible | `—` / «No disponible» | `200` |

- Ingresos y Vencidos: siempre `—` / «No disponible».
- La Home conserva sus 4 bloques (spec 003) y su estado vacío de actividad, sin
  acoplarlo a las propiedades.

## Cobertura de pruebas

| Prueba | Espera | Trazas |
|---|---|---|
| `contar_por_estado` con datos | dict correcto por estado | SC-002 |
| `obtener_metricas` con conteos | Disponibles/Rentadas reales; Ingresos/Vencidos «No disponible» | SC-002, SC-003 |
| `obtener_metricas` con fallo | reales degradan a «No disponible», no 0 | SC-007, FR-009 |
| Home render (real) | 4 tarjetas, valores reales | SC-001, FR-003 |
| Home render (base caída) | `200`, «No disponible» | SC-007 |
| Integridad de tokens | `test_tokens_canonicos.py` en verde | SC-006 |
