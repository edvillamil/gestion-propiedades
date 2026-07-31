"""Lógica de negocio del dominio propiedades.

Orquesta el repositorio y aplica las reglas de dominio. Retorna DTO Pydantic,
nunca la entidad SQLAlchemy (FR-G-013). La validación del estado se apoya en el
``Enum`` tipado: un valor fuera del catálogo se rechaza (FR-003).
"""

import uuid
from collections.abc import Mapping, Sequence

from pydantic import ValidationError
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.propiedades import imagenes, repository
from app.modules.propiedades.models import EstadoPropiedad, Propiedad
from app.modules.propiedades.schemas import (
    PropiedadCard,
    PropiedadCrear,
    PropiedadEditar,
    PropiedadOut,
)

# Campos del alta, en orden de aparición en el formulario (spec 007).
CAMPOS_ALTA = (
    "titulo",
    "direccion",
    "ciudad",
    "precio_mensual",
    "habitaciones",
    "banos",
    "area",
)

# Mensaje de dominio en español por tipo de error de Pydantic. La obligatoriedad
# y las reglas de negocio se validan aquí (dominio), no en la capa HTTP (FR-013).
_MENSAJES_ERROR = {
    "string_too_short": "Este campo es obligatorio.",
    "missing": "Este campo es obligatorio.",
    "greater_than": "Debe ser un número mayor que 0.",
    "decimal_parsing": "Debe ser un número válido.",
    "int_parsing": "Debe ser un número entero válido.",
    "int_from_float": "Debe ser un número entero.",
    "greater_than_equal": "Está fuera del rango permitido.",
    "less_than_equal": "Está fuera del rango permitido.",
}


def _errores_por_campo(exc: ValidationError) -> dict[str, str]:
    """Proyecta un ``ValidationError`` a ``{campo: mensaje}`` en español (dominio)."""
    errores: dict[str, str] = {}
    for error in exc.errors():
        campo = str(error["loc"][0]) if error["loc"] else "formulario"
        if campo not in errores:
            errores[campo] = _MENSAJES_ERROR.get(error["type"], "Valor no válido.")
    return errores


def validar_alta(
    crudos: Mapping[str, str],
) -> tuple[PropiedadCrear | None, dict[str, str]]:
    """Valida los datos crudos del alta en el dominio (FR-013, FR-014, FR-015).

    Devuelve ``(datos, {})`` si son válidos, o ``(None, errores)`` con el mensaje
    de negocio por campo. Centralizar aquí la obligatoriedad garantiza validación
    uniforme y mensajes de dominio, sin depender del rechazo automático del
    framework HTTP. Un ``body`` vacío o incompleto produce errores por campo, no
    una excepción.
    """
    valores = {campo: (crudos.get(campo) or "") for campo in CAMPOS_ALTA}
    try:
        datos = PropiedadCrear.model_validate(valores)
    except ValidationError as exc:
        return None, _errores_por_campo(exc)
    return datos, {}


# Campos del formulario de edición: los del alta más el estado (dropdown).
CAMPOS_EDICION = (*CAMPOS_ALTA, "estado")


def validar_edicion(
    crudos: Mapping[str, str],
) -> tuple[PropiedadEditar | None, dict[str, str]]:
    """Valida los datos crudos de la edición en el dominio (spec 008).

    Misma política que ``validar_alta`` (mensajes por campo, tolerante a body
    vacío) más la validación de ``estado`` contra el catálogo (FR-007). Devuelve
    ``(datos, {})`` o ``(None, errores)``.
    """
    valores = {campo: (crudos.get(campo) or "") for campo in CAMPOS_EDICION}
    try:
        datos = PropiedadEditar.model_validate(valores)
    except ValidationError as exc:
        return None, _errores_por_campo(exc)
    return datos, {}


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


async def obtener_para_edicion(
    sesion: AsyncSession, propiedad_id: uuid.UUID
) -> PropiedadOut | None:
    """Devuelve la propiedad (DTO) para precargar el formulario, o ``None``."""
    propiedad = await repository.obtener_por_id(sesion, propiedad_id)
    return _a_dto(propiedad) if propiedad is not None else None


async def actualizar_propiedad(
    sesion: AsyncSession, propiedad_id: uuid.UUID, datos: PropiedadEditar
) -> PropiedadOut | None:
    """Actualiza una propiedad existente con datos ya validados (spec 008).

    Carga por id; si no existe devuelve ``None`` (la ruta redirige con aviso). En
    otro caso muta solo los campos editables (nunca `id` ni `imagen`), hace
    **commit** explícito (``get_session`` no commitea) y devuelve el DTO. Ante
    error, `rollback` y propaga. Sin bloqueo optimista: last-write-wins.
    """
    propiedad = await repository.obtener_por_id(sesion, propiedad_id)
    if propiedad is None:
        return None
    propiedad.titulo = datos.titulo
    propiedad.direccion = datos.direccion
    propiedad.ciudad = datos.ciudad
    propiedad.precio_mensual = datos.precio_mensual
    propiedad.habitaciones = datos.habitaciones
    propiedad.banos = datos.banos
    propiedad.area = datos.area
    propiedad.estado = datos.estado
    try:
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
        id=propiedad.id,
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
