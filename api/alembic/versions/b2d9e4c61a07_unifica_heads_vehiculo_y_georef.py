"""unifica heads de vehiculo y georef

Revision ID: b2d9e4c61a07
Revises: 5ecaf2b74f32, c7b4e9a1d2f8
Create Date: 2026-12-13 14:00:00.000000

"""
from collections.abc import Sequence

# revision identifiers, used by Alembic.
revision: str = 'b2d9e4c61a07'
down_revision: str | Sequence[str] | None = ('5ecaf2b74f32', 'c7b4e9a1d2f8')
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    """Upgrade schema."""


def downgrade() -> None:
    """Downgrade schema."""