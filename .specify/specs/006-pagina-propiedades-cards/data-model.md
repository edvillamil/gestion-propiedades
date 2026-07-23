# Data Model — Página de Propiedades en Cards

**Spec**: [spec.md](./spec.md) | **Plan**: [plan.md](./plan.md)

Esta feature **no** crea ni modifica entidades persistidas. Consume en lectura la
entidad existente `Propiedad` (spec 004) e introduce un **DTO de presentación**
para la vista.

## Entidad consumida (existente): `Propiedad`

Definida en `app/modules/propiedades/models.py`. Campos relevantes para la card:

| Campo | Tipo | Uso en la card |
|---|---|---|
| `titulo` | `str` | Título de la card |
| `direccion` | `str` | Subtítulo/dirección |
| `precio_mensual` | `Decimal` | Se formatea a `"$1,200/mes"` |
| `habitaciones` | `int` | Nº de habitaciones |
| `banos` | `int` | Nº de baños |
| `area` | `int` | Se formatea a `"120 m²"` |
| `estado` | `EstadoPropiedad` | Se mapea a variante + etiqueta de píldora |
| `imagen` | `str` | Ruta de imagen; vacío → marcador |

`ciudad` existe en la entidad pero no se muestra en la card (fuera de los ocho
campos requeridos). No se altera la entidad ni sus migraciones.

## DTO de presentación (nuevo): `PropiedadCard`

Pydantic **frozen**, en `app/modules/propiedades/schemas.py`. Es el **contrato de
contexto** que recibe la plantilla (una card por elemento). Todos sus campos son
strings/bools listos para interpolar: la plantilla no formatea ni decide nada.

| Campo | Tipo | Origen / regla |
|---|---|---|
| `titulo` | `str` | `Propiedad.titulo` |
| `direccion` | `str` | `Propiedad.direccion` |
| `habitaciones` | `int` | `Propiedad.habitaciones` |
| `banos` | `int` | `Propiedad.banos` |
| `area` | `str` | `f"{area} m²"` |
| `precio` | `str` | `f"${miles(precio_mensual)}/mes"` (sin decimales) |
| `estado_etiqueta` | `str` | valor del estado capitalizado (p. ej. `Disponible`) |
| `estado_variante` | `str` | mapeo D-005: exito/acento/advertencia/neutro |
| `imagen` | `str` | `Propiedad.imagen` (ruta, puede ir vacía) |
| `tiene_imagen` | `bool` | `bool(imagen.strip())` — `False` ⇒ marcador server-side |

### Mapeo estado → (variante, etiqueta)

| `EstadoPropiedad` | variante | etiqueta |
|---|---|---|
| `disponible` | `exito` | Disponible |
| `rentada` | `acento` | Rentada |
| `mantenimiento` | `advertencia` | Mantenimiento |
| `inactiva` | `neutro` | Inactiva |

### Reglas de construcción

- La construcción vive en `_a_card(propiedad: PropiedadOut) -> PropiedadCard`
  (función pura, testeable sin base).
- `listar_para_cards(sesion)` = `listar_propiedades(sesion)` mapeado con `_a_card`,
  conservando el orden que provee el repositorio (por título).
- Sin estado ni transiciones nuevas: es un proyección de solo lectura.
