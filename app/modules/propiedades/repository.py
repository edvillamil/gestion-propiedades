"""Acceso a datos del dominio propiedades.

Funciones async que reciben la ``AsyncSession`` como primer parámetro y solo
acceden a datos: ``select``, conteo, obtención por identidad de negocio. Sin
lógica de negocio (FR-G-012, FR-G-014).
"""

from collections.abc import Sequence

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.propiedades.models import Propiedad


async def listar(sesion: AsyncSession) -> Sequence[Propiedad]:
    """Devuelve todas las propiedades, ordenadas por título."""
    resultado = await sesion.execute(select(Propiedad).order_by(Propiedad.titulo))
    return resultado.scalars().all()


async def contar(sesion: AsyncSession) -> int:
    """Cuenta las propiedades existentes."""
    total = await sesion.scalar(select(func.count()).select_from(Propiedad))
    return total or 0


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
