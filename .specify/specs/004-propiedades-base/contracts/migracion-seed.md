# Contrato: Evolución de esquema + seed de propiedades

**Spec**: [spec.md](../spec.md) | **Requisitos**: FR-002, FR-005 a FR-009, FR-G-001 a FR-G-008

La migración que crea la tabla `propiedades` y siembra las 10 propiedades de
Miami. No es una interfaz HTTP: el «contrato» es el comportamiento observable de
`alembic upgrade`/`downgrade` y el estado que dejan en la base de datos.

## Entradas

| Fuente | Rol |
|---|---|
| Base de datos PostgreSQL (session pooler, 5432) | Destino de la evolución y el seed |
| Revisión baseline `b616af20a429` | Revisión padre sobre la que encadena |

Sin red externa. Sin fechas enviadas desde Python.

## `upgrade()` — qué DEBE producir

1. **Crear el tipo enum `estado_propiedad`** una sola vez, vía el
   `op.create_table(...)` (creación implícita, `create_type` por defecto). Sin
   `CREATE TYPE` explícito en paralelo (FR-G-001).
2. **Crear la tabla `propiedades`** con las columnas de `data-model.md`,
   `timestamptz` server-side en los timestamps, PK `id` y UNIQUE
   `(titulo, direccion, ciudad)`.
3. **Crear la función y el trigger `BEFORE UPDATE`** que fija `updated_at = now()`
   (D-004).
4. **Sembrar 10 propiedades de Miami** con SQL parametrizado enlazado:

   ```python
   op.get_bind().execute(
       sa.text(
           "INSERT INTO propiedades (id, titulo, direccion, ciudad, "
           "precio_mensual, habitaciones, banos, area, estado, imagen) "
           "VALUES (CAST(:id AS uuid), :titulo, :direccion, :ciudad, "
           ":precio, :hab, :banos, :area, :estado, :imagen) "
           "ON CONFLICT (titulo, direccion, ciudad) DO UPDATE SET "
           "precio_mensual = EXCLUDED.precio_mensual, estado = EXCLUDED.estado, "
           "imagen = EXCLUDED.imagen"
       ),
       parametros,
   )
   ```

   - `op.get_bind().execute(sa.text(...), params)`, **nunca** `op.execute(sql,
     params)` (FR-G-002).
   - `CAST(:id AS uuid)`, **nunca** `:id::uuid` (FR-G-003).
   - `ON CONFLICT (titulo, direccion, ciudad) DO UPDATE` (FR-G-007).
   - El `DO UPDATE` **no** toca `created_at`; `updated_at` lo fija el trigger.
   - **No** se envían `created_at` / `updated_at` (FR-G-008).

## `downgrade()` — DEBE ser real (FR-G-006)

En orden inverso: dropear el trigger, la función, la tabla y **el tipo enum**
(PostgreSQL no lo borra al dropear la tabla). Nunca `pass`.

## Postcondiciones verificables

| Condición | Criterio |
|---|---|
| `alembic upgrade head` sobre `public` limpio termina en verde, sin `stamp` | SC-001 |
| Existen **exactamente 10** propiedades de Miami | SC-002 |
| Reejecutar el `INSERT ... ON CONFLICT` mantiene la cardinalidad en 10 | SC-002 |
| El 100 % tiene estado del catálogo e imagen local | SC-003, FR-009 |
| Ciclo upgrade → downgrade → upgrade en verde | SC-004 |
| Sin errores *naive vs aware* | SC-005 |
| El enum no choca por doble declaración | SC-008 |

## Recuperación (FR-G-005)

Ante historial inconsistente o revisión inexistente: `DROP SCHEMA public
CASCADE; CREATE SCHEMA public;` + `alembic upgrade head`. **Nunca** `alembic
stamp`. ⚠️ El reset borra también las tablas ajenas de la instancia; usar
esquema/instancia dedicada (D-009).

## Cobertura de pruebas

| Prueba | Espera |
|---|---|
| Estado fuera del catálogo | Rechazado por el Enum/validación (US2) |
| Seed ejecutado 2× | Cardinalidad estable en 10 (SC-002) |
| Ciclo upgrade→downgrade→upgrade | Éxito, downgrade real (SC-004) |
| Timestamps | `timestamptz`, sin naive/aware (SC-005) |
