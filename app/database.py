"""Acceso asíncrono a la base de datos.

Expone el engine de runtime, la clase base declarativa de la que heredarán
los modelos de dominio y la dependencia que provee una sesión por petición.
"""

from collections.abc import AsyncGenerator

from sqlalchemy.ext.asyncio import (
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)
from sqlalchemy.orm import DeclarativeBase

from app.config import settings

engine = create_async_engine(
    settings.url_runtime,
    echo=False,
    connect_args={
        # El pooler de Supabase corre PgBouncer en modo transacción: multiplexa
        # varias sesiones de cliente sobre una misma conexión de servidor y no
        # garantiza que dos sentencias consecutivas viajen por la misma conexión
        # física. Los prepared statements de asyncpg son estado ligado a la
        # conexión, así que sobrevivir al cambio produce errores del tipo
        # `prepared statement "__asyncpg_stmt_x__" does not exist`. Desactivar la
        # caché en ambos niveles es obligatorio, no una optimización.
        "statement_cache_size": 0,
        "prepared_statement_cache_size": 0,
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
