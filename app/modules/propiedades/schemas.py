"""DTO Pydantic v2 del dominio propiedades.

Todos los schemas son inmutables (``frozen=True``, FR-G-011). Los DTO son la
frontera de salida: las entidades SQLAlchemy nunca se exponen en respuestas HTTP
(FR-G-013); el servicio mapea la entidad a estos schemas.
"""

import uuid
from decimal import Decimal

from pydantic import BaseModel, ConfigDict

from app.modules.propiedades.models import EstadoPropiedad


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
