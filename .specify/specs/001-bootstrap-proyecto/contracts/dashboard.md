# Contrato: `GET /`

**Spec**: [spec.md](../spec.md) | **Requisitos**: FR-013, FR-016, FR-019, FR-021, FR-022

Tablero de demostración. Fija el sistema visual definitivo de Realtor con datos
de ejemplo. Público, sin autenticación.

## Petición

```http
GET / HTTP/1.1
```

Sin parámetros, sin cabeceras requeridas, sin cuerpo.

## Respuesta

### 200 OK

`Content-Type: text/html; charset=utf-8`

Página HTML completa renderizada en servidor, extendiendo `base.html`.

## Composición obligatoria

| Elemento | Origen | Requisito |
|---|---|---|
| Navegación lateral | `components/_sidebar.html` | FR-013, FR-019 |
| Barra superior | `components/_navbar.html` | FR-013 |
| Exactamente **3** tarjetas de métrica | `components/_tarjeta_metrica.html` | FR-013 |
| Zona de mensajes efímeros | `base.html`, `#flash-zone` | FR-019 |

## Datos de ejemplo (D-006)

Valores fijos en la plantilla. Sin consulta a base de datos: `GET /` **no**
depende de la disponibilidad de la base de datos.

| Etiqueta | Valor | Icono |
|---|---|---|
| Propiedades activas | 12 | `building-2` |
| Inquilinos | 28 | `users` |
| Ingresos del mes | $24,500 | `wallet` |

Los tres iconos pertenecen al conjunto de FR-017. La spec 002 sustituye estos
valores por datos reales.

## Reglas del contrato

1. **Cero peticiones externas** (SC-005, FR-016). Estilos, HTMX e iconos se
   sirven desde `/static`. Verificable en el panel de red del navegador.

2. **Iconos incrustados** (FR-017): SVG inline vía la macro `icon()`, heredando
   color con `currentColor`. Ni webfonts, ni emojis, ni `<img>` externo.

3. **Sin dependencia de base de datos**: la página renderiza aunque la base de
   datos esté caída. Diagnosticar eso es tarea de `/health`.

4. **Renderizado en servidor** (Principio III de frontend): la página llega
   compuesta. Sin framework SPA ni JS custom complejo.

## Comportamiento responsive (FR-021)

Desktop-first, media queries con `max-width`.

| Ancho | Navegación lateral | Tarjetas |
|---|---|---|
| ≥ 1024px | Fija, visible | 3 columnas |
| 640px – 1023px | Colapsada a menú accionable | Reflujo |
| < 640px | Colapsada a menú accionable | 1 columna, padding reducido |

Sin desbordamiento horizontal en ningún ancho. Verificado en 360, 640, 1024 y
1920px (SC-004).

## Accesibilidad (FR-022)

- Foco visible en todo elemento accionable. Nunca `outline: none` sin reemplazo.
- `aria-current` en la sección activa de la navegación.
- `aria-expanded` y `aria-label` en el botón de menú.
- Botones con `<button>`, enlaces con `<a>`. Prohibido `<div onclick>`.
- Contraste mínimo AA.

## Registro (D-005)

| Evento | Nivel |
|---|---|
| Entrada a `GET /` | `INFO` |

## Cobertura de pruebas

| Prueba | Espera |
|---|---|
| Tablero responde | `200`, `Content-Type: text/html` |
| Tablero renderiza | El cuerpo contiene los marcadores de sidebar y las 3 tarjetas |

La prueba no requiere base de datos, coherente con la regla 3.
