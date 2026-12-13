"""merge heads

Revision ID: f3e2f0c7019a
Revises: 50db553abae5, 8a260e593400
Create Date: 2026-12-12 19:35:30.158851

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'f3e2f0c7019a'
down_revision: Union[str, Sequence[str], None] = ('50db553abae5', '8a260e593400')
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    pass


def downgrade() -> None:
    """Downgrade schema."""
    pass
