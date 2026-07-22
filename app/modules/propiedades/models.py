"""Modelo SQLAlchemy 2.x async de la entidad Propiedad y su catálogo de estados.

Estilo moderno obligatorio (Principio IV, FR-G-009): ``Mapped[...]`` +
``mapped_column``. El estado se modela con un Enum tipado, nunca con strings
mágicos (FR-G-010). Los timestamps son server-side (FR-005, FR-G-008): la
aplicación no los envía.
"""

import uuid
from datetime import datetime
from decimal import Decimal
from enum import StrEnum

from sqlalchemy import (
    DateTime,
    Enum,
    Integer,
    Numeric,
    String,
    UniqueConstraint,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base


class EstadoPropiedad(StrEnum):
    """Catálogo cerrado de estados de una propiedad (FR-003).

    Son los únicos valores válidos; cualquier otro se rechaza. Se materializa
    como el tipo PostgreSQL ``estado_propiedad``.
    """

    DISPONIBLE = "disponible"
    RENTADA = "rentada"
    MANTENIMIENTO = "mantenimiento"
    INACTIVA = "inactiva"


class Propiedad(Base):
    """Propiedad inmobiliaria para alquiler residencial.

    Identidad técnica: ``id`` (UUID). Identidad de negocio para el seed:
    la terna ``(titulo, direccion, ciudad)`` (FR-004), sobre la que actúa el
    ``ON CONFLICT`` de la carga inicial.
    """

    __tablename__ = "propiedades"
    __table_args__ = (
        UniqueConstraint(
            "titulo",
            "direccion",
            "ciudad",
            name="uq_propiedades_identidad_negocio",
        ),
    )

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    titulo: Mapped[str] = mapped_column(String(200), nullable=False)
    direccion: Mapped[str] = mapped_column(String(255), nullable=False)
    ciudad: Mapped[str] = mapped_column(String(120), nullable=False)
    precio_mensual: Mapped[Decimal] = mapped_column(Numeric(10, 2), nullable=False)
    habitaciones: Mapped[int] = mapped_column(Integer, nullable=False)
    banos: Mapped[int] = mapped_column(Integer, nullable=False)
    area: Mapped[int] = mapped_column(Integer, nullable=False)
    estado: Mapped[EstadoPropiedad] = mapped_column(
        # ``values_callable`` mapea por el *valor* del enum (minúsculas), que es
        # lo que el tipo PostgreSQL ``estado_propiedad`` y el seed almacenan.
        # Sin él, SQLAlchemy leería/escribiría por el *nombre* del miembro
        # (mayúsculas) y fallaría al materializar filas del catálogo.
        Enum(
            EstadoPropiedad,
            name="estado_propiedad",
            values_callable=lambda enum: [miembro.value for miembro in enum],
        ),
        nullable=False,
    )
    imagen: Mapped[str] = mapped_column(String(500), nullable=False)
    # Timestamps server-side (timestamptz). No se envían desde Python (FR-G-008).
    # updated_at lo actualiza un trigger BEFORE UPDATE creado en la migración.
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )
