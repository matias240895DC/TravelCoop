"""agregar descripcion a vehiculo

Revision ID: c7b4e9a1d2f8
Revises: f3e2f0c7019a
Create Date: 2026-12-12 20:45:00.000000

"""

from collections.abc import Sequence

import sqlalchemy as sa

from alembic import op

# revision identifiers, used by Alembic.
revision: str = "c7b4e9a1d2f8"
down_revision: str | Sequence[str] | None = "f3e2f0c7019a"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.add_column("vehiculo", sa.Column("descripcion", sa.Text(), nullable=True))


def downgrade() -> None:
    op.drop_column("vehiculo", "descripcion")
