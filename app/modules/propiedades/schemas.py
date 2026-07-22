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
