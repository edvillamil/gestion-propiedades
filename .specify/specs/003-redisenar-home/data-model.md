# Modelo de Datos — Fase 1: Rediseñar la Home

**Spec**: [spec.md](./spec.md) | **Plan**: [plan.md](./plan.md) | **Fecha**: 2026-07-18

## Resumen

Esta spec **no introduce entidades de dominio ni persistencia**. `app/modules/`
sigue vacío; no hay modelos SQLAlchemy ni migraciones. Los únicos elementos con
contenido son de **presentación**, con datos de ejemplo fijos que viven como
constantes en `app/main.py`, siguiendo el patrón de `METRICAS_DEMO` (spec 001).

---

## 1. Bloque de la Home

Unidad visual jerárquica de la portada. No es una estructura de datos, sino una
sección de la plantilla. Los cuatro bloques, en orden (FR-001):

| Orden | Bloque | Fuente | Datos |
|---|---|---|---|
| 1 | Cabecera de bienvenida | inline en `index.html` | texto fijo (`h1` + subtítulo) |
| 2 | Métricas | `_tarjeta_metrica.html` | `METRICAS_DEMO` (3, ya existente) |
| 3 | Accesos rápidos | `_accesos_rapidos.html` | por defecto del componente |
| 4 | Actividad reciente | `_actividad_reciente.html` | `ACTIVIDAD_DEMO` (nuevo) |

## 2. Fila de actividad (dato de ejemplo)

Elemento del bloque de actividad reciente. Fijo, sin origen en base de datos.

| Atributo | Tipo | Descripción |
|---|---|---|
| `icono` | texto | Nombre de un icono del conjunto vendoreado (13). Sin altas |
| `texto` | texto | Descripción del evento, p. ej. «Nuevo inquilino registrado» |
| `tiempo` | texto | Marca de tiempo relativa fija, p. ej. «hace 2 horas». No calculada |

**Conjunto de ejemplo** (`ACTIVIDAD_DEMO`, en `main.py`):

| `icono` | `texto` | `tiempo` |
|---|---|---|
| `users` | Nuevo inquilino registrado | hace 2 horas |
| `wallet` | Pago mensual recibido | ayer |
| `file-text` | Contrato firmado | hace 3 días |

**Reglas**:

- `icono` DEBE pertenecer al conjunto de 13 vendoreado (FR-007). Los tres usados
  ya existen.
- Ningún atributo se calcula; `tiempo` es texto literal (D-004). No hay manejo de
  fechas ni zona horaria.

## 3. Estado de la actividad reciente

El bloque de actividad tiene **dos estados** (FR-003a), determinados por si la
colección de filas está vacía o no.

| Estado | Condición | Contenido |
|---|---|---|
| Normal | `ACTIVIDAD_DEMO` tiene filas | Lista de filas (icono + texto + tiempo) |
| Vacío | La colección viene vacía | Icono `info` + mensaje + llamada a la acción |

**Transición**: es una bifurcación de render, no una máquina de estados. El
componente elige el estado por la longitud de la colección que recibe. Ambos se
prueban pasando una lista con filas y una lista vacía (D-004).

---

## Nota sobre tokens (VTG)

No hay entidades de token en esta spec: **no se crean, modifican ni eliminan
tokens**. El registro canónico de la spec 002 permanece intacto y su prueba de
integridad es la verificación objetiva de ello. Ver la sección VTG de la spec y
D-002 del research.
