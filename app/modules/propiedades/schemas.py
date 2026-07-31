"""DTO Pydantic v2 del dominio propiedades.

Todos los schemas son inmutables (``frozen=True``, FR-G-011). Los DTO son la
frontera de salida: las entidades SQLAlchemy nunca se exponen en respuestas HTTP
(FR-G-013); el servicio mapea la entidad a estos schemas.
"""

import uuid
from decimal import Decimal
from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field, StringConstraints

from app.modules.propiedades.models import EstadoPropiedad

# Tipos de dominio compartidos por crear (007) y editar (008). Centralizar aquí
# las reglas garantiza validación uniforme. `habitaciones` se unifica a 1..15
# (spec 008); `banos` permanece entero 1..10 (medios-baños fuera de alcance).
TextoObligatorio = Annotated[
    str, StringConstraints(strip_whitespace=True, min_length=1)
]
PrecioMensual = Annotated[Decimal, Field(gt=0)]
Habitaciones = Annotated[int, Field(ge=1, le=15)]
Banos = Annotated[int, Field(ge=1, le=10)]
Area = Annotated[int, Field(gt=0)]


class PropiedadOut(BaseModel):
    """Representación pública de una propiedad.

    El estado se tipa con el ``Enum`` del dominio, no con un string libre.
    """

    model_config = ConfigDict(frozen=True)

    id: uuid.UUID
    titulo: str
    direccion: str
    ciudad: str
    precio_mensual: Decimal
    habitaciones: int
    banos: int
    area: int
    estado: EstadoPropiedad
    imagen: str


class PropiedadCard(BaseModel):
    """DTO de presentación para una card de la página de propiedades (spec 006).

    A diferencia de ``PropiedadOut`` (datos crudos del dominio), este DTO trae
    los valores **ya listos para pintar**: precio y área formateados como texto,
    el estado resuelto a una etiqueta y a una variante de color de la píldora, y
    un indicador de si hay imagen utilizable. Así la plantilla solo interpola,
    sin formatear ni decidir nada (FR-011).
    """

    model_config = ConfigDict(frozen=True)

    id: uuid.UUID
    titulo: str
    direccion: str
    habitaciones: int
    banos: int
    area: str
    precio: str
    estado_etiqueta: str
    estado_variante: str
    imagen: str
    tiene_imagen: bool


class _PropiedadDatos(BaseModel):
    """Base de validación de dominio compartida por crear (007) y editar (008).

    Frontera de entrada: valida requeridos, normaliza los textos (recorta
    espacios y exige contenido) y aplica las reglas numéricas de negocio. Los
    campos numéricos se coercen desde el formulario (strings); un valor no
    numérico o fuera de rango falla la validación sin persistir nada.
    """

    model_config = ConfigDict(frozen=True, str_strip_whitespace=True)

    titulo: TextoObligatorio
    direccion: TextoObligatorio
    ciudad: TextoObligatorio
    precio_mensual: PrecioMensual
    habitaciones: Habitaciones
    banos: Banos
    area: Area


class PropiedadCrear(_PropiedadDatos):
    """Datos de entrada del alta (spec 007). Reglas compartidas; el estado inicial
    lo fija el servicio en ``disponible``, por eso no es campo del formulario."""


class PropiedadEditar(_PropiedadDatos):
    """Datos de entrada de la edición (spec 008): base compartida + ``estado``.

    El estado se tipa con el ``Enum`` del catálogo; un valor fuera del catálogo
    (p. ej. manipulando el dropdown) falla la validación (FR-007).
    """

    estado: EstadoPropiedad
