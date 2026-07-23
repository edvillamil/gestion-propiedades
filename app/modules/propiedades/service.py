"""Lógica de negocio del dominio propiedades.

Orquesta el repositorio y aplica las reglas de dominio. Retorna DTO Pydantic,
nunca la entidad SQLAlchemy (FR-G-013). La validación del estado se apoya en el
``Enum`` tipado: un valor fuera del catálogo se rechaza (FR-003).
"""

import uuid
from collections.abc import Sequence

from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.propiedades import imagenes, repository
from app.modules.propiedades.models import EstadoPropiedad, Propiedad
from app.modules.propiedades.schemas import PropiedadCard, PropiedadCrear, PropiedadOut

# Mapeo del catálogo cerrado de estados a la variante de color de la píldora
# (`_badge_estado.html`) y su etiqueta visible (spec 006, D-005). El badge no
# conoce el dominio: recibe la variante ya resuelta.
_VARIANTE_POR_ESTADO: dict[EstadoPropiedad, str] = {
    EstadoPropiedad.DISPONIBLE: "exito",
    EstadoPropiedad.RENTADA: "acento",
    EstadoPropiedad.MANTENIMIENTO: "advertencia",
    EstadoPropiedad.INACTIVA: "neutro",
}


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


async def crear_propiedad(sesion: AsyncSession, datos: PropiedadCrear) -> PropiedadOut:
    """Da de alta una propiedad a partir de datos ya validados (spec 007).

    Genera el ``id`` (UUID) y la imagen (local; ver ``imagenes.generar_imagen``),
    fija el estado inicial ``disponible`` y persiste. El ``commit`` es explícito
    porque ``get_session`` no lo hace; ante error se hace ``rollback`` y se
    propaga (FR-002, FR-004, FR-007, FR-009, FR-012).
    """
    propiedad_id = uuid.uuid4()
    imagen = await imagenes.generar_imagen(propiedad_id)
    propiedad = Propiedad(
        id=propiedad_id,
        titulo=datos.titulo,
        direccion=datos.direccion,
        ciudad=datos.ciudad,
        precio_mensual=datos.precio_mensual,
        habitaciones=datos.habitaciones,
        banos=datos.banos,
        area=datos.area,
        estado=EstadoPropiedad.DISPONIBLE,
        imagen=imagen,
    )
    try:
        await repository.crear(sesion, propiedad)
        await sesion.commit()
    except Exception:
        await sesion.rollback()
        raise
    return _a_dto(propiedad)


def _a_card(propiedad: PropiedadOut) -> PropiedadCard:
    """Proyecta un ``PropiedadOut`` a un ``PropiedadCard`` de presentación (spec 006).

    Función pura: formatea precio (``$1,200/mes``, sin decimales) y área
    (``120 m²``), resuelve la variante/etiqueta del estado y determina si hay
    imagen utilizable. Todo el trabajo de presentación vive aquí, no en la
    plantilla (FR-004, FR-005, FR-009, FR-011).
    """
    imagen = propiedad.imagen.strip()
    return PropiedadCard(
        titulo=propiedad.titulo,
        direccion=propiedad.direccion,
        habitaciones=propiedad.habitaciones,
        banos=propiedad.banos,
        area=f"{propiedad.area} m²",
        precio=f"${propiedad.precio_mensual:,.0f}/mes",
        estado_etiqueta=propiedad.estado.value.capitalize(),
        estado_variante=_VARIANTE_POR_ESTADO[propiedad.estado],
        imagen=propiedad.imagen,
        tiene_imagen=bool(imagen),
    )


async def listar_para_cards(sesion: AsyncSession) -> Sequence[PropiedadCard]:
    """Devuelve las propiedades listas para pintar como cards (spec 006).

    Reutiliza ``listar_propiedades`` (mismo acceso a datos, mismo orden por
    título) y proyecta cada elemento con ``_a_card``. No añade consultas nuevas.
    """
    propiedades = await listar_propiedades(sesion)
    return [_a_card(p) for p in propiedades]
