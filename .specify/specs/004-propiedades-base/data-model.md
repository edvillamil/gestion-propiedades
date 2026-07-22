# Modelo de Datos — Fase 1: Base Inicial de Propiedades

**Spec**: [spec.md](./spec.md) | **Plan**: [plan.md](./plan.md) | **Fecha**: 2026-07-19

## Resumen

Esta spec introduce la **primera entidad de dominio persistente**: `Propiedad`,
con su catálogo de estados. Vive en `app/modules/propiedades/models.py` como
modelo SQLAlchemy 2.x async (`Mapped[...]`, `mapped_column`) y se materializa en
la tabla `propiedades` mediante una migración escrita a mano.

---

## 1. EstadoPropiedad (catálogo cerrado)

Tipo enumerado con los cuatro únicos valores válidos del estado (FR-003, FR-G-010).

```python
from enum import StrEnum

class EstadoPropiedad(StrEnum):
    DISPONIBLE = "disponible"
    RENTADA = "rentada"
    MANTENIMIENTO = "mantenimiento"
    INACTIVA = "inactiva"
```

- Se materializa como tipo PostgreSQL `estado_propiedad`, creado **una sola vez**
  por el `create_table` de la migración (D-003, FR-G-001).
- Cualquier valor fuera del catálogo es rechazado por el tipo y por la validación
  del dominio (US2).

## 2. Propiedad (entidad)

| Atributo | Tipo Python / columna | Reglas |
|---|---|---|
| `id` | `Mapped[uuid.UUID]`, PK, `default=uuid4` | Identidad **técnica**. Distinta de la de negocio |
| `titulo` | `Mapped[str]`, `String(200)` | Parte de la identidad de negocio |
| `direccion` | `Mapped[str]`, `String(255)` | Parte de la identidad de negocio |
| `ciudad` | `Mapped[str]`, `String(120)` | Parte de la identidad de negocio (Miami en el seed) |
| `precio_mensual` | `Mapped[Decimal]`, `Numeric(10, 2)` | Dinero exacto, no flotante (D-007) |
| `habitaciones` | `Mapped[int]`, `Integer` | ≥ 0 |
| `banos` | `Mapped[int]`, `Integer` | ≥ 0 |
| `area` | `Mapped[int]`, `Integer` | Pies cuadrados (D-007) |
| `estado` | `Mapped[EstadoPropiedad]`, `Enum(EstadoPropiedad, name="estado_propiedad")` | Solo valores del catálogo (FR-003) |
| `imagen` | `Mapped[str]`, `String(500)` | Ruta **local** determinista; sin dominios externos (FR-008) |
| `created_at` | `Mapped[datetime]`, `timestamptz`, `server_default=func.now()` | Server-side; nunca desde Python (FR-005, D-004) |
| `updated_at` | `Mapped[datetime]`, `timestamptz`, `server_default=func.now()` + trigger | Server-side; trigger `BEFORE UPDATE` (D-004) |

**Restricciones de tabla**:

- **PK**: `id`.
- **UNIQUE `uq_propiedades_identidad_negocio`** sobre `(titulo, direccion,
  ciudad)` — la identidad de negocio (FR-004). Es el objetivo del `ON CONFLICT`
  del seed (D-005).

**Identidad de negocio vs técnica**: la PK `id` (UUID) identifica la fila a
efectos técnicos; la terna `(titulo, direccion, ciudad)` identifica la propiedad
a efectos del seed. Reejecutar la carga hace match por la terna, no por el UUID.

## 3. Timestamps server-side (D-004)

- `created_at`: lo fija `server_default=func.now()` en el `INSERT`.
- `updated_at`: lo fija `server_default=func.now()` en el `INSERT` y un **trigger
  `BEFORE UPDATE`** lo actualiza a `now()` en cada `UPDATE` —incluido el
  `ON CONFLICT DO UPDATE` del seed—.
- Ambos son `timestamptz` (aware): elimina el error *naive vs aware* (SC-005).
- La aplicación **nunca** envía estos valores (FR-005, FR-G-008).

**Función y trigger** (creados en la migración, dropeados en downgrade):

```
CREATE FUNCTION set_updated_at() RETURNS trigger ...
  NEW.updated_at := now(); RETURN NEW;
CREATE TRIGGER trg_propiedades_updated_at
  BEFORE UPDATE ON propiedades FOR EACH ROW EXECUTE FUNCTION set_updated_at();
```

## 4. Seed: las 10 propiedades de Miami

Datos de ejemplo fijos, insertados por la migración con `ON CONFLICT (titulo,
direccion, ciudad) DO UPDATE` (D-005). Todas con `ciudad = "Miami"`, estado del
catálogo e imagen local determinista.

| # | titulo (ejemplo) | estado | imagen (patrón local) |
|---|---|---|---|
| 1–10 | Propiedades de Miami con dirección distinta | uno de los 4 del catálogo | `/static/propiedades/<slug>.jpg` |

- **Cardinalidad**: exactamente 10 tras una o varias ejecuciones (SC-002).
- **Estado**: el 100 % dentro del catálogo (SC-003, FR-009).
- **Imagen**: derivada de una semilla estable por propiedad; misma propiedad →
  misma ruta (FR-008). Los archivos de imagen **no** se crean en esta spec (sin
  vistas); solo se persiste la referencia (D-006).

## Nota sobre tokens (VTG)

Esta spec **no** define ni toca tokens visuales: es dominio de datos. La entidad
`Propiedad` no tiene relación con el sistema de diseño. La comprobación de tokens
de la spec 002 permanece en verde (VTG-002, SC-009).
