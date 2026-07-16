"""Acceso asíncrono a la base de datos.

Expone el engine de runtime, la clase base declarativa de la que heredarán
los modelos de dominio y la dependencia que provee una sesión por petición.
"""

from collections.abc import AsyncGenerator
from uuid import uuid4

from sqlalchemy.ext.asyncio import (
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)
from sqlalchemy.orm import DeclarativeBase

from app.config import settings


def _nombre_prepared_statement() -> str:
    """Genera un nombre único para cada prepared statement.

    Es la pieza clave para convivir con el pooler, y la que faltaba: asyncpg
    nombra sus prepared statements de forma secuencial
    (``__asyncpg_stmt_1__``, ``__asyncpg_stmt_2__``...). Como PgBouncer en modo
    transacción multiplexa varias sesiones de cliente sobre la misma conexión
    de servidor, dos sesiones distintas generan el mismo nombre y chocan con
    ``DuplicatePreparedStatementError``. Un UUID por sentencia elimina la
    colisión de raíz.
    """
    return f"__asyncpg_{uuid4()}__"


_URL_RUNTIME = settings.url_runtime.update_query_dict(
    # `prepared_statement_cache_size` es un parámetro del dialecto de SQLAlchemy
    # y solo se acepta por la query de la URL: ni como kwarg de
    # `create_async_engine` ni dentro de `connect_args`, donde se reenviaría a
    # `asyncpg.connect()`, que no lo conoce. Apaga la caché de sentencias del
    # propio dialecto, que contra el pooler apuntaría a sentencias que ya no
    # existen en la nueva conexión de servidor.
    {"prepared_statement_cache_size": "0"}
)

engine = create_async_engine(
    _URL_RUNTIME,
    echo=False,
    connect_args={
        # `statement_cache_size` sí es de asyncpg: desactiva su caché de
        # sentencias, obligatoria de apagar contra un pooler en modo
        # transacción, donde el estado ligado a la conexión no sobrevive.
        "statement_cache_size": 0,
        "prepared_statement_name_func": _nombre_prepared_statement,
        "ssl": "require",
    },
)
"""Engine de runtime, apuntando al pooler en modo transacción."""

crear_sesion = async_sessionmaker(
    engine,
    class_=AsyncSession,
    expire_on_commit=False,
)
"""Fábrica de sesiones asíncronas."""


class Base(DeclarativeBase):
    """Clase base declarativa de la que heredan los modelos de dominio.

    La spec 001 no define ninguno: el primer modelo llega con la spec 002.
    """


async def get_session() -> AsyncGenerator[AsyncSession]:
    """Provee una sesión asíncrona por petición y la cierra al terminar.

    El cierre ocurre tanto si la petición termina bien como si lanza una
    excepción, de modo que la conexión siempre vuelve al pool.
    """
    async with crear_sesion() as sesion:
        yield sesion
