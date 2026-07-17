"""Línea base del esquema.

Migración de línea base **intencionadamente vacía** (FR-012). No crea tablas
ni habilita extensiones: su única función es fijar la revisión inicial, para
dar a la spec 002 una revisión padre sobre la que encadenar sus migraciones.
Cada spec posterior declara en su propia migración lo que necesite.

Revision ID: b616af20a429
Revises:
Create Date: 2026-07-16 22:01:17.771029
"""

# revision identifiers, used by Alembic.
revision: str = "b616af20a429"
down_revision: str | None = None
branch_labels: str | None = None
depends_on: str | None = None


def upgrade() -> None:
    """Sin cambios: la línea base no crea esquema."""


def downgrade() -> None:
    """Sin cambios: revertir la línea base no elimina nada."""
