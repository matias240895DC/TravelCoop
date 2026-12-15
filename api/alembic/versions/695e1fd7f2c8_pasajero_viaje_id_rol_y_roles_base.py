"""pasajero_viaje_id_rol_y_roles_base

Revision ID: 695e1fd7f2c8
Revises: 3c6da6a4a0c7
Create Date: 2026-12-14 19:35:07.222025

"""

from collections.abc import Sequence

import sqlalchemy as sa

from alembic import op

# revision identifiers, used by Alembic.
revision: str = "695e1fd7f2c8"
down_revision: str | Sequence[str] | None = "3c6da6a4a0c7"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

ROLES_PARAMETRO = (
    ("admin", "Administra usuarios y roles, y ve todos los viajes y solicitudes"),
    ("organizador", "Publica y gestiona sus propios viajes y aprueba solicitudes"),
    ("pasajero", "Participa en viajes organizados por otros usuarios"),
)


def upgrade() -> None:
    """Precarga roles parámetro (admin, organizador, pasajero) y reemplaza rol_participacion por FK id_rol."""
    conn = op.get_bind()

    cantidad_roles = conn.execute(sa.text("SELECT COUNT(*) FROM rol")).scalar_one()
    if cantidad_roles == 0:
        conn.execute(
            sa.text("SELECT setval(pg_get_serial_sequence('rol', 'id'), 1, false)")
        )

    for nombre, descripcion in ROLES_PARAMETRO:
        conn.execute(
            sa.text(
                "INSERT INTO rol (nombre, descripcion, active) "
                "VALUES (:nombre, :descripcion, true) "
                "ON CONFLICT (nombre) DO NOTHING"
            ),
            {"nombre": nombre, "descripcion": descripcion},
        )

    op.add_column("pasajero_viaje", sa.Column("id_rol", sa.Integer(), nullable=True))

    op.execute(
        sa.text(
            "UPDATE pasajero_viaje pv "
            "SET id_rol = r.id "
            "FROM rol r "
            "WHERE r.nombre = lower(trim(pv.rol_participacion))"
        )
    )
    op.execute(
        sa.text(
            "UPDATE pasajero_viaje "
            "SET id_rol = (SELECT id FROM rol WHERE nombre = 'pasajero') "
            "WHERE id_rol IS NULL"
        )
    )

    op.alter_column("pasajero_viaje", "id_rol", nullable=False)
    op.create_foreign_key(
        "fk_pasajero_viaje_id_rol_rol",
        "pasajero_viaje",
        "rol",
        ["id_rol"],
        ["id"],
    )
    op.drop_column("pasajero_viaje", "rol_participacion")


def downgrade() -> None:
    """Restaura rol_participacion desde rol.nombre y elimina la FK id_rol."""
    op.add_column(
        "pasajero_viaje",
        sa.Column("rol_participacion", sa.String(length=30), nullable=True),
    )
    op.execute(
        sa.text(
            "UPDATE pasajero_viaje pv "
            "SET rol_participacion = r.nombre "
            "FROM rol r "
            "WHERE r.id = pv.id_rol"
        )
    )
    op.alter_column("pasajero_viaje", "rol_participacion", nullable=False)
    op.drop_constraint(
        "fk_pasajero_viaje_id_rol_rol", "pasajero_viaje", type_="foreignkey"
    )
    op.drop_column("pasajero_viaje", "id_rol")
