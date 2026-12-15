"""agregar_estado_a_viaje

Revision ID: bbbed2d9565a
Revises: 695e1fd7f2c8
Create Date: 2026-12-14 21:40:16.000000

"""

from collections.abc import Sequence

import sqlalchemy as sa

from alembic import op

# revision identifiers, used by Alembic.
revision: str = "bbbed2d9565a"
down_revision: str | Sequence[str] | None = "695e1fd7f2c8"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    """Agrega la columna estado ('activo', 'finalizado', 'cancelado') a viaje."""
    op.add_column(
        "viaje",
        sa.Column(
            "estado",
            sa.String(length=20),
            nullable=False,
            server_default="activo",
        ),
    )
    op.execute(sa.text("UPDATE viaje SET estado = 'cancelado' WHERE active = false"))


def downgrade() -> None:
    """Elimina la columna estado de viaje."""
    op.drop_column("viaje", "estado")
