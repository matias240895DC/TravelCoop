"""unifica heads de migraciones

Revision ID: 5ecaf2b74f32
Revises: 50db553abae5, 8a260e593400
Create Date: 2026-12-12 19:05:53.970345

"""
from collections.abc import Sequence

# revision identifiers, used by Alembic.
revision: str = '5ecaf2b74f32'
down_revision: str | Sequence[str] | None = ('50db553abae5', '8a260e593400')
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    """Upgrade schema."""


def downgrade() -> None:
    """Downgrade schema."""
