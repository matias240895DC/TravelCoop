"""agregar datos georef a localidad

Revision ID: a3f1c8d2e7b4
Revises: 6239a6ff6c18
Create Date: 2026-12-10 19:30:00.000000

"""

from collections.abc import Sequence

import sqlalchemy as sa

from alembic import op

# revision identifiers, used by Alembic.
revision: str = "a3f1c8d2e7b4"
down_revision: str | Sequence[str] | None = "6239a6ff6c18"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    """Upgrade schema."""
    op.add_column(
        "localidad", sa.Column("id_georef", sa.String(length=20), nullable=True)
    )
    op.add_column(
        "localidad", sa.Column("ciudad", sa.String(length=150), nullable=True)
    )
    op.add_column(
        "localidad", sa.Column("provincia", sa.String(length=100), nullable=True)
    )
    op.add_column(
        "localidad",
        sa.Column(
            "pais", sa.String(length=100), server_default="Argentina", nullable=False
        ),
    )
    op.create_unique_constraint("localidad_id_georef_key", "localidad", ["id_georef"])


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_constraint("localidad_id_georef_key", "localidad", type_="unique")
    op.drop_column("localidad", "pais")
    op.drop_column("localidad", "provincia")
    op.drop_column("localidad", "ciudad")
    op.drop_column("localidad", "id_georef")
