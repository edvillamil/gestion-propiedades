# Modelo de Datos — Fase 1: Dashboard con Datos Reales

**Spec**: [spec.md](./spec.md) | **Plan**: [plan.md](./plan.md) | **Fecha**: 2026-07-21

## Resumen

Esta feature **no introduce entidades ni tablas nuevas**. Consume la entidad
`Propiedad` de la spec 004 (sin modificarla) para contar por estado. Los únicos
elementos con forma son de **presentación**: las tarjetas de métrica que la Home
ya renderiza.

---

## 1. Conteo por estado (consulta, no entidad)

Resultado de una consulta agrupada sobre `propiedades` (D-002):

| Aspecto | Valor |
|---|---|
| Origen | Repositorio de propiedades: `contar_por_estado(sesion)` |
| Forma | `dict[EstadoPropiedad, int]` — conteo por cada estado presente |
| Uso | El dashboard toma `disponible` y `rentada` (0 si el estado no aparece) |

No se persiste: se calcula por render.

## 2. Tarjeta de métrica (contrato de contexto, sin cambios de forma)

Es la **misma forma** que la Home ya consume (spec 003), conservada por FR-005.
Cada tarjeta es un dict:

| Clave | Tipo | Notas |
|---|---|---|
| `etiqueta` | texto | Nombre de la métrica |
| `valor` | texto | Conteo real (str) o `—` en no operativas/degradadas |
| `icono` | texto | Icono del set vendoreado (cero altas) |
| `tendencia` | dict \| None | `None` en reales; `{sentido:"neutro", texto:"No disponible"}` en no operativas |

**Las 4 tarjetas** (en orden, FR-003):

| # | etiqueta | valor | icono | tendencia |
|---|---|---|---|---|
| 1 | Disponibles | conteo `disponible` | `check-circle-2` | `None` |
| 2 | Rentadas | conteo `rentada` | `building-2` | `None` |
| 3 | Ingresos del mes | `—` | `wallet` | «No disponible» |
| 4 | Vencidos | `—` | `alert-triangle` | «No disponible» |

## 3. Estados del render de las reales

| Estado | Condición | `valor` | `tendencia` |
|---|---|---|---|
| Con datos | consulta OK, hay N del estado | `str(N)` | `None` |
| Vacío | consulta OK, 0 del estado | `"0"` | `None` |
| Degradado | consulta **falla** (base caída) | `"—"` | «No disponible» |

La distinción **0 vs degradado** es intencional (FR-009): 0 significa «no hay
propiedades»; «No disponible» significa «no pude consultar».

## Nota sobre tokens (VTG)

Cero tokens tocados: solo cambian **valores de datos** en dicts que la Home ya
consumía. La comprobación de la spec 002 permanece en verde (VTG-002, SC-006).
