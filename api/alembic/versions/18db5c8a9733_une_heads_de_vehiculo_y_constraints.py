"""une las dos heads: 5ecaf2b74f32 (merge de Facu) y c7b4e9a1d2f8 (descripcion de vehiculo)

Revision ID: 18db5c8a9733
Revises: 5ecaf2b74f32, c7b4e9a1d2f8
Create Date: 2026-12-13 12:45:00

No cambia tablas: solo deja una única head para que "alembic upgrade head" funcione.
"""

from collections.abc import Sequence

# revision identifiers, used by Alembic.
revision: str = "18db5c8a9733"
down_revision: str | Sequence[str] | None = ("5ecaf2b74f32", "c7b4e9a1d2f8")
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    """Upgrade schema."""


def downgrade() -> None:
    """Downgrade schema."""
    