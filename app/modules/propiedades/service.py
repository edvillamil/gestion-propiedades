"""Lógica de negocio del dominio propiedades.

Orquesta el repositorio y aplica las reglas de dominio. Retorna DTO Pydantic,
nunca la entidad SQLAlchemy (FR-G-013). La validación del estado se apoya en el
``Enum`` tipado: un valor fuera del catálogo se rechaza (FR-003).
"""

from collections.abc import Sequence

from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.propiedades import repository
from app.modules.propiedades.models import EstadoPropiedad, Propiedad
from app.modules.propiedades.schemas import PropiedadOut


def validar_estado(valor: str) -> EstadoPropiedad:
    """Convierte un valor a ``EstadoPropiedad`` o lanza si está fuera del catálogo.

    Es la puerta de validación del estado (FR-003): cualquier string que no
    pertenezca al catálogo cerrado provoca ``ValueError``.
    """
    try:
        return EstadoPropiedad(valor)
    except ValueError as exc:
        permitidos = ", ".join(e.value for e in EstadoPropiedad)
        raise ValueError(
            f"Estado no permitido: {valor!r}. Debe ser uno de: {permitidos}."
        ) from exc


def _a_dto(propiedad: Propiedad) -> PropiedadOut:
    """Mapea la entidad ORM a su DTO público."""
    return PropiedadOut(
        id=propiedad.id,
        titulo=propiedad.titulo,
        direccion=propiedad.direccion,
        ciudad=propiedad.ciudad,
        precio_mensual=propiedad.precio_mensual,
        habitaciones=propiedad.habitaciones,
        banos=propiedad.banos,
        area=propiedad.area,
        estado=propiedad.estado,
        imagen=propiedad.imagen,
    )


async def listar_propiedades(sesion: AsyncSession) -> Sequence[PropiedadOut]:
    """Devuelve las propiedades como DTO, no como entidades ORM (FR-G-013)."""
    propiedades = await repository.listar(sesion)
    return [_a_dto(p) for p in propiedades]
