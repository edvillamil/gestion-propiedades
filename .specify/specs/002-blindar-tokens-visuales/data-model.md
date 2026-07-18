# Modelo de Datos — Fase 1: Blindar los Tokens Visuales

**Spec**: [spec.md](./spec.md) | **Plan**: [plan.md](./plan.md) | **Fecha**: 2026-07-17

## Resumen

Esta spec **no introduce entidades de dominio ni persistencia**. No hay tablas ni
modelos SQLAlchemy: `app/modules/` sigue vacío en lo que a esta spec respecta.

Las únicas entidades son conceptuales, en memoria durante la comprobación. Se
documentan para dar forma al parser y al veredicto.

---

## 1. Token visual canónico

Unidad protegida del sistema de diseño.

| Atributo | Tipo | Descripción |
|---|---|---|
| `nombre` | texto | Nombre de la variable CSS, p. ej. `--color-accent`. Clave única |
| `valor` | texto | Valor autorizado, normalizado (espacios colapsados, sin `;` final) |
| `familia` | enumerado | `color` \| `espaciado` \| `radio` \| `sombra` \| `tipografia`, derivada del prefijo del nombre (D-003) |

**Reglas**:

- Un token pertenece al catálogo protegido si su `familia` es una de las cinco.
  Los tokens de maquetación (`--ancho-*`, `--alto-*`) no tienen familia protegida
  y quedan fuera.
- El `valor` se compara como cadena literal normalizada, no por equivalencia
  cromática o métrica (D-004).

## 2. Registro canónico

Colección de todos los tokens canónicos con su valor autorizado, en un momento
dado.

| Aspecto | Valor |
|---|---|
| Origen | El bloque `:root` de `.github/instructions/frontend.instructions.md` (D-001) |
| Forma | Diccionario `nombre → valor`, orden-independiente |
| Cardinalidad actual | ~19 tokens (10 color + 7 espaciado + 3 radio + 3 sombra + 3 tipografía), más `--color-text-inverse` tras su incorporación (D-005) |
| Cómo cambia | Solo por el procedimiento autorizado del Principio VIII |

**No es un archivo nuevo.** El registro se **deriva** de las instrucciones de
frontend en cada ejecución de la comprobación. No se persiste un snapshot aparte.

## 3. Veredicto de integridad

Resultado de comparar el estado actual de `app.css` con el registro canónico.

| Atributo | Tipo | Descripción |
|---|---|---|
| `conforme` | booleano | `true` si no hay discrepancias |
| `discrepancias` | lista | Vacía si conforme; si no, una entrada por diferencia |

Cada **discrepancia** tiene:

| Atributo | Tipo | Descripción |
|---|---|---|
| `token` | texto | Nombre del token afectado |
| `tipo` | enumerado | `modificado` \| `eliminado` \| `alta_no_registrada` |
| `valor_canonico` | texto \| nulo | Valor autorizado (nulo en un alta) |
| `valor_actual` | texto \| nulo | Valor en `app.css` (nulo en una eliminación) |

**Transiciones detectadas** (mapa a requisitos):

| Situación | `tipo` | Requisito |
|---|---|---|
| Token en ambos, valores distintos | `modificado` | FR-005 |
| Token canónico ausente en `app.css` | `eliminado` | FR-006 |
| Token de familia protegida en `app.css`, ausente del canónico | `alta_no_registrada` | FR-007 |

El veredicto es **efímero**: se calcula por ejecución y no se persiste. Es
determinista sobre un mismo estado del repositorio (FR-008).
