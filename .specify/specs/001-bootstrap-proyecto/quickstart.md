# Quickstart — Bootstrap del Proyecto

**Spec**: [spec.md](./spec.md) | **Plan**: [plan.md](./plan.md)

Cómo dejar Realtor corriendo desde un clon limpio. Objetivo: **menos de 10
minutos y 3 comandos** (SC-001).

> Este documento describe el estado del repositorio **al terminar** la spec 001.
> Durante la implementación aún no aplica.

## Requisitos previos

| Requisito | Notas |
|---|---|
| `uv` instalado | Único gestor permitido (Principio IV). Prohibido `pip`, `poetry`, `conda` |
| Credenciales de Supabase | Proyecto PostgreSQL 13+ con sus dos URLs |

**No hace falta instalar Python 3.13 a mano**: `uv` lo descarga solo si falta,
según `.python-version`.

**No hace falta compilador de C++**: todas las dependencias tienen wheels para
3.13. Si aparece un error de *Microsoft Visual C++ 14.0 or greater is required*,
el entorno está resolviendo contra la versión de Python equivocada — ver
[research.md](./research.md), D-002.

## Configuración

Copia el archivo de ejemplo y rellena tus credenciales:

```bash
cp .env.example .env
```

| Variable | Puerto | Uso | Ejemplo |
|---|---|---|---|
| `DATABASE_URL` | **6543** | Runtime. Pooler en modo transacción | `postgresql+asyncpg://postgres.<ref>:<pwd>@<host>:6543/postgres` |
| `DATABASE_URL_DIRECT` | **5432** | Solo Alembic. Conexión directa | `postgresql+asyncpg://postgres.<ref>:<pwd>@<host>:5432/postgres` |
| `APP_ENV` | — | `local`, `staging` o `production`. Defecto: `local` | `local` |
| `LOG_LEVEL` | — | `DEBUG`, `INFO`, `WARNING` o `ERROR`. Defecto: `INFO` | `INFO` |

> **No las intercambies.** El pooler no sirve para migraciones y la conexión
> directa no sirve para runtime: agota el cupo de conexiones. Ver D-003.

`.env` está en `.gitignore` y nunca se versiona (FR-004).

## Los 3 comandos

```bash
uv sync                                    # 1. Instala dependencias
uv run alembic upgrade head                # 2. Aplica la línea base
uv run uvicorn app.main:app --reload       # 3. Levanta el servidor
```

Servidor en `http://127.0.0.1:8000`.

## Verificación

```bash
curl http://127.0.0.1:8000/health
```

Esperado — `200 OK`:

```json
{"status": "ok", "db": "ok"}
```

Si obtienes `503` con `{"status": "error", "db": "error"}`, la aplicación está
viva pero no alcanza la base de datos: revisa `DATABASE_URL` en tu `.env`. Esa
distinción es justo la razón de existir del endpoint.

Abre `http://127.0.0.1:8000/` y deberías ver el tablero con la navegación lateral
y 3 tarjetas de métrica. Reduce el ancho de la ventana por debajo de 1024px: la
navegación colapsa a menú.

## Puertas de calidad

Las cuatro deben pasar antes de abrir revisión (SC-006, <2 minutos en total):

```bash
uv run ruff check .            # Estilo
uv run ruff format --check .   # Formato
uv run mypy --strict app/modules/   # Tipado
uv run pytest                  # Pruebas de humo
```

> `mypy --strict app/modules/` pasa **en vacío** al cerrar esta spec: la carpeta
> está vacía a propósito (FR-001). Cobra sentido con la spec 002. Ver D-009.

Las pruebas no requieren base de datos ni red: sustituyen la sesión (D-010).

## Problemas frecuentes

| Síntoma | Causa | Solución |
|---|---|---|
| `Microsoft Visual C++ 14.0 or greater is required` | Resolviendo contra Python 3.14, sin wheels | Verifica que `.python-version` diga `3.13`. Ver D-002 |
| `prepared statement "__asyncpg_stmt_x__" does not exist` | Prepared statements activos contra el pooler | Verifica `statement_cache_size=0` en `database.py`. Ver D-003 |
| Falla al arrancar nombrando un campo | Falta una variable en `.env` | Compara tu `.env` con `.env.example` (FR-003) |
| `alembic upgrade head` se cuelga o rechaza | Usando el pooler (6543) para migrar | Alembic debe usar `DATABASE_URL_DIRECT` (5432) |
