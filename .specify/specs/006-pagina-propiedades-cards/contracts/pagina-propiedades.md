# Contrato — Ruta y render de la página de propiedades

**Spec**: [spec.md](../spec.md) | **Requisitos**: FR-001 a FR-012

No es una API HTTP con cuerpo JSON: el «contrato» es el comportamiento de la ruta
server-rendered y el contrato de contexto que recibe la plantilla.

## `GET /propiedades` (server-rendered)

- **Entrada**: petición GET; sesión de base inyectada (`SesionDep`).
- **Proceso**: `listar_para_cards(sesion)` → obtiene propiedades reales
  (servicio + repositorio) y las proyecta a `PropiedadCard`.
- **Salida**: HTML de la página dentro del layout base, con `seccion_activa =
  "propiedades"`.

| Situación | Cuerpo | HTTP |
|---|---|---|
| Base con N propiedades | grid con N cards | `200` |
| Base sin propiedades | bloque de estado vacío (sin grid) | `200` |
| Propiedad con `imagen` vacía | su card muestra el marcador de imagen | `200` |

## Contrato de contexto de la plantilla

La ruta pasa al template:

```
{
  "propiedades": Sequence[PropiedadCard],   # una card por elemento
  "seccion_activa": "propiedades",
}
```

`PropiedadCard` (ver [data-model.md](../data-model.md)): `titulo`, `direccion`,
`habitaciones`, `banos`, `area` (str), `precio` (str), `estado_etiqueta`,
`estado_variante`, `imagen`, `tiene_imagen`. La plantilla **no** formatea ni
consulta datos; solo interpola.

## Card — datos visibles (FR-004)

Cada card muestra, en este orden visual: **imagen** dominante arriba (o marcador
si `tiene_imagen` es `False`), y debajo: **título**, **dirección**, **nº de
habitaciones**, **nº de baños**, **área** (`m²`), **precio** (`$…/mes`) y la
**píldora de estado** (variante + etiqueta, vía `_badge_estado.html`).

## Comportamiento responsive (FR-006)

| Viewport | Columnas |
|---|---|
| ≥ 1024px (desktop) | 3 |
| 640px – 1023.98px (tablet) | 2 |
| ≤ 639.98px (phone) | 1 |

## Navegación (FR-007)

- El enlace «Propiedades» del sidebar apunta a `/propiedades` (ya no `#`).
- En la página, esa entrada queda activa: clase `sidebar__enlace--activo` y
  `aria-current="page"`.

## Cobertura de pruebas

| Prueba | Espera | Trazas |
|---|---|---|
| `_a_card` (pura) | formatea precio/área y mapea estado→variante/etiqueta; `tiene_imagen` correcto | SC-002 |
| `listar_para_cards` (integración) | una card por propiedad real; se salta sin base | SC-001 |
| Render `GET /propiedades` (con cards inyectadas) | N cards, datos visibles correctos | SC-001, SC-002 |
| Render estado vacío (sin propiedades) | bloque vacío, sin grid, `200` | SC-005 |
| Render imagen faltante (`tiene_imagen=False`) | marcador en el área de imagen | SC-002 |
| Navegación sidebar | enlace `href="/propiedades"` y entrada activa en la página | SC-004 |
| Integridad de tokens | `test_tokens_canonicos.py` en verde | SC-UI-001 |
