# Modelo de Datos — Fase 1: Bootstrap del Proyecto

**Spec**: [spec.md](./spec.md) | **Plan**: [plan.md](./plan.md) | **Fecha**: 2026-07-15

## Resumen

**Esta spec no introduce entidades de dominio ni tablas.** No es una omisión: es
el alcance declarado. Las entidades de negocio (Propiedad, Inquilino, Contrato,
Pago) llegan a partir de la spec 002, y `app/modules/` queda deliberadamente
vacío (FR-001, D-008).

En consecuencia, **no hay modelos SQLAlchemy en esta spec**. La única entidad con
persistencia es la tabla de versión que Alembic gestiona por su cuenta.

Lo que sigue documenta los tres elementos con estado que sí existen — todos de
infraestructura.

---

## 1. Configuración de entorno

Valores que el sistema necesita para operar. Se proveen desde fuera del control
de versiones (FR-004) y se validan al arrancar (FR-003).

**Implementación**: clase `Settings(BaseSettings)` en `app/config.py`, con
`model_config = SettingsConfigDict(env_file=".env")`. Instancia única a nivel de
módulo, importada donde se necesite.

| Campo | Tipo | Requerido | Defecto | Descripción |
|---|---|---|---|---|
| `database_url` | `PostgresDsn` | Sí | — | Pooler en modo transacción (puerto 6543). Solo runtime |
| `database_url_direct` | `PostgresDsn` | Sí | — | Conexión directa (puerto 5432). Solo Alembic |
| `app_env` | `Literal["local", "staging", "production"]` | No | `"local"` | Entorno de ejecución |
| `log_level` | `Literal["DEBUG", "INFO", "WARNING", "ERROR"]` | No | `"INFO"` | Nivel global de registro (D-005) |

**Reglas de validación**:

- `database_url` y `database_url_direct` no tienen defecto: su ausencia hace
  fallar el arranque de inmediato con el nombre del campo (FR-003). Es el
  comportamiento nativo de pydantic-settings ante un campo requerido.
- `PostgresDsn` valida la forma de la URL. No valida que la base de datos
  responda — de eso se encarga `/health` (FR-008).
- `app_env` y `log_level` son `Literal`, no `str`: un valor inválido falla al
  arrancar en vez de degradar en silencio. Cumple el Principio V, que prohíbe
  strings mágicos para estados.

**Ciclo de vida**: se lee una vez al importar el módulo. Sin recarga en caliente.

**Nota de seguridad**: la instancia nunca se registra en logs ni se serializa en
respuestas — contiene credenciales (FR-010, FR-009).

---

## 2. Versión de esquema

Marca que registra hasta qué migración fue evolucionada la base de datos.

**Implementación**: tabla `alembic_version`, gestionada **íntegramente por
Alembic**. El proyecto no la declara, no la consulta y no la modela.

| Aspecto | Valor |
|---|---|
| Tabla | `alembic_version` (una fila, una columna `version_num`) |
| Valor inicial | Identificador de la revisión baseline |
| Contenido de la baseline | Vacío: `upgrade()` y `downgrade()` con `pass` (FR-012) |
| Quién la crea | Alembic, en el primer `alembic upgrade head` |

**Transición de estado**:

```
(sin esquema)  --alembic upgrade head-->  baseline
     ^                                       |
     +-------- alembic downgrade base -------+
```

Reaplicar `upgrade head` sobre la baseline no produce cambios (FR-012), porque
Alembic compara la revisión registrada contra la cabeza y no hace nada si
coinciden.

**Por qué una baseline vacía**: su función es dar a la spec 002 una revisión
padre sobre la que encadenar. Ver la sesión de clarificación y D-002.

---

## 3. Estado de salud

Lectura instantánea que combina la disponibilidad de la aplicación y la de la
base de datos.

**Implementación**: schema Pydantic `SaludOut` en `app/main.py`. **No se
persiste**: se construye por petición y se descarta.

```python
class SaludOut(BaseModel):
    """Estado de salud de la aplicación y su base de datos."""

    model_config = ConfigDict(frozen=True)

    status: Literal["ok", "error"]
    db: Literal["ok", "error"]
```

| Campo | Tipo | Descripción |
|---|---|---|
| `status` | `Literal["ok", "error"]` | Veredicto global. `"error"` si algún componente falla |
| `db` | `Literal["ok", "error"]` | Resultado del `SELECT 1` con plazo de 3s (D-004) |

**Combinaciones alcanzables**:

| `status` | `db` | HTTP | Cuándo |
|---|---|---|---|
| `ok` | `ok` | `200` | El `SELECT 1` respondió dentro del plazo |
| `error` | `error` | `503` | El `SELECT 1` falló, o venció el plazo de 3s |

`{"status": "ok", "db": "error"}` **no es alcanzable**: si la base de datos falla,
el veredicto global es `error` por definición. La aplicación no se considera sana
con una dependencia caída — es justo lo que FR-009 pide comunicar.

**Restricciones**:

- `frozen=True` (Principio IV).
- `Literal` en vez de `str`: prohíbe strings mágicos (Principio V).
- Nunca incluye credenciales, cadenas de conexión ni trazas (FR-009).

---

## Contrato diferido: tarjeta de propiedad

`_card_propiedad.html` se entrega como esqueleto (FR-020a) porque renderiza una
entidad que esta spec no define. El esqueleto **documenta el contrato de datos
que espera**, para que la spec 002 lo complete sin rediseñarlo:

| Variable esperada | Tipo | Propósito |
|---|---|---|
| `propiedad.direccion` | texto | Título de la tarjeta |
| `propiedad.estado` | enumerado | Alimenta `_badge_estado.html` |
| `propiedad.renta_mensual` | decimal | Cifra destacada |

**Este contrato es indicativo, no normativo.** La spec 002 es la autoridad sobre
la forma real de la entidad Propiedad y puede modificarlo. Se registra aquí para
dar forma al esqueleto, no para fijar el dominio por anticipación — algo que el
Principio III prohíbe.
