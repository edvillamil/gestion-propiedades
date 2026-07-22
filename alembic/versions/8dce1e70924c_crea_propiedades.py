"""crea propiedades

Crea la tabla ``propiedades``, su tipo enumerado ``estado_propiedad`` (una sola
vez, vía el DDL de la tabla), la restricción única de negocio, el trigger que
mantiene ``updated_at`` server-side, y siembra 10 propiedades de Miami de forma
idempotente. Migración escrita a mano (no autogenerate) para controlar estas
reglas y evitar que autogenerate borre tablas ajenas (D-001, D-016).

Revision ID: 8dce1e70924c
Revises: b616af20a429
Create Date: 2026-07-20 21:34:21.833968
"""

import uuid

import sqlalchemy as sa

from alembic import op

# revision identifiers, used by Alembic.
revision: str = "8dce1e70924c"
down_revision: str | None = "b616af20a429"
branch_labels: str | None = None
depends_on: str | None = None

# Namespace fijo para derivar UUID deterministas de la identidad de negocio.
# Reproducible entre ejecuciones: la misma propiedad produce siempre el mismo id.
_NS_PROPIEDADES = uuid.UUID("5f6d2c8a-1e34-4b7a-9c0d-8a1b2c3d4e5f")

# Datos de las 10 propiedades de Miami (D-006).
# (titulo, direccion, precio_mensual, habitaciones, banos, area, estado)
_SEMILLA: tuple[tuple[str, str, str, int, int, int, str], ...] = (
    (
        "Apartamento en Brickell",
        "1200 Brickell Ave",
        "3200.00",
        2,
        2,
        1100,
        "disponible",
    ),
    ("Estudio en Wynwood", "250 NW 24th St", "1800.00", 1, 1, 600, "disponible"),
    ("Casa en Coral Gables", "800 Sevilla Ave", "5400.00", 4, 3, 2600, "rentada"),
    ("Condo en South Beach", "1500 Ocean Dr", "4100.00", 2, 2, 1250, "disponible"),
    ("Loft en Downtown", "300 Biscayne Blvd", "2700.00", 1, 1, 850, "mantenimiento"),
    (
        "Townhouse en Coconut Grove",
        "3400 Main Hwy",
        "3900.00",
        3,
        2,
        1700,
        "disponible",
    ),
    ("Apartamento en Edgewater", "500 NE 31st St", "2900.00", 2, 2, 1050, "rentada"),
    ("Casa en Little Havana", "1400 SW 8th St", "2300.00", 3, 1, 1300, "inactiva"),
    (
        "Penthouse en Sunny Isles",
        "18001 Collins Ave",
        "8200.00",
        3,
        3,
        2200,
        "disponible",
    ),
    (
        "Duplex en Miami Beach",
        "700 Meridian Ave",
        "3600.00",
        2,
        2,
        1150,
        "mantenimiento",
    ),
)

_INSERT_SEED = sa.text(
    "INSERT INTO propiedades "
    "(id, titulo, direccion, ciudad, precio_mensual, habitaciones, "
    "banos, area, estado, imagen) "
    "VALUES (CAST(:id AS uuid), :titulo, :direccion, :ciudad, :precio, "
    ":habitaciones, :banos, :area, CAST(:estado AS estado_propiedad), :imagen) "
    "ON CONFLICT (titulo, direccion, ciudad) DO UPDATE SET "
    "precio_mensual = EXCLUDED.precio_mensual, "
    "habitaciones = EXCLUDED.habitaciones, "
    "banos = EXCLUDED.banos, "
    "area = EXCLUDED.area, "
    "estado = EXCLUDED.estado, "
    "imagen = EXCLUDED.imagen"
)


def _parametros_seed() -> list[dict[str, object]]:
    """Construye los parámetros del seed, con id e imagen deterministas.

    El id se deriva por ``uuid5`` de la identidad de negocio (titulo + direccion
    + ciudad) y la imagen de un índice estable: ambos reproducibles entre
    ejecuciones (FR-008). No se envían ``created_at`` / ``updated_at``: los
    gestiona la base de datos (FR-G-008).
    """
    filas: list[dict[str, object]] = []
    for indice, (titulo, direccion, precio, hab, banos, area, estado) in enumerate(
        _SEMILLA, start=1
    ):
        clave = f"{titulo}|{direccion}|Miami"
        filas.append(
            {
                "id": str(uuid.uuid5(_NS_PROPIEDADES, clave)),
                "titulo": titulo,
                "direccion": direccion,
                "ciudad": "Miami",
                "precio": precio,
                "habitaciones": hab,
                "banos": banos,
                "area": area,
                "estado": estado,
                "imagen": f"/static/propiedades/miami-{indice:02d}.jpg",
            }
        )
    return filas


def upgrade() -> None:
    """Crea la estructura, el trigger y siembra las 10 propiedades."""
    # 1. Tabla + tipo enum (creado UNA sola vez por esta declaración) + UNIQUE.
    op.create_table(
        "propiedades",
        sa.Column("id", sa.Uuid(), primary_key=True),
        sa.Column("titulo", sa.String(200), nullable=False),
        sa.Column("direccion", sa.String(255), nullable=False),
        sa.Column("ciudad", sa.String(120), nullable=False),
        sa.Column("precio_mensual", sa.Numeric(10, 2), nullable=False),
        sa.Column("habitaciones", sa.Integer(), nullable=False),
        sa.Column("banos", sa.Integer(), nullable=False),
        sa.Column("area", sa.Integer(), nullable=False),
        sa.Column(
            "estado",
            sa.Enum(
                "disponible",
                "rentada",
                "mantenimiento",
                "inactiva",
                name="estado_propiedad",
            ),
            nullable=False,
        ),
        sa.Column("imagen", sa.String(500), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
            nullable=False,
        ),
        sa.UniqueConstraint(
            "titulo",
            "direccion",
            "ciudad",
            name="uq_propiedades_identidad_negocio",
        ),
    )

    # 2. Función + trigger que mantienen updated_at server-side (FR-005, D-004).
    #    DDL sin parámetros: op.execute es válido aquí (solo se prohíbe con
    #    parámetros, FR-G-002).
    op.execute(
        "CREATE FUNCTION set_updated_at() RETURNS trigger AS $$ "
        "BEGIN NEW.updated_at := now(); RETURN NEW; END; $$ LANGUAGE plpgsql"
    )
    op.execute(
        "CREATE TRIGGER trg_propiedades_updated_at "
        "BEFORE UPDATE ON propiedades "
        "FOR EACH ROW EXECUTE FUNCTION set_updated_at()"
    )

    # 3. Seed idempotente por clave de negocio (FR-G-002, FR-G-007).
    op.get_bind().execute(_INSERT_SEED, _parametros_seed())


def downgrade() -> None:
    """Revierte por completo: trigger, función, tabla y tipo enum (FR-G-006)."""
    op.execute("DROP TRIGGER IF EXISTS trg_propiedades_updated_at ON propiedades")
    op.execute("DROP FUNCTION IF EXISTS set_updated_at()")
    op.drop_table("propiedades")
    # PostgreSQL no elimina el tipo al dropear la tabla: hay que hacerlo aparte.
    sa.Enum(name="estado_propiedad").drop(op.get_bind())
