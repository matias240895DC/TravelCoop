"""unique_y_rango_en_calificacion

Revision ID: d4e8b2a19c63
Revises: bbbed2d9565a
Create Date: 2026-12-15 16:18:00.000000

"""

from collections.abc import Sequence

from alembic import op

# revision identifiers, used by Alembic.
revision: str = "d4e8b2a19c63"
down_revision: str | Sequence[str] | None = "bbbed2d9565a"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    """Evita calificaciones duplicadas en un mismo viaje y exige puntuación entre 1 y 5."""
    op.create_unique_constraint(
        "uq_calificacion_viaje_calificador_calificado",
        "calificacion",
        ["id_viaje", "id_usuario_calificador", "id_usuario_calificado"],
    )
    op.create_check_constraint(
        "ck_calificacion_puntuacion_rango",
        "calificacion",
        "puntuacion >= 1 AND puntuacion <= 5",
    )


def downgrade() -> None:
    """Elimina las restricciones de unicidad y rango de calificacion."""
    op.drop_constraint(
        "ck_calificacion_puntuacion_rango", "calificacion", type_="check"
    )
    op.drop_constraint(
        "uq_calificacion_viaje_calificador_calificado",
        "calificacion",
        type_="unique",
    )
