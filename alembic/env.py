"""Entorno de migraciones de Alembic, en modo asíncrono.

Lee siempre ``DATABASE_URL_DIRECT`` (conexión directa, puerto 5432), nunca el
pooler: las migraciones necesitan DDL y sesión estable, y el pooler en modo
transacción no las soporta. La URL se toma de ``app.config``, no de
``alembic.ini``, para no duplicar la configuración ni versionar credenciales.
"""

import asyncio
from logging.config import fileConfig

from sqlalchemy import pool
from sqlalchemy.engine import Connection
from sqlalchemy.ext.asyncio import create_async_engine

from alembic import context
from app.config import settings
from app.database import Base

# Objeto de configuración de Alembic; da acceso a los valores de alembic.ini.
config = context.config

# Configuración del logging de Python a partir del archivo .ini.
if config.config_file_name is not None:
    fileConfig(config.config_file_name)

# Metadata de destino para el soporte de autogenerate. Apunta a la Base
# declarativa del proyecto: cuando la spec 002 defina modelos, autogenerate
# los detectará sin tocar este archivo.
target_metadata = Base.metadata


def run_migrations_offline() -> None:
    """Ejecuta las migraciones en modo 'offline'.

    Configura el contexto solo con una URL, sin crear un Engine. Emite el SQL
    en lugar de aplicarlo, útil para revisar o generar scripts.
    """
    context.configure(
        url=str(settings.url_migraciones),
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
    )

    with context.begin_transaction():
        context.run_migrations()


def do_run_migrations(connection: Connection) -> None:
    """Configura el contexto sobre una conexión viva y aplica las migraciones."""
    context.configure(connection=connection, target_metadata=target_metadata)

    with context.begin_transaction():
        context.run_migrations()


async def run_async_migrations() -> None:
    """Crea un engine asíncrono sobre la conexión directa y migra.

    Usa ``NullPool``: una migración es un proceso corto y de una sola conexión,
    no necesita pooling. ``ssl=require`` es obligatorio contra Supabase.
    """
    connectable = create_async_engine(
        settings.url_migraciones,
        poolclass=pool.NullPool,
        connect_args={"ssl": "require"},
    )

    async with connectable.connect() as connection:
        await connection.run_sync(do_run_migrations)

    await connectable.dispose()


def run_migrations_online() -> None:
    """Ejecuta las migraciones en modo 'online'."""
    asyncio.run(run_async_migrations())


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
