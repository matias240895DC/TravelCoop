"""merge heads

Revision ID: f3e2f0c7019a
Revises: 50db553abae5, 8a260e593400
Create Date: 2026-12-12 19:35:30.158851

"""
from collections.abc import Sequence

# revision identifiers, used by Alembic.
revision: str = 'f3e2f0c7019a'
down_revision: str | Sequence[str] | None = ('50db553abae5', '8a260e593400')
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    """Upgrade schema."""


def downgrade() -> None:
    """Downgrade schema."""
