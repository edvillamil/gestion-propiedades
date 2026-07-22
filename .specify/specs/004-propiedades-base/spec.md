# Especificación de Feature: Base Inicial de Propiedades

**Rama**: `004-propiedades-base`

**Creada**: 2026-07-19

**Estado**: Borrador

**Entrada**: Prompt del usuario `004-propiedades-base.specify.prompt.md` — habilitar
la base de datos fundacional del dominio «propiedades» con una carga inicial
idempotente de 10 propiedades de Miami, catálogo cerrado de estados y
evoluciones de esquema reversibles y seguras.

## Contexto y Objetivo

El tablero muestra métricas de ejemplo porque **no existe ninguna fuente de datos
de propiedades** en el sistema: hasta la spec 003, `app/modules/` está vacío y la
base de datos solo tiene la línea base de esquema. Esta iniciativa es
**fundacional del dominio**: crea la entidad Propiedad, su estructura persistente,
su catálogo de estados y una carga inicial reproducible, para que las features
posteriores (listado, alta, búsqueda, dashboard real) se apoyen en datos que ya
existen.

Es una spec de **backend y datos**, no de presentación: no añade endpoints,
vistas ni templates, y **no toca el sistema visual**. Su valor es dejar el
dominio «propiedades» en pie, con datos realistas, de forma que el producto deje
de operar con métricas en cero.

Dos fuentes rigen esta spec y **no se reabren aquí**, solo se obedecen:

- **`.specify/memory/constitution.md`** — el stack obligatorio (SQLAlchemy 2.x
  async, Pydantic v2, Alembic, vertical slice), el Principio VIII (tokens) y el
  Principio VI (idioma español).
- **Lecciones aprendidas de migraciones** — reglas concretas sobre enums, SQL
  parametrizado, casteos a UUID, reversibilidad, idempotencia del seed y
  timestamps server-side. Se enumeran como requisitos de gobernanza técnica
  (FR-G-XXX) para que `speckit.plan` y `speckit.tasks` **no las reabran** ni
  propongan alternativas.

## Clarificaciones

### Sesión 2026-07-19

- Q: ¿De dónde sale la imagen determinista de cada propiedad (FR-008): de un
  servicio externo o de una referencia local? → A: **Referencia local
  determinista.** El campo `imagen` guarda una ruta servida por el propio
  sistema, derivada de una semilla estable por propiedad (p. ej. su
  identificador). **Cero dominios externos**, coherente con la regla del
  proyecto (specs 001/003). Sigue siendo determinista y reproducible entre
  ejecuciones.

## Escenarios de Usuario y Pruebas *(obligatorio)*

### Historia de Usuario 1 - Disponer de una base de propiedades realista (Prioridad: P1)

Una persona del equipo aplica la evolución de esquema sobre una base de datos
limpia y, en un solo paso, obtiene el dominio «propiedades» creado y cargado con
**10 propiedades de Miami** con todos sus atributos de negocio. Re-ejecutar la
carga no duplica nada. A partir de aquí, el producto opera con datos realistas.

**Por qué esta prioridad**: es el núcleo de la feature y lo que la hace
fundacional. Sin la entidad y su carga, ninguna feature posterior de dominio
tiene sobre qué apoyarse. Entregado solo esto, el sistema ya tiene datos.

**Prueba independiente**: se prueba aplicando la evolución sobre un esquema
recién creado y verificando que existen exactamente 10 propiedades de Miami con
sus atributos, y que reaplicar la carga mantiene esa cardinalidad.

**Escenarios de aceptación**:

1. **Dado** un esquema `public` recién creado, **Cuando** se aplica la evolución
   de estructura hasta la última revisión, **Entonces** termina en verde sin
   intervención manual y la tabla de propiedades queda creada con **10** filas de
   Miami.
2. **Dado** el seed ya aplicado, **Cuando** se ejecuta **por segunda vez
   consecutiva**, **Entonces** la cardinalidad sigue siendo **exactamente 10** y
   las propiedades existentes se actualizan en sitio, sin duplicados.
3. **Dado** el conjunto de 10 propiedades, **Cuando** se inspecciona cada una,
   **Entonces** tiene todos los atributos de negocio (título, dirección, ciudad,
   precio mensual, habitaciones, baños, área, estado, imagen, marcas temporales)
   con valores coherentes.
4. **Dado** el catálogo de negocio (título + dirección + ciudad), **Cuando** una
   propiedad ya existe con esa identidad, **Entonces** la carga la **actualiza**,
   no crea una nueva.

---

### Historia de Usuario 2 - Confiar en un catálogo cerrado de estados (Prioridad: P2)

Quien consume el dominio sabe que el estado de una propiedad solo puede tomar uno
de cuatro valores permitidos —disponible, rentada, mantenimiento, inactiva— y que
cualquier otro valor es rechazado por el sistema, no aceptado en silencio.

**Por qué esta prioridad**: la integridad del estado es lo que hace fiables los
reportes futuros. Depende de que la entidad exista (US1), por eso va después.

**Prueba independiente**: se prueba intentando registrar una propiedad con un
estado fuera del catálogo y verificando que se rechaza, y confirmando que las 10
iniciales están todas dentro del catálogo.

**Escenarios de aceptación**:

1. **Dado** el catálogo de estados, **Cuando** se intenta registrar una propiedad
   con un estado fuera de {disponible, rentada, mantenimiento, inactiva},
   **Entonces** el sistema lo **rechaza**.
2. **Dado** las 10 propiedades iniciales, **Cuando** se revisa su estado,
   **Entonces** **el 100 %** tiene un valor dentro del catálogo permitido.
3. **Dado** la evolución de estructura, **Cuando** se materializa el catálogo de
   estados, **Entonces** el tipo enumerado se crea **exactamente una vez**, sin
   conflicto por declaración duplicada.

---

### Historia de Usuario 3 - Evolucionar el esquema de forma segura y reversible (Prioridad: P3)

Una persona del equipo aplica y revierte la evolución de esquema en cualquier
entorno limpio, en un solo paso, sin errores por mezcla de fechas con y sin zona
horaria, y sin recurrir a atajos manuales frágiles.

**Por qué esta prioridad**: la operabilidad y reversibilidad protegen todos los
entornos (desarrollo, CI, futuro despliegue). Depende de que la evolución exista
(US1), por eso va la última.

**Prueba independiente**: se prueba ejecutando el ciclo completo
upgrade → downgrade → upgrade sobre un esquema limpio y verificando que finaliza
con éxito sin errores de zona horaria.

**Escenarios de aceptación**:

1. **Dado** un esquema limpio, **Cuando** se ejecuta el ciclo completo
   upgrade → downgrade → upgrade, **Entonces** finaliza con éxito, con
   `downgrade` real (no vacío) que revierte la estructura.
2. **Dado** la actualización completa de base de datos, **Cuando** se aplica,
   **Entonces** **no** reporta errores por fechas *naive* vs *aware*.
3. **Dado** un historial de evoluciones en estado inconsistente, **Cuando** se
   recupera, **Entonces** se hace reiniciando el esquema (`DROP SCHEMA public
   CASCADE` + `CREATE SCHEMA public`) y reaplicando desde base limpia, **nunca**
   con `alembic stamp`.

---

### Casos Límite

- **Estado fuera del catálogo**: registrar una propiedad con un estado no
  permitido debe rechazarse (no aceptarse ni normalizarse en silencio).
- **Carga sobre datos parcialmente presentes**: ejecutar la carga inicial en un
  entorno donde algunas propiedades ya existen debe completar el conjunto
  mediante upsert por clave de negocio, sin duplicar.
- **Esquema previo inconsistente**: aplicar la actualización donde el esquema
  quedó a medias se recupera reiniciando `public` y reaplicando; nunca con
  `stamp`.
- **Revisión inexistente en el historial**: si Alembic reporta una revisión que
  no existe en `alembic/versions/`, la recuperación es reset de `public` +
  `upgrade head`, **nunca** `stamp`.
- **Choque de `CREATE TYPE` con un enum preexistente**: se evita creando el enum
  **una sola vez** vía el DDL implícito de la creación de tabla, sin invocar la
  creación explícita del tipo en paralelo.
- **SQL parametrizado con casteo a UUID**: se usa `CAST(:param AS uuid)`, nunca
  la forma `:param::uuid` dentro de `sa.text`.
- **Seed ejecutado dos veces consecutivas**: cardinalidad estable en 10 y
  actualización en sitio (idempotencia por clave compuesta de negocio).
- **Diferencia de zona horaria**: los datos gestionados por la base de datos y
  los generados por la aplicación no deben mezclar *naive* y *aware*; los
  timestamps son server-side.

## Requisitos *(obligatorio)*

### Requisitos Funcionales — Dominio y datos

- **FR-001**: El sistema DEBE definir la entidad **Propiedad** con, como mínimo,
  estos atributos de negocio: **título**, **dirección**, **ciudad**, **precio
  mensual**, **habitaciones**, **baños**, **área**, **estado**, **imagen**,
  **marca temporal de creación** y **marca temporal de actualización**.
- **FR-002**: El sistema DEBE persistir la entidad Propiedad en la base de datos
  como estructura versionada por una evolución de esquema.
- **FR-003**: El **estado** de una propiedad DEBE pertenecer a un catálogo
  **cerrado** de exactamente cuatro valores: **disponible**, **rentada**,
  **mantenimiento**, **inactiva**. Cualquier otro valor DEBE rechazarse.
- **FR-004**: El sistema DEBE definir una **identidad de negocio** para el seed
  como la combinación **título + dirección + ciudad**. Esa combinación identifica
  de forma única a una propiedad a efectos de la carga.
- **FR-005**: Las **marcas temporales** de creación y actualización DEBEN ser
  gestionadas por la base de datos (server-side). La aplicación **NO DEBE** enviar
  `created_at` ni `updated_at` desde Python, ni en migraciones ni en el seed.

### Requisitos Funcionales — Carga inicial (seed)

- **FR-006**: El sistema DEBE incluir una **carga inicial** que deje **exactamente
  10 propiedades** ubicadas en **Miami, USA**, con todos sus atributos de negocio.
- **FR-007**: La carga inicial DEBE ser **idempotente por clave de negocio**
  (título + dirección + ciudad) mediante `ON CONFLICT (...) DO UPDATE`:
  re-ejecutarla nunca duplica; si la propiedad ya existe, la actualiza en sitio.
- **FR-008**: Cada propiedad inicial DEBE tener una **imagen asociada
  determinista**, derivada de un identificador estable de la propiedad (semilla
  visual reproducible entre ejecuciones): la misma propiedad produce siempre la
  misma imagen. La imagen DEBE ser una **referencia local** servida por el
  propio sistema; está **PROHIBIDO** apuntar a un dominio externo, coherente con
  la regla de cero peticiones externas del proyecto (clarificación 2026-07-19).
- **FR-009**: El **100 %** de las propiedades iniciales DEBE tener un estado
  dentro del catálogo permitido (FR-003) y una imagen asociada (FR-008).

### Requisitos Funcionales — Gobernanza técnica heredada (NO reabrir)

> Estas reglas provienen de la constitución y de lecciones aprendidas. Se
> enumeran como requisitos para que `speckit.plan` y `speckit.tasks` **no
> propongan alternativas**. Son restricciones firmes, no decisiones abiertas.

- **FR-G-001**: Cada tipo enumerado del dominio DEBE crearse **exactamente una
  vez** por evolución de estructura: lo declara la columna y lo materializa el
  DDL de creación de tabla. Está **PROHIBIDO** invocar la creación explícita del
  tipo (`CREATE TYPE`) en paralelo a su declaración en columna sin desactivar la
  creación implícita.
- **FR-G-002**: El SQL parametrizado dentro de migraciones DEBE ejecutarse con la
  conexión enlazada: `op.get_bind().execute(sa.text("..."), {...})`. Está
  **PROHIBIDO** usar `op.execute(sql, params)`.
- **FR-G-003**: Los casteos a UUID en SQL parametrizado DEBEN usar
  `CAST(:param AS uuid)`. Está **PROHIBIDO** usar la forma `::uuid` dentro de
  `sa.text`.
- **FR-G-004**: La plantilla `alembic/script.py.mako` DEBE estar **versionada en
  el repositorio** antes de generar nuevas revisiones.
- **FR-G-005**: Está **PROHIBIDO** usar `alembic stamp` como atajo ante fallos.
  Ante un historial de evoluciones inconsistente, la recuperación obligatoria es
  **reiniciar el esquema** (`DROP SCHEMA public CASCADE` + `CREATE SCHEMA
  public`) y reaplicar `alembic upgrade head` desde base limpia.
- **FR-G-006**: Las migraciones DEBEN ser **reversibles reales**: `downgrade`
  nunca puede ser `pass`.
- **FR-G-007**: El seed DEBE ser **idempotente por clave de negocio** usando
  `ON CONFLICT (...) DO UPDATE` (reafirma FR-007 como restricción técnica).
- **FR-G-008**: Los **timestamps son server-side**: NO enviar `created_at` /
  `updated_at` desde Python en migraciones ni en seed (reafirma FR-005).
- **FR-G-009**: El dominio DEBE usar **SQLAlchemy 2.x async** con `Mapped[...]` +
  `mapped_column` + `AsyncSession`. Está **PROHIBIDO** el estilo legacy (`Column`
  en clase, `Query`, sesiones síncronas).
- **FR-G-010**: Los estados de dominio DEBEN modelarse como **Enum tipado**
  (`StrEnum` + `Enum` de SQLAlchemy). Está **PROHIBIDO** usar strings mágicos.
- **FR-G-011**: Los DTO DEBEN ser **Pydantic v2** con
  `model_config = ConfigDict(frozen=True)`.
- **FR-G-012**: El código DEBE organizarse en **vertical slice** bajo
  `app/modules/propiedades/`, con `routes.py`, `schemas.py`, `models.py`,
  `repository.py`, `service.py`, `templates/` y `tests/`. La **lógica de negocio**
  vive solo en `service.py`; `routes.py` es delgado; `repository.py` solo accede a
  datos.
- **FR-G-013**: Las **entidades SQLAlchemy NO DEBEN exponerse** en respuestas
  HTTP.
- **FR-G-014**: Todo I/O DEBE usar funciones **async**; `def` síncrono solo para
  cómputo puro.
- **FR-G-015**: Cualquier **script auxiliar** de mantenimiento de base de datos
  DEBE usar el driver **asyncpg** vía `create_async_engine`. Está **PROHIBIDO**
  depender de `psycopg2` / `psycopg`.

### Requisitos Funcionales — Calidad e idioma

- **FR-016**: `ruff check` DEBE terminar **sin hallazgos** sobre el código de esta
  spec.
- **FR-017**: `mypy --strict` DEBE terminar **sin errores** en
  `app/modules/propiedades`.
- **FR-018**: Las pruebas DEBEN escribirse con **pytest + pytest-asyncio +
  httpx.AsyncClient** cuando apliquen.
- **FR-019**: Toda la documentación producida por esta spec DEBE estar **en
  español**, sin mezcla de idiomas.

### Requisitos Funcionales — Alcance excluido

- **FR-020**: Esta spec **NO DEBE** entregar endpoints HTTP, vistas, templates
  con contenido ni cambios visibles en el dashboard. La carpeta `templates/` del
  módulo puede existir como parte de la estructura del slice, pero esta spec no
  crea vistas.

### Entidades Clave

- **Propiedad**: unidad de negocio del dominio inmobiliario para alquiler
  residencial. Atributos: identificador propio, título, dirección, ciudad, precio
  mensual, habitaciones, baños, área, **estado** (del catálogo), **imagen**
  (determinista por identificador), **creación** y **actualización** (server-side).
  Identidad de negocio para el seed: título + dirección + ciudad.
- **Estado de propiedad**: catálogo **cerrado** de cuatro valores —disponible,
  rentada, mantenimiento, inactiva—, modelado como tipo enumerado. Es la única
  fuente de valores válidos para el estado.

## Gobernanza de Tokens Visuales (VTG)

**¿Esta feature modifica algún token visual canónico?** (color, espaciado,
radio, sombra o tipografía)

- [X] **No.** Es una feature de backend y datos: no toca frontend en absoluto.
- [ ] **Sí.**

- **VTG-001**: Esta spec **NO modifica, añade ni elimina** ningún token visual
  (paleta, tipografía, espaciados, radios, sombras). No toca `app.css`,
  `frontend.instructions.md` ni ningún componente.
- **VTG-002**: Como verificación objetiva, la comprobación de integridad de
  tokens de la spec 002 (`tests/test_tokens_canonicos.py`) DEBE permanecer **en
  verde** al cierre de esta spec, sin cambios en el catálogo canónico.

## Criterios de Éxito *(obligatorio)*

### Resultados Medibles

- **SC-001**: `alembic upgrade head` sobre un `public` recién creado finaliza en
  **verde**, sin intervención manual y **sin** uso de `stamp`.
- **SC-002**: La carga inicial deja **exactamente 10** propiedades de Miami y
  mantiene esa cardinalidad después de **dos ejecuciones consecutivas**.
- **SC-003**: **El 100 %** de las propiedades iniciales tiene un estado dentro del
  catálogo permitido y una imagen asociada con semilla estable.
- **SC-004**: El ciclo **upgrade → downgrade → upgrade** completo finaliza con
  éxito en **el 100 %** de las ejecuciones de validación.
- **SC-005**: La actualización completa de base de datos **no** reporta errores
  por fechas *naive* vs *aware*.
- **SC-006**: `mypy --strict` en el módulo de propiedades **no** reporta errores.
- **SC-007**: **Ningún** script auxiliar de mantenimiento usa `psycopg2` /
  `psycopg`.
- **SC-008**: La materialización del catálogo de estados **no** produce conflictos
  por declaración duplicada al aplicar la evolución de estructura.
- **SC-009**: La comprobación de integridad de tokens (spec 002) permanece **en
  verde**: cero cambios de token (verifica VTG-002).

## Supuestos

- **Base de datos gestionada**: se asume PostgreSQL en Supabase, con las dos
  rutas de conexión ya establecidas (pooler para runtime, session pooler para
  migraciones), heredadas de la spec 001.
- **Instancia no vacía**: la instancia de Supabase contiene tablas ajenas
  preexistentes (`User`, `Invoice`, `InvoiceItem`, `messages`), detectadas en la
  spec 001 (D-016). El autogenerate de Alembic podría intentar borrarlas; el plan
  DEBE filtrarlas (`include_object`/`include_name`) o trabajar sobre un esquema
  limpio. La recuperación por reset (FR-G-005) actúa sobre `public`.
- **Identificador de propiedad**: se asume un identificador propio (UUID) como
  clave primaria técnica, distinto de la identidad de negocio (título + dirección
  + ciudad) usada por el seed.
- **Imagen determinista local** (confirmado en clarificación): la imagen es una
  referencia servida por el propio sistema, derivada de una semilla estable por
  propiedad; nunca un dominio externo. El mecanismo concreto (ruta estática,
  endpoint propio o generación) corresponde al `plan.md`; esta spec exige
  determinismo, reproducibilidad y **origen local**.
- **Precio y área**: se asumen tipos numéricos apropiados para dinero y
  superficie; la precisión concreta corresponde al `plan.md`.
- **Sin autenticación**: coherente con el proyecto, el dominio no introduce
  control de acceso.

## Dependencias

- **Spec 001 (bootstrap)**: proveyó la configuración de base de datos, el engine
  async, Alembic en modo async y la línea base de esquema sobre la que esta spec
  encadena.
- **Spec 002 (blindaje de tokens)**: su comprobación de integridad debe seguir en
  verde (VTG-002, SC-009).
- **`.specify/memory/constitution.md`**: stack obligatorio y principios.
- **Instancia de PostgreSQL gestionada accesible**: requerida para aplicar la
  evolución y el seed.

## Fuera de Alcance

- **Endpoints HTTP, vistas, templates con contenido y cambios en el dashboard**
  (FR-020): llegan en features posteriores (listado, alta, búsqueda, dashboard
  real).
- **Modificar, añadir o eliminar tokens visuales**: prohibido (VTG-001).
- **Otros dominios** (inquilinos, contratos, pagos): fuera; esta spec solo crea
  el dominio propiedades.
- **Datos reales de producción**: la carga inicial son 10 propiedades de prueba
  de Miami, no un catálogo real.
