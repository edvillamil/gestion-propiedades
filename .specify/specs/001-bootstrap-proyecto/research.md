# Investigación — Fase 0: Bootstrap del Proyecto

**Spec**: [spec.md](./spec.md) | **Plan**: [plan.md](./plan.md) | **Fecha**: 2026-07-15

Este documento resuelve las incógnitas técnicas previas al diseño. Cada decisión
se verificó ejecutando el resolutor de dependencias real contra el entorno de la
máquina, no por inspección de documentación.

---

## D-001: Versión de Python del proyecto

**Decisión**: Fijar el suelo en **Python 3.13** (`requires-python = ">=3.13"`) y
alinear `.python-version` a `3.13`. Esto exige **modificar el andamiaje actual**,
que viene apuntando a 3.14.

**Contexto del conflicto**: el repositorio llegó a esta spec con una
contradicción heredada de la plantilla inicial:

| Fuente | Valor | Origen |
|---|---|---|
| `spec.md` / petición original | Python 3.13, `ruff target py313` | Esta spec |
| Constitución v1.0.0, Principio IV | Python **3.13+** | Documento rector |
| `pyproject.toml` | `requires-python = ">=3.14"` | Plantilla `uv init` |
| `.python-version` | `3.14` | Plantilla `uv init` |
| Intérprete instalado | 3.14.6 (único) | Máquina de desarrollo |

**Rationale**: la investigación D-002 demuestra que el juego de dependencias que
la spec fija **no es instalable en 3.14** sin romper sus propios rangos de
versión. En 3.13 instala limpio y sin compilador. Además, 3.13 es lo que dicen
tanto la spec como la constitución; el 3.14 del andamiaje nunca fue una decisión
del proyecto, sino el valor por defecto de `uv init` en esta máquina. No hay
tensión real con la constitución: `">=3.13"` es exactamente su Principio IV.

`.python-version` se baja a `3.13` para que el intérprete de desarrollo coincida
con el suelo declarado y las puertas de calidad se ejecuten sobre la versión que
el proyecto promete soportar. `uv` descarga 3.13 automáticamente (verificado:
`uv venv -p 3.13` funcionó sin intervención).

**Alternativas consideradas**:

- **Subir el proyecto a 3.14** (`requires-python = ">=3.14"`, `ruff target
  py314`): rechazada. Obliga a subir `asyncpg` a `~=0.31.0` y `pydantic` a la
  línea 2.46, contradiciendo los rangos que la spec fija de forma explícita.
  Sería cambiar la spec para acomodar un valor por defecto accidental.
- **Dejar `requires-python = ">=3.14"` con `ruff target py313`**: rechazada. Es
  incoherente — declara soportar solo 3.14+ mientras el linter valida contra
  3.13. Ruff infiere su target de `requires-python` cuando no se fija, y tenerlos
  en desacuerdo desactiva silenciosamente comprobaciones.
- **Mantener `.python-version = 3.14` con suelo `>=3.13`**: rechazada, aunque es
  técnicamente válida (declarar 3.13 como mínimo y desarrollar en 3.14). Falla
  por D-002: en 3.14 las dependencias no instalan, así que el entorno de
  desarrollo sería inviable.

---

## D-002: Compatibilidad de las dependencias fijadas (hallazgo bloqueante)

**Decisión**: Conservar **todos los rangos de dependencias tal como los fija la
spec**, sin modificar ninguno. Son correctos — en Python 3.13.

**Rationale**: se verificó por ejecución, no por lectura. El criterio de
aceptación 1 de la spec (`uv sync` instala sin errores) **habría fallado** en el
entorno actual (3.14). Dos bloqueos independientes:

**1. `asyncpg~=0.30.0` no tiene wheels para 3.14.**
El rango `~=0.30.0` significa `>=0.30.0, <0.31.0`, lo que excluye 0.31.0 — la
primera versión con wheels para 3.14. Al no hallar wheel, `uv` recurre a
compilar desde fuente y falla:

```
error: Microsoft Visual C++ 14.0 or greater is required.
```

**2. `pydantic~=2.10.0` arrastra `pydantic-core==2.27.2`, sin wheels para 3.14.**
Mismo modo de fallo. `pydantic-core` es una extensión en Rust; sin wheel
requiere cadena de compilación de Rust.

**Verificación en 3.13** — las 13 dependencias de la spec, solo wheels, sin
compilador:

```
uv pip install -r <deps de la spec> --only-binary :all:   → OK
```

**Alternativas consideradas**:

- **Subir `asyncpg` a `~=0.31.0` y `pydantic` a `~=2.46`**: rechazada. Resuelve
  el síntoma modificando dos decisiones explícitas de la spec, cuando la causa
  real es el intérprete del andamiaje. Ver D-001.
- **Instalar Microsoft C++ Build Tools**: rechazada. Impone una dependencia
  pesada de entorno a cada persona del equipo y a CI, para compilar desde fuente
  lo que existe precompilado en 3.13. Viola SC-001 (arranque en menos de 10
  minutos, máximo 3 comandos).
- **Permitir compilación desde fuente y aceptar la lentitud**: rechazada. No es
  cuestión de lentitud: falla en seco sin compilador.

---

## D-003: Estructura del engine async contra el pooler gestionado

**Decisión**: Un único `AsyncEngine` creado en `app/database.py` sobre
`DATABASE_URL` (pooler en modo transacción, puerto 6543) con
`statement_cache_size=0` y `prepared_statement_cache_size=0` en
`connect_args`, y `ssl="require"`. Alembic usa una conexión aparte contra
`DATABASE_URL_DIRECT` (puerto 5432).

**Rationale**: el pooler en modo transacción multiplexa varias sesiones de
cliente sobre una misma conexión de servidor y no garantiza que dos sentencias
consecutivas viajen por la misma conexión física. Los prepared statements de
asyncpg son estado ligado a la conexión: si sobreviven al cambio, aparecen
errores del tipo `prepared statement "__asyncpg_stmt_x__" does not exist`. Por
eso se desactiva la caché en ambos niveles (asyncpg y el dialecto de
SQLAlchemy). Las migraciones exigen DDL y sesión estable, de ahí la conexión
directa. Esta separación ya es normativa en las instrucciones de base de datos
del repositorio.

**Alternativas consideradas**:

- **Usar la conexión directa también en runtime**: rechazada. Agota el cupo de
  conexiones del proveedor gestionado y contradice las instrucciones de base de
  datos, que lo prohíben de forma explícita.
- **`NullPool` en el engine**: rechazada por innecesaria. El pooling ya ocurre
  del lado del servidor; el pool por defecto de SQLAlchemy sobre el pooler es
  adecuado y desactivar la caché de sentencias basta para la corrección.

---

## D-004: Verificación de salud y su contrato de fallo

**Decisión**: `GET /health` ejecuta `SELECT 1` con `asyncio.timeout(3)`. Éxito →
`200` con `{"status": "ok", "db": "ok"}`. Fallo o vencimiento del plazo → `503`
con `{"status": "error", "db": "error"}`. El endpoint captura la excepción, la
registra con `logger.warning` y devuelve el cuerpo tipado; nunca propaga la
traza al cliente.

**Rationale**: fijado por clarificación (sesión 2026-07-15) e integrado en
FR-009. El plazo de 3 segundos deriva de SC-002 (reportar el fallo en menos de
5 segundos) y deja margen para la serialización. Sin plazo explícito, una base
de datos que acepta la conexión TCP pero no responde dejaría la petición colgada
hasta el tiempo de espera del cliente — justo el caso límite que la spec
enumera.

**Nota sobre el modelado**: `503` se devuelve construyendo la respuesta con un
código explícito, **no** lanzando `HTTPException`. El Principio V exige
`HTTPException` o *un modelo de error tipado bien definido*; aquí el cuerpo de
error tiene la misma forma que el de éxito por decisión de contrato (FR-009), lo
que un `HTTPException` —que serializa a `{"detail": ...}`— rompería. Se usa un
schema Pydantic `SaludOut` con `status_code` explícito en la ruta.

**Alternativas consideradas**:

- **`HTTPException(503)`**: rechazada por lo anterior: produciría
  `{"detail": "..."}`, incumpliendo la forma acordada en FR-009.
- **Sin plazo**: rechazada. Incumple SC-002 y el caso límite de base de datos
  lenta.
- **Comprobación con `pool.status()` o similar**: rechazada. Informa del estado
  del pool local, no de que la base de datos responda. FR-008 exige consulta
  real.

---

## D-005: Política de logging (diferido desde la clarificación)

**Decisión**: `logging.getLogger(__name__)` con formato estructurado vía `extra`,
según las instrucciones de backend. Niveles:

- Arranque de la aplicación: un `INFO` con entorno y versión.
- `GET /health` con éxito: **`DEBUG`**, no `INFO`.
- `GET /health` con fallo: `WARNING`, con el tipo de excepción y sin la cadena
  de conexión.
- `GET /` : `INFO` a la entrada.
- Nivel global tomado de `LOG_LEVEL`, por defecto `INFO`.

**Rationale**: resuelve el punto diferido de la clarificación. La salud se
registra en `DEBUG` en éxito porque un monitor la sondea cada pocos segundos: a
`INFO` inundaría los logs y volvería inútil el registro justo cuando se
necesita, durante un incidente. El fallo sí es `WARNING` porque es excepcional y
accionable. Cumple FR-010 (registro en arranque y fallos, sin datos sensibles).

**Alternativas consideradas**:

- **`INFO` en cada salud exitosa**: rechazada por el ruido descrito.
- **Silenciar la salud por completo**: rechazada. Deja sin rastro la
  investigación de intermitencias; `DEBUG` la conserva y es activable.
- **Logging estructurado en JSON con biblioteca dedicada**: rechazada para esta
  spec. Añadiría una dependencia no justificada; el Principio IV exige
  justificar cada dependencia extra y `logging` con `extra` cumple lo que pide
  FR-010.

---

## D-006: Contenido de las tarjetas de métrica (diferido desde la clarificación)

**Decisión**: tres tarjetas fijas en la plantilla, con iconos ya presentes en el
conjunto de FR-017:

| Etiqueta | Valor | Icono |
|---|---|---|
| Propiedades activas | 12 | `building-2` |
| Inquilinos | 28 | `users` |
| Ingresos del mes | $24,500 | `wallet` |

**Rationale**: resuelve el punto diferido de la clarificación. Los valores son de
ejemplo (FR-013) y anticipan las métricas que la spec 002 hará reales. Los tres
iconos pertenecen al conjunto ya fijado, de modo que no introducen dependencias
nuevas. Quedan escritos aquí para que `/speckit-tasks` no tenga que inventarlos.

**Alternativas consideradas**:

- **Valores en `0` o marcadores tipo `--`**: rechazada. No demuestran el
  formateo de cifras ni de moneda, que es parte de lo que la tarjeta debe
  probar visualmente.
- **Calcularlos desde la base de datos**: rechazada. No hay entidades de dominio
  hasta la 002; está fuera del alcance declarado.

---

## D-007: Obtención de los iconos oficiales

**Decisión**: descargar los 13 SVG desde el repositorio oficial de Lucide en la
etiqueta estable más reciente, vía la ruta cruda de cada archivo, y guardarlos
sin alterar en `app/static/icons/`. Añadir `app/static/icons/LICENSE` con el
aviso ISC de Lucide.

**Rationale**: FR-017a exige los archivos oficiales sin regenerar su geometría, y
la licencia ISC obliga a conservar el aviso de copyright. Descargar los archivos
crudos es la vía más directa y no introduce Node ni el ecosistema npm en un
proyecto Python. Los SVG de Lucide ya usan `stroke="currentColor"`, con lo que
FR-017 (heredar color del contexto) se cumple sin modificarlos.

**Riesgo asumido**: requiere acceso a red durante la implementación, tal como
documenta el supuesto correspondiente de la spec. Si no lo hay, la tarea se
bloquea y los archivos deben depositarse a mano; **no** deben generarse.

**Alternativas consideradas**:

- **Paquete npm `lucide-static`**: rechazada. Arrastra Node y `node_modules` a
  un proyecto Python por 13 archivos estáticos.
- **Generar el markup**: prohibida por FR-017a.

---

## D-008: Ubicación del endpoint raíz y del de salud

**Decisión**: ambos se definen en `app/main.py`, sin crear un módulo bajo
`app/modules/`. `app/modules/` queda vacío con solo `__init__.py`.

**Rationale**: el Principio III ordena el código **de negocio** por feature. Ni
la salud ni el tablero de demostración son features de negocio: la salud es
infraestructura y el tablero es un armazón con datos fijos que la spec 002
reemplazará por un módulo real. Crear `app/modules/dashboard/` aquí obligaría a
inventar `service.py`, `repository.py` y `models.py` vacíos para una vista sin
dominio — anticipación que el propio Principio III prohíbe. FR-001 exige
explícitamente que la zona de módulos quede **preparada y vacía**.

**Alternativas consideradas**:

- **`app/modules/dashboard/`**: rechazada por lo anterior. Es además la puerta
  de entrada natural para la spec que introduzca el tablero real.
- **`app/modules/health/`**: rechazada. La salud no es dominio y su lugar
  natural es el ensamblaje de la aplicación.

---

## D-009: Alcance de mypy `--strict`

**Decisión**: configurar `mypy --strict` con ámbito `app/modules/`, tal como fija
la spec. `app/main.py`, `app/config.py` y `app/database.py` quedan fuera del modo
estricto.

**Rationale**: es literalmente lo que dicen la spec (criterio 9) y el Principio
IV («aplicado como mínimo a `app/modules/`»).

**Consecuencia que conviene conocer**: `app/modules/` estará **vacío** al cerrar
esta spec (D-008), así que `mypy --strict app/modules/` pasará de forma trivial,
sin comprobar nada. El criterio de aceptación 9 se cumple, pero su valor real
llega con la spec 002. Se deja constancia para que nadie lo lea como evidencia
de que el código de esta spec está verificado por tipos. Se recomienda que una
spec futura amplíe el ámbito a `app/`, decisión que excede el alcance de esta.

**Alternativas consideradas**:

- **Ampliar el ámbito a `app/` ahora**: rechazada. Contradice el criterio 9 de la
  spec, que delimita el ámbito de forma explícita. Cambiarlo aquí sería
  modificar la spec desde el plan, sin acuerdo.

---

## D-010: Estrategia de pruebas de humo

**Decisión**: `httpx.AsyncClient` con `ASGITransport` contra la aplicación en
memoria, sin levantar servidor. Dos pruebas en `tests/`: salud y tablero.
`pytest-asyncio` en `asyncio_mode = "auto"`.

**Rationale**: `ASGITransport` ejerce la aplicación real —enrutado, plantillas y
serialización— sin puerto ni proceso, con lo que las pruebas son rápidas y
deterministas. El Principio IV exige `httpx.AsyncClient` para pruebas HTTP de
extremo a extremo.

**Punto de atención**: la prueba de salud **no debe depender de una base de datos
real**, o dejaría de ser una prueba de humo y fallaría sin red. Se sustituye la
dependencia `get_session` vía `app.dependency_overrides` para ejercer ambas
ramas —`200`/`ok` y `503`/`error`— de forma determinista. Así el contrato de
FR-009 queda cubierto por pruebas y no solo por verificación manual.

**Ubicación**: `tests/` en la raíz. Las instrucciones de backend fijan `tests/`
**dentro** de cada módulo, pero esa regla aplica a `app/modules/**`, y estas
pruebas cubren `app/main.py`, que no es un módulo. La estructura obligatoria de
la constitución no contempla pruebas transversales, así que se elige la raíz por
convención de pytest. Sin violación: la regla del módulo no aplica aquí.

**Alternativas consideradas**:

- **Prueba de salud contra la base de datos real**: rechazada. Ata la suite a la
  red y a credenciales, e incumple el propósito de una prueba de humo.
- **`TestClient` de FastAPI**: rechazada. Es síncrono y envuelve el bucle de
  eventos; el Principio IV exige `httpx.AsyncClient`.

---

## D-011: Configuración concreta de las puertas de calidad

**Decisión**: fijar en `pyproject.toml` la siguiente configuración, que FR-023,
FR-024 y FR-025 exigen pero no detallan:

```toml
[tool.ruff]
target-version = "py313"
line-length = 88

[tool.ruff.lint]
select = ["E", "F", "I", "B", "UP", "ASYNC"]

[tool.mypy]
strict = true
files = ["app/modules"]

[tool.pytest.ini_options]
asyncio_mode = "auto"
```

**Rationale**: estos valores venían en la petición original de la spec, pero se
perdieron en la cadena prompt → spec → plan. La auditoría de consistencia
(hallazgo C3) los detectó ausentes de ambos documentos. Sin ellos, FR-023 es
inverificable: *cualquier* configuración de ruff la satisfaría, y
`/speckit-tasks` tendría que inventarlos.

Los valores no son arbitrarios:

- `target-version = "py313"` **debe coincidir con el suelo de `requires-python`**
  fijado en D-001. Ruff infiere su objetivo de `requires-python` cuando no se
  declara; tenerlos en desacuerdo desactiva comprobaciones en silencio.
- `line-length = 88` es el valor por defecto de facto del ecosistema (heredado
  de Black) y el que Ruff ya usa por defecto. Se declara de todas formas para
  que sea explícito y no dependa de un default que puede cambiar.
- Las reglas cubren errores (`E`), fallos lógicos (`F`), orden de imports (`I`),
  bugs probables (`B`), modernización de sintaxis (`UP`) y —la más relevante
  aquí— `ASYNC`, que detecta llamadas bloqueantes dentro de funciones `async`.
  `ASYNC` es la que da dientes automáticos al Principio VII.

**Alternativas consideradas**:

- **Dejar la configuración a criterio de la implementación**: rechazada. Es lo
  que produjo el hallazgo C3. Una puerta de calidad sin umbral definido no es
  una puerta.
- **Añadir `ALL` o conjuntos más amplios de reglas**: rechazada. La spec fija
  seis familias; ampliarlas aquí sería una decisión de alcance sin acuerdo, y
  `ALL` genera ruido que invita a silenciar reglas en masa.
- **`line-length = 79` (PEP 8 estricto)**: rechazada. Contradice la petición
  original y el ecosistema.

---

## D-012: Nombre del paquete

**Decisión**: declarar `name = "realtor"` en `pyproject.toml`, sustituyendo el
`name = "sdd"` actual. Sin cambios en la estructura de carpetas.

**Rationale**: lo ordena la constitución de forma explícita. Su Sync Impact
Report registra el `TODO(NOMBRE_PAQUETE)`: «pyproject.toml declara name = "sdd"
mientras que esta constitution nombra al proyecto "Realtor". **Unificar antes de
la primera feature**». Esta es la primera feature, así que el plazo es ahora.
Recogido en FR-028 tras el hallazgo C2 de la auditoría.

`sdd` es un residuo del andamiaje: era el nombre de la carpeta cuando se ejecutó
`uv init`, no una decisión del proyecto.

**Riesgo: ninguno.** `name` en `[project]` es el nombre de **distribución**, no
el del paquete importable. El código sigue viviendo en `app/` y los imports
siguen siendo `app.main`, `app.config`. Nada que renombrar en el código.

**Nota de gobernanza**: retirar el `TODO(NOMBRE_PAQUETE)` de la constitución
requiere una enmienda a ese documento y **queda fuera de esta spec**. Se aborda
por `/speckit-constitution`. Aquí se resuelve el fondo del asunto; allí se
retira la anotación.

**Alternativas consideradas**:

- **Mantener `sdd`**: rechazada. Incumple un mandato explícito de la
  constitución con plazo vencido.
- **Renombrar también `app/` a `realtor/`**: rechazada. La constitución fija
  `app/` en su Estructura del Repositorio; renombrarlo la violaría.

---

## D-013: Corrección de D-003 — la receta contra el pooler estaba incompleta

**Decisión**: **enmienda D-003.** La configuración correcta del engine contra el
pooler en modo transacción es:

```python
_URL_RUNTIME = settings.url_runtime.update_query_dict(
    {"prepared_statement_cache_size": "0"}   # parámetro de QUERY, no kwarg
)

engine = create_async_engine(
    _URL_RUNTIME,
    connect_args={
        "statement_cache_size": 0,
        "prepared_statement_name_func": lambda: f"__asyncpg_{uuid4()}__",
        "ssl": "require",
    },
)
```

**Qué falló**: D-003 identificó bien el problema pero prescribió mal el remedio.
Al implementarlo tal cual, `/health` fallaba **4 de 4 veces** contra el pooler
real con:

```
DuplicatePreparedStatementError: prepared statement "__asyncpg_stmt_3__" already exists
```

Dos errores independientes en la receta original:

1. **`prepared_statement_cache_size` en `connect_args` no hace nada.** No es un
   parámetro de asyncpg sino del dialecto de SQLAlchemy, así que dentro de
   `connect_args` se reenvía a `asyncpg.connect()`, que lo ignora. Tampoco se
   acepta como kwarg de `create_async_engine` —lanza
   `TypeError: Invalid argument(s) 'prepared_statement_cache_size'`—: solo se
   admite por la **query de la URL**.

2. **Desactivar las cachés no basta.** Era la premisa de fondo de D-003 y es
   falsa. Aunque no se cacheen, asyncpg **sigue creando** prepared statements y
   los nombra de forma secuencial (`__asyncpg_stmt_1__`,
   `__asyncpg_stmt_2__`...). Como PgBouncer multiplexa varias sesiones de
   cliente sobre la misma conexión de servidor, dos sesiones generan el mismo
   nombre y chocan. La pieza que faltaba es `prepared_statement_name_func`: un
   UUID por sentencia elimina la colisión de raíz.

Nótese que el síntoma real fue `DuplicatePreparedStatementError` («ya existe»),
no el `does not exist` que D-003 anticipaba. Son las dos caras de la misma
multiplexación.

**Verificación**: 8/8 sesiones consecutivas y 15/15 concurrentes contra el
pooler real, sin un solo fallo. Antes: 0/4.

**Lección**: D-003 se escribió por inspección de documentación. El error solo
apareció al ejecutar contra la infraestructura real, y **habría llegado a
producción como un fallo intermitente** —el más caro de diagnosticar—, porque
depende de cómo PgBouncer reparta las conexiones en cada momento.

---

## D-014: Precalentado del pool al arrancar

**Decisión**: la fase de arranque abre una conexión y ejecuta `SELECT 1` antes
de aceptar tráfico. Es **best-effort**: si la base de datos no responde, se
registra un `WARNING` y la aplicación arranca igual, con plazo propio de 10 s.

**Qué lo motivó**: medido contra Supabase real, establecer la conexión TLS
cuesta **~2.9 s**. Sin precalentado ese coste lo pagaba la primera petición a
`/health`, con dos consecuencias, ambas observadas:

- **Incumplía SC-002** aunque respondiera bien: 2.85–2.96 s cuando el criterio
  exige menos de 1 s con la base de datos sana.
- **Devolvía 503 falsos**: 1 de cada 3 arranques en frío superaba el plazo de
  3 s de D-004 y reportaba la base de datos como caída **estando sana**. En
  producción, un monitor que sondea justo tras el despliegue lo leería como un
  despliegue fallido y podría disparar un rollback automático.

**Resultado**: la primera petición pasó de 2.85–3.12 s (con 503 falsos) a
**0.40–0.44 s**, con **cero** falsos positivos en tres arranques.

**Por qué best-effort y no bloqueante**: la spec exige que la aplicación levante
aunque la base de datos esté caída — diagnosticar eso es la función de
`/health`. Verificado: con un host inalcanzable, la app arranca, sirve
`/openapi.json` y `/health` responde `503`.

**Alternativas consideradas**:

- **Subir el plazo de salud de 3 s a 4-5 s**: rechazada. Trata el síntoma y no
  la causa: seguiría incumpliendo SC-002 (<1 s) en la primera petición, y solo
  desplaza el umbral donde la varianza de red vuelve a producir falsos
  positivos.
- **Precalentado bloqueante**: rechazada. Impediría arrancar con la base de
  datos caída, violando el caso límite explícito de la spec.
- **No precalentar y aceptar el arranque lento**: rechazada. Los 503 falsos no
  son cosméticos: son una falsa alarma accionable por automatismos.

---

## D-015: La conexión directa de Supabase es IPv6-only — usar el session pooler

**Decisión**: **enmienda a D-003 y a las instrucciones de base de datos.** Las
migraciones de Alembic NO usan la conexión directa `db.<ref>.supabase.co:5432`,
sino el **session pooler**: el mismo host del pooler de runtime, en el puerto
**5432**. `DATABASE_URL_DIRECT` debe apuntar ahí.

**Qué falló**: `alembic upgrade head` murió con `socket.gaierror: getaddrinfo
failed`. Diagnóstico por resolución de nombres:

| Host | IPv4 | IPv6 |
|---|---|---|
| Pooler (`...pooler.supabase.com`) | ✅ `3.148.140.216` | — |
| Directa (`db.<ref>.supabase.co`) | ❌ | solo `2600:1f16:...` |

Desde 2024 Supabase sirve la conexión directa **solo por IPv6**. En una red
IPv4 —la mayoría de entornos de desarrollo y muchos de CI— el host directo es
sencillamente inalcanzable. La instrucción de base de datos del repositorio y
D-003 asumen `db.<ref>.supabase.co:5432`, receta que hoy no funciona en IPv4.

**Solución verificada**: el **session pooler** (host del pooler, puerto 5432)
es IPv4 y soporta lo que Alembic necesita. Se probó ejecutando `CREATE TEMP
TABLE` + `DROP` dentro de una transacción: OK contra PostgreSQL 17.6. Con esa
URL, `alembic upgrade head` aplicó la baseline y `alembic current` devolvió la
revisión; reaplicar no produjo cambios (SC-009 cumplido).

Diferencia entre los tres endpoints de Supabase:

| Endpoint | Puerto | Red | Uso |
|---|---|---|---|
| Transaction pooler | 6543 | IPv4 | Runtime (multiplexado, sin sesión estable) |
| **Session pooler** | **5432** | **IPv4** | **Migraciones** (sesión estable, DDL) |
| Conexión directa | 5432 | IPv6 | Inservible en IPv4 |

El puerto 5432 es el mismo en el session pooler y en la conexión directa; lo
que cambia es el **host**. El session pooler usa el host del pooler y el
usuario con prefijo de proyecto (`postgres.<ref>`); la directa usa
`db.<ref>.supabase.co` y usuario `postgres`.

**Alternativas consideradas**:

- **Add-on de IPv4 de Supabase**: rechazada. Es de pago y ata el proyecto a una
  factura para algo que el session pooler resuelve gratis.
- **Forzar IPv6 en la máquina**: rechazada. No es viable exigir IPv6 a cada
  entorno de desarrollo y CI.

---

## D-016: La base de datos de Supabase no está vacía (riesgo para la spec 002)

**Hallazgo, no decisión.** Tras aplicar la baseline, `public` contiene **5**
tablas: `alembic_version` (creada por la baseline) y **cuatro preexistentes**
—`User`, `Invoice`, `InvoiceItem`, `messages`— que **ya estaban** en la
instancia de Supabase antes de esta spec. La baseline vacía no las creó (es
`pass`); son residuos de otro uso de la misma instancia.

**Por qué importa, y mucho, para la spec 002**: cuando la 002 ejecute `alembic
revision --autogenerate`, Alembic comparará `Base.metadata` (que no conoce esas
cuatro tablas) contra la base de datos (que las tiene) y, por defecto,
**generará `op.drop_table()` para las cuatro**. Aplicar esa migración sin
revisar destruiría datos ajenos.

**Recomendación para la spec 002** (fuera del alcance de esta spec):

- Añadir un hook `include_object` / `include_name` en `alembic/env.py` que
  limite el autogenerate a las tablas del proyecto, o
- Usar una instancia o esquema de Supabase limpio para Realtor, o
- Como mínimo, **revisar siempre** la migración autogenerada antes de
  aplicarla —algo que la instrucción de base de datos ya exige— con especial
  atención a cualquier `drop_table`.

Se deja registrado aquí porque el riesgo lo introduce el estado del entorno,
no el código de esta spec, y quien trabaje la 002 debe conocerlo antes de
tocar autogenerate.
