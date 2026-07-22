# Investigación — Fase 0: Dashboard con Datos Reales

**Spec**: [spec.md](./spec.md) | **Plan**: [plan.md](./plan.md) | **Fecha**: 2026-07-21

Las cinco clarificaciones dejaron el alcance cerrado. Esta fase decide **cómo**
materializar las decisiones ya tomadas, sin reabrir gobernanza global (aplica la
vigente). Cada hallazgo se verificó contra el código real.

---

## D-001: Módulo `dashboard` como slice de orquestación (sin datos propios)

**Decisión**: crear `app/modules/dashboard/` con `service.py`, `__init__.py` y
`tests/`. El servicio **orquesta** los datos de la Home; **no** tiene modelo ni
repositorio propios: lee del dominio propiedades.

**Rationale**: lo fija la clarificación (Q1=A). Es un vertical slice legítimo
aunque sin persistencia propia —su «feature» es componer las métricas de la
vista—. La consulta del dominio vive en el dominio (propiedades); el dashboard
solo agrega. Aplica la gobernanza vigente sobre estructura de módulos.

**Alternativas consideradas**: consultar la tabla desde el dashboard o desde
`main.py` (rechazadas en clarificación: romperían el vertical slice).

---

## D-002: `contar_por_estado` en el repositorio de propiedades

**Decisión**: añadir al repositorio de propiedades una función que devuelve los
conteos por estado en **una sola consulta agrupada**:

```python
async def contar_por_estado(sesion) -> dict[EstadoPropiedad, int]:
    # SELECT estado, count(*) ... GROUP BY estado
```

El dashboard toma de ese dict los valores de `disponible` y `rentada` (0 si el
estado no aparece).

**Rationale**: una consulta agrupada evita dos round-trips (uno por estado) y
deja el conteo dentro del dominio (propiedades), como pide la clarificación.
Verificado que el repositorio ya tiene `contar`; esta función es aditiva, no
modifica las existentes.

**Alternativas consideradas**: dos llamadas `COUNT WHERE estado=X` (rechazada:
dos round-trips por una métrica que cabe en uno).

---

## D-003: Composición de las 4 tarjetas, reutilizando el componente

**Decisión**: el servicio de dashboard arma la tupla de 4 métricas con la **misma
forma** que consume `_tarjeta_metrica` (`etiqueta`, `valor`, `icono`,
`tendencia`), sin tocar el componente ni el CSS:

| # | etiqueta | valor | icono | tendencia |
|---|---|---|---|---|
| 1 | Disponibles | conteo real (str) | `check-circle-2` | `None` |
| 2 | Rentadas | conteo real (str) | `building-2` | `None` |
| 3 | Ingresos del mes | `—` | `wallet` | `{sentido: "neutro", texto: "No disponible"}` |
| 4 | Vencidos | `—` | `alert-triangle` | `{sentido: "neutro", texto: "No disponible"}` |

**Rationale**: reutiliza el campo `tendencia` (ya renderizado como texto
secundario) para mostrar «No disponible» en las no operativas, **sin UI nueva**
(respeta «no rediseñar UI»). Los cuatro iconos pertenecen al conjunto vendoreado
(cero altas). El contrato de contexto se conserva: sigue siendo una colección de
dicts con las mismas claves y el mismo orden (FR-005).

**Alternativas consideradas**: añadir un campo nuevo al dict para el estado no
operativo (rechazada: cambiaría el contrato y quizá el componente).

---

## D-004: Degradación segura ante base de datos caída

**Decisión**: el servicio de dashboard **captura** el fallo de la consulta de
conteos y devuelve Disponibles y Rentadas en modo no operativo (`—` / «No
disponible»), registrando el fallo con `logger.warning`. La Home responde `200`.

**Rationale**: lo fija la clarificación (FR-009). Distingue explícitamente el
fallo («No disponible») del vacío legítimo (0). Reutiliza el mismo indicador que
ingresos/vencidos, sin UI nueva. Coherente con la filosofía de las specs 001/003
(la Home siempre renderiza). Aplica la gobernanza vigente sobre logging
estructurado sin datos sensibles.

**Alternativas consideradas**: mostrar 0 en el fallo (rechazada: miente) o
devolver 503 (rechazada: rompe la filosofía de la Home).

---

## D-005: Cableado de la Home en `main.py`, sin endpoint nuevo

**Decisión**: el endpoint `home` de `main.py` recibe la sesión por dependencia
(`SesionDep`, ya existente) y llama al servicio de dashboard para obtener las
métricas; sigue pasando `ACTIVIDAD_DEMO` sin cambios. `METRICAS_DEMO` se retira
(su rol lo asume el servicio). **No** se crea endpoint nuevo (FR-008).

**Rationale**: mantiene el render server-side y el contrato; la vista no consulta
la base directamente (lo hace el servicio vía el repositorio). La sesión es
perezosa: si la base está caída, el fallo ocurre en la consulta del servicio,
donde se captura (D-004), no al inyectar la dependencia.

---

## D-006: Actualizar las pruebas de humo de la spec 003 (3 → 4 tarjetas)

**Hallazgo con acción.** Verificado que las pruebas de humo de la spec 003
afirman **exactamente 3** tarjetas (`test_home_renderiza_sidebar_y_tres_tarjetas`
y `test_home_renderiza_los_cuatro_bloques`: `count("tarjeta-metrica__valor") ==
3`), y que la FR-001b de la 003 exigía «preservar 3 tarjetas de métrica».

Esta spec cambia deliberadamente el conjunto a **4 tarjetas** (decisión de
clarificación). Por tanto:

- Las aserciones de humo de la 003 que fijan «3» DEBEN actualizarse a **4**.
- Los valores hardcodeados que verificaban (`12`, `$24,500`) ya no aplican a
  Disponibles/Rentadas (ahora reales); las aserciones de valor se ajustan.

**No es scope creep**: es la consecuencia directa y trazable del cambio de
conjunto de métricas que la spec 005 introduce. Se documenta para que
`/speckit-tasks` lo recoja como tarea explícita.

**Rationale**: mantener la coherencia de la suite. La FR-001b de la 003 queda
superada por la FR-003 de la 005 en cuanto al número de tarjetas.
