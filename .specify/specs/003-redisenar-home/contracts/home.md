# Contrato: `GET /` (Home rediseñada)

**Spec**: [spec.md](../spec.md) | **Requisitos**: FR-001 a FR-011

La Home rediseñada, servida en la raíz. Pública, renderizada en servidor, sin
consulta a base de datos.

## Petición

```http
GET / HTTP/1.1
```

Sin parámetros, sin cabeceras requeridas, sin cuerpo.

## Respuesta

### 200 OK

`Content-Type: text/html; charset=utf-8`

Página HTML completa que extiende `base.html`, renderizada desde
`app/templates/index.html`.

## Composición obligatoria (en orden)

| # | Bloque | Origen | Contenido |
|---|---|---|---|
| 1 | Cabecera de bienvenida | inline en `index.html` | un `h1` + subtítulo |
| 2 | Métricas | `_tarjeta_metrica.html` ×3 | Propiedades activas 12, Inquilinos 28, Ingresos $24,500 |
| 3 | Accesos rápidos | `_accesos_rapidos.html` | atajos a acciones frecuentes |
| 4 | Actividad reciente | `_actividad_reciente.html` | lista de filas **o** estado vacío |

## Reglas del contrato

1. **Cuatro bloques, en orden** (FR-001, SC-001): cabecera → métricas → accesos →
   actividad. Verificable por marcadores en el HTML.
2. **Sin dependencia de base de datos** (FR-003): la Home renderiza aunque la
   base esté caída. Datos de ejemplo fijos.
3. **Cero recursos externos** (FR-009, SC-004): estilos, HTMX e iconos desde
   `/static`. Verificable en el panel de red.
4. **Solo tokens canónicos** (FR-006, FR-008, SC-002): ningún valor visual
   hardcodeado en plantillas ni en el componente nuevo. La comprobación de la
   spec 002 lo verifica.
5. **Solo iconos vendoreados** (FR-007): SVG inline vía la macro; sin altas de
   icono.
6. **Renderizado en servidor** (FR-002): la página llega compuesta; sin SPA ni
   JS complejo.

## Estados de la actividad reciente (FR-003a)

| Estado | Cuándo | Qué se ve |
|---|---|---|
| Normal | La colección tiene filas | Lista: por fila, icono + texto + tiempo relativo |
| Vacío | La colección viene vacía | Icono `info` + mensaje + llamada a la acción |

Ambos DEBEN ser renderizables y se verifican por separado.

## Responsive (FR-010, SC-003)

| Ancho | Navegación lateral | Rejillas (métricas, accesos) |
|---|---|---|
| ≥ 1024px | Fija, visible | varias columnas |
| 640–1023px | Colapsada a menú | reflujo |
| < 640px | Colapsada a menú | una columna |

Sin desbordamiento horizontal en ningún ancho. Verificado en 360, 640, 1024 y
1920px.

## Accesibilidad (FR-011, SC-006)

- **Exactamente un** `h1` (la cabecera de bienvenida). Los bloques usan `h2`/`h3`
  sin saltos de nivel.
- Foco visible en todo elemento accionable; nunca `outline: none` sin reemplazo.
- Acciones con `<button>`/`<a>`; **cero** elementos no semánticos con manejador
  de clic.
- Atributos de asistencia donde apliquen; contraste suficiente.
- El estado vacío y las filas de actividad son legibles por lector de pantalla.

## Cobertura de pruebas

Amplía las pruebas de humo de la Home (sin base de datos, patrón de la spec 001):

| Prueba | Espera |
|---|---|
| La Home responde | `200`, `Content-Type: text/html` |
| Los 4 bloques presentes | Marcadores de cabecera, métricas (3), accesos y actividad en el HTML |
| Un solo `h1` | El HTML contiene exactamente un `<h1` |
| Actividad — estado normal | Con filas, el HTML muestra las filas de ejemplo |
| Actividad — estado vacío | Con lista vacía, el HTML muestra el marcador de estado vacío |
| Integridad de tokens | `tests/test_tokens_canonicos.py` sigue en verde |
