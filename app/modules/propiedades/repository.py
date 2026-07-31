"""Acceso a datos del dominio propiedades.

Funciones async que reciben la ``AsyncSession`` como primer parámetro y solo
acceden a datos: ``select``, conteo, obtención por identidad de negocio. Sin
lógica de negocio (FR-G-012, FR-G-014).
"""

import uuid
from collections.abc import Sequence

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.propiedades.models import EstadoPropiedad, Propiedad


async def listar(sesion: AsyncSession) -> Sequence[Propiedad]:
    """Devuelve todas las propiedades, ordenadas por título."""
    resultado = await sesion.execute(select(Propiedad).order_by(Propiedad.titulo))
    return resultado.scalars().all()


async def contar(sesion: AsyncSession) -> int:
    """Cuenta las propiedades existentes."""
    total = await sesion.scalar(select(func.count()).select_from(Propiedad))
    return total or 0


async def contar_por_estado(sesion: AsyncSession) -> dict[EstadoPropiedad, int]:
    """Cuenta las propiedades agrupadas por estado, en una sola consulta.

    Devuelve un dict con el conteo de cada estado presente. Los estados sin
    filas no aparecen en el resultado; el consumidor asume 0.
    """
    resultado = await sesion.execute(
        select(Propiedad.estado, func.count()).group_by(Propiedad.estado)
    )
    return {estado: total for estado, total in resultado.all()}


async def crear(sesion: AsyncSession, propiedad: Propiedad) -> Propiedad:
    """Inserta una propiedad y la deja lista con sus valores generados.

    Sólo acceso a datos: añade la entidad y hace ``flush`` para que la base
    asigne los valores server-side (timestamps) y ``refresh`` para poblarlos.
    El ``commit`` es responsabilidad del servicio (límite transaccional).
    """
    sesion.add(propiedad)
    await sesion.flush()
    await sesion.refresh(propiedad)
    return propiedad


async def obtener_por_id(
    sesion: AsyncSession, propiedad_id: uuid.UUID
) -> Propiedad | None:
    """Obtiene una propiedad por su id técnico (UUID), o ``None`` si no existe."""
    return await sesion.get(Propiedad, propiedad_id)


async def obtener_por_identidad(
    sesion: AsyncSession,
    titulo: str,
    direccion: str,
    ciudad: str,
) -> Propiedad | None:
    """Obtiene una propiedad por su identidad de negocio, o ``None``."""
    stmt = select(Propiedad).where(
        Propiedad.titulo == titulo,
        Propiedad.direccion == direccion,
        Propiedad.ciudad == ciudad,
    )
    propiedad: Propiedad | None = await sesion.scalar(stmt)
    return propiedad
