"""unifica heads duplicados de migraciones

Revision ID: 3c6da6a4a0c7
Revises: 18db5c8a9733, b2d9e4c61a07
Create Date: 2026-12-13 23:24:51.068789

"""

from collections.abc import Sequence

# revision identifiers, used by Alembic.
revision: str = "3c6da6a4a0c7"
down_revision: str | Sequence[str] | None = ("18db5c8a9733", "b2d9e4c61a07")
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    """Upgrade schema."""


def downgrade() -> None:
    """Downgrade schema."""
