# Investigación — Fase 0: Base Inicial de Propiedades

**Spec**: [spec.md](./spec.md) | **Plan**: [plan.md](./plan.md) | **Fecha**: 2026-07-19

Resuelve las decisiones técnicas del primer módulo de dominio. El prompt fijó las
restricciones de gobernanza (FR-G-001 a FR-G-015) como firmes; esta fase decide
**cómo** materializarlas, sin reabrirlas. Cada hallazgo se verificó contra el
estado real del repositorio y de Alembic.

---

## D-001: Migración escrita a mano, NO autogenerate

**Decisión**: la migración de la tabla `propiedades` y su seed se **escriben a
mano**, no con `alembic revision --autogenerate`.

**Rationale**: dos motivos, ambos verificados.

1. **Evita el peligro D-016 de raíz.** La instancia de Supabase tiene cuatro
   tablas ajenas (`User`, `Invoice`, `InvoiceItem`, `messages`, hallazgo de la
   spec 001). `autogenerate` compara `Base.metadata` contra la base de datos y
   generaría `op.drop_table()` para las cuatro. Escribir la migración a mano no
   dispara esa comparación: solo crea lo que declaramos.
2. **Control total sobre las reglas de gobernanza.** `autogenerate` no produce
   seeds con `ON CONFLICT`, ni gestiona el enum una sola vez, ni escribe un
   `downgrade` real. Escribir a mano es la única vía que cumple FR-G-001,
   FR-G-006 y FR-G-007 sin pelearse con la herramienta.

**Alternativas consideradas**:

- **Autogenerate + edición manual**: rechazada. Habría que borrar a mano los
  `drop_table` de las tablas ajenas en cada regeneración; frágil y contrario a
  D-016.

---

## D-002: Blindar `env.py` con `include_object` (defensa D-016)

**Decisión**: aun escribiendo la migración a mano, añadir un filtro
`include_object` en `alembic/env.py` que limite cualquier `autogenerate` **futuro**
a las tablas del proyecto (las de `Base.metadata`), e importar el modelo de
propiedades para que `Base.metadata` lo incluya.

**Rationale**: verificado que `env.py` hoy tiene `target_metadata = Base.metadata`
**sin** filtro. Si alguien ejecutara `autogenerate` mañana, borraría las tablas
ajenas. El filtro es barato y cierra el agujero para siempre:

```python
def include_object(object, name, type_, reflected, compare_to):
    # Solo gestionar las tablas declaradas por el proyecto; ignorar las ajenas
    # preexistentes en la instancia (D-016).
    if type_ == "table" and reflected and name not in target_metadata.tables:
        return False
    return True
```

**Nota**: para que `Base.metadata` conozca la tabla `propiedades`, `env.py` (o un
agregador de modelos) DEBE importar `app.modules.propiedades.models`. Sin ese
import, el metadata está vacío y un autogenerate futuro no vería el modelo.

**Alternativas consideradas**:

- **No tocar `env.py`** (confiar en que nadie autogenere): rechazada. Deja una
  trampa activa; el filtro la desactiva a coste casi nulo.

---

## D-003: El enum se crea una sola vez, vía el `create_table`

**Decisión**: modelar el estado como `EstadoPropiedad(StrEnum)` y en la columna
usar `sa.Enum(EstadoPropiedad, name="estado_propiedad")`. En la migración, el
**`op.create_table(...)`** materializa el tipo enum implícitamente (comportamiento
por defecto, `create_type=True`). **No** se invoca `estado.create(bind)` por
separado. En `downgrade`, tras `op.drop_table()`, se dropea el tipo enum
explícitamente (`sa.Enum(name="estado_propiedad").drop(op.get_bind())`), porque
PostgreSQL **no** elimina el tipo al borrar la tabla.

**Rationale**: cumple FR-G-001 (enum una sola vez) y el caso límite del choque de
`CREATE TYPE`. La creación implícita del `create_table` es la única declaración
del tipo; no hay una segunda en paralelo. El drop explícito en downgrade evita
que un `upgrade` posterior choque con un tipo huérfano preexistente.

**Alternativas consideradas**:

- **`sa.Enum(..., create_type=False)` + `CREATE TYPE` explícito**: rechazada.
  Es justo el patrón que FR-G-001 prohíbe (creación explícita en paralelo).

---

## D-004: Timestamps server-side con `timestamptz` y trigger

**Decisión**:

- `created_at`: `TIMESTAMP WITH TIME ZONE`, `server_default=func.now()`.
- `updated_at`: `TIMESTAMP WITH TIME ZONE`, `server_default=func.now()`, y un
  **trigger `BEFORE UPDATE`** creado en la migración que lo fija a `now()` en
  cada actualización.

La aplicación **nunca** envía fechas: ni el seed ni el modelo pasan `created_at`
/ `updated_at` desde Python (FR-G-008).

**Rationale**: `timestamptz` (aware) en ambos lados elimina la mezcla *naive* vs
*aware* (SC-005). El trigger hace que `updated_at` sea genuinamente «gestionado
por la base de datos» (FR-005), independientemente de quién actualice —incluido
el `ON CONFLICT DO UPDATE` del seed—. `downgrade` dropea el trigger y su función.

**Alternativas consideradas**:

- **`onupdate=func.now()` de SQLAlchemy sin trigger**: rechazada. Solo se dispara
  en `UPDATE` emitidos por el ORM/Core; el seed usa SQL crudo y no lo activaría.
  El trigger cubre todos los caminos.
- **`TIMESTAMP` sin zona (naive)**: rechazada. Es la causa directa del error
  *naive vs aware* que SC-005 prohíbe.

---

## D-005: Seed idempotente por clave de negocio, en SQL parametrizado enlazado

**Decisión**: la migración inserta las 10 propiedades con
`op.get_bind().execute(sa.text(SQL), params)` (FR-G-002), usando
`INSERT ... ON CONFLICT (titulo, direccion, ciudad) DO UPDATE SET ...` (FR-G-007).
Requiere una **restricción UNIQUE** sobre `(titulo, direccion, ciudad)` —la
identidad de negocio (FR-004)— creada en el mismo `create_table`. Los UUID en SQL
parametrizado, si los hay, se castean con `CAST(:param AS uuid)` (FR-G-003).

**Rationale**: es la traducción literal de las reglas del prompt. El `ON CONFLICT`
sobre la clave compuesta hace la carga idempotente (SC-002): reejecutarla
actualiza en sitio y mantiene la cardinalidad en 10. El `DO UPDATE` **no** toca
`created_at` y deja `updated_at` al trigger (D-004).

**Cómo se verifica SC-002 («dos ejecuciones consecutivas»)**: una prueba ejecuta
el mismo `INSERT ... ON CONFLICT` dos veces contra la base de datos y afirma que
el conteo sigue en 10. No depende de reejecutar Alembic (que no re-corre una
revisión ya aplicada).

**Alternativas consideradas**:

- **`op.execute(sql, params)`**: prohibida por FR-G-002.
- **`:param::uuid`**: prohibida por FR-G-003.
- **Seed en un script separado en vez de en la migración**: rechazada. El prompt
  quiere «un solo paso» (`alembic upgrade head` deja las 10, SC-001). El seed
  vive en el `upgrade()`.

---

## D-006: Imagen local determinista, sin assets en esta spec

**Decisión**: el campo `imagen` guarda una **ruta local determinista** derivada
de una semilla estable por propiedad (p. ej. `/static/propiedades/<slug>.jpg`,
donde `<slug>` deriva de la identidad de negocio). Cero dominios externos
(clarificación). Esta spec **no** crea los archivos de imagen: no hay vistas que
los rendericen; proveer los assets es de una feature de frontend futura.

**Rationale**: satisface FR-008 (local, determinista, reproducible) y SC-003 (cada
propiedad tiene una imagen con semilla estable), que se verifican por el **valor
del campo**, no por la existencia del archivo. La ruta es reproducible: la misma
propiedad produce siempre la misma cadena.

**Alternativas consideradas**:

- **URL externa tipo `picsum.photos/seed/...`**: rechazada en clarificación
  (viola la regla de cero externos).
- **Generar los archivos de imagen en el seed**: rechazada. Es trabajo de
  presentación fuera del alcance (FR-020); aquí solo se persiste la referencia.

---

## D-007: Tipos de datos de los atributos

**Decisión**:

| Atributo | Tipo |
|---|---|
| `id` | `UUID` (PK técnica, `default=uuid4`) |
| `titulo` | `String(200)` |
| `direccion` | `String(255)` |
| `ciudad` | `String(120)` |
| `precio_mensual` | `Numeric(10, 2)` (dinero) |
| `habitaciones` | `Integer` |
| `banos` | `Integer` |
| `area` | `Integer` (pies cuadrados; propiedades de Miami/US) |
| `estado` | `Enum(EstadoPropiedad)` |
| `imagen` | `String(500)` (ruta local) |
| `created_at` / `updated_at` | `timestamptz` server-side (D-004) |

**Rationale**: son los defaults convencionales que la clarificación dejó al plan.
`Numeric(10,2)` es el estándar para dinero (evita flotantes). `area` en enteros de
pies cuadrados es coherente con Miami. `banos` como entero: las 10 propiedades de
ejemplo usan enteros; si una feature futura necesita medios baños, será un cambio
trazado.

**Alternativas consideradas**:

- **`Float` para precio**: rechazada. Los flotantes no son exactos para dinero.
- **`area` en m²**: rechazada. Miami/US usa pies cuadrados por convención.

---

## D-008: `script.py.mako` ya versionado (FR-G-004 satisfecho)

**Decisión / hallazgo**: **sin trabajo pendiente.** Verificado que
`alembic/script.py.mako` ya está trackeado en git (existe desde la spec 001).
FR-G-004 se cumple sin acción; el plan solo lo confirma.

---

## D-009: Recuperación por reset de esquema, nunca `stamp`

**Decisión**: documentar en `quickstart.md` que, ante un historial de Alembic
inconsistente (revisión inexistente, esquema a medias), la recuperación es
`DROP SCHEMA public CASCADE; CREATE SCHEMA public;` + `alembic upgrade head`
desde base limpia. Está **prohibido** `alembic stamp` (FR-G-005).

**Rationale**: lo fija el prompt. El reset es seguro porque la baseline + esta
migración reconstruyen todo el esquema del proyecto. **Cuidado operativo**: el
reset borra también las tablas ajenas (`User`, etc.); en la instancia compartida
eso destruiría datos de otro proyecto. Se recomienda usar un esquema/instancia
dedicada para Realtor. Se advierte en quickstart.

**Alternativas consideradas**:

- **`alembic stamp`**: prohibida por FR-G-005.

---

## D-010: Vertical slice del módulo, sin routes/templates con contenido

**Decisión**: crear `app/modules/propiedades/` con `models.py`, `schemas.py`,
`repository.py`, `service.py`, `__init__.py` y `tests/`. **No** se crea contenido
en `routes.py` ni `templates/` (FR-020, fuera de alcance): esta spec no expone
endpoints ni vistas.

**Rationale**: cumple la estructura del Principio III (FR-G-012) para lo que esta
spec sí entrega —la capa de datos y su validación—, sin inventar endpoints que el
alcance excluye. La lógica de validación de estado y la construcción de las 10
propiedades de ejemplo viven en `service.py`; el acceso a datos en
`repository.py`; los DTO Pydantic `frozen=True` en `schemas.py`.

**Nota sobre el seed**: los datos de las 10 propiedades y el SQL de upsert viven
en la migración (D-005). `service.py`/`repository.py` proveen la capa async del
dominio para las features futuras y las pruebas; no duplican el seed.

**Alternativas consideradas**:

- **Crear `routes.py` con endpoints**: rechazada por FR-020 (fuera de alcance).
