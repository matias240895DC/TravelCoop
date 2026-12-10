"""cargar roles y usuario admin

Revision ID: 817cfe7a3e8f
Revises: 6239a6ff6c18
Create Date: 2026-12-09

"""
import os
from collections.abc import Sequence

import bcrypt
import sqlalchemy as sa

from alembic import op

# revision identifiers, used by Alembic.
revision: str = "817cfe7a3e8f"
down_revision: str | Sequence[str] | None = "6239a6ff6c18"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

# Roles que necesita la app. El registro de usuarios busca "usuario"
# y require_admin busca "admin". Si no existen, el registro da error 500.
ROLES = (
    ("usuario", "Publica viajes, gestiona sus solicitudes y pide lugar en viajes ajenos"),
    ("admin", "Ve todos los viajes y solicitudes, y bloquea o desbloquea usuarios"),
)


def _datos_admin() -> dict[str, str] | None:
    """Lee los datos del admin del .env. Devuelve None si falta el email o la clave."""
    email = os.environ.get("ADMIN_EMAIL", "").strip().lower()
    password = os.environ.get("ADMIN_PASSWORD", "")
    if not email or not password:
        return None
    return {
        "email": email,
        "password": password,
        "nombre": os.environ.get("ADMIN_NOMBRE", "Admin"),
        "apellido": os.environ.get("ADMIN_APELLIDO", "TravelCoop"),
        "dni": os.environ.get("ADMIN_DNI", "00000000"),
    }


def upgrade() -> None:
    """Carga los roles y crea el usuario administrador (RF-01)."""
    conexion = op.get_bind()

    # 1. Roles. ON CONFLICT DO NOTHING: si el rol ya existe, no lo duplica.
    for nombre, descripcion in ROLES:
        conexion.execute(
            sa.text(
                "INSERT INTO rol (nombre, active, descripcion) "
                "VALUES (:nombre, true, :descripcion) "
                "ON CONFLICT (nombre) DO NOTHING"
            ),
            {"nombre": nombre, "descripcion": descripcion},
        )

    # 2. Usuario admin. Los datos salen del .env, nunca del código.
    datos = _datos_admin()
    if datos is None:
        print("Aviso: faltan ADMIN_EMAIL o ADMIN_PASSWORD en el .env. No se creó el admin.")
        return

    id_admin = conexion.execute(
        sa.text("SELECT id FROM usuario WHERE email = :email"),
        {"email": datos["email"]},
    ).scalar()

    if id_admin is None:
        # Mismo hash que usa el registro (bcrypt), así el admin puede hacer login.
        password_hash = bcrypt.hashpw(
            datos["password"].encode("utf-8"), bcrypt.gensalt()
        ).decode("utf-8")
        id_admin = conexion.execute(
            sa.text(
                "INSERT INTO usuario (nombre, apellido, dni, email, password, active) "
                "VALUES (:nombre, :apellido, :dni, :email, :password, true) "
                "RETURNING id"
            ),
            {
                "nombre": datos["nombre"],
                "apellido": datos["apellido"],
                "dni": datos["dni"],
                "email": datos["email"],
                "password": password_hash,
            },
        ).scalar_one()

    # 3. Darle el rol admin, solo si todavía no lo tiene.
    conexion.execute(
        sa.text(
            "INSERT INTO integra_rol (id_usuario, id_rol) "
            "SELECT :id_usuario, r.id FROM rol r "
            "WHERE r.nombre = 'admin' "
            "AND NOT EXISTS ("
            "  SELECT 1 FROM integra_rol ir "
            "  WHERE ir.id_usuario = :id_usuario AND ir.id_rol = r.id"
            ")"
        ),
        {"id_usuario": id_admin},
    )


def downgrade() -> None:
    """Deshace lo anterior: borra el admin y los roles que nadie use."""
    conexion = op.get_bind()

    datos = _datos_admin()
    if datos is not None:
        conexion.execute(
            sa.text(
                "DELETE FROM integra_rol WHERE id_usuario IN "
                "(SELECT id FROM usuario WHERE email = :email)"
            ),
            {"email": datos["email"]},
        )
        conexion.execute(
            sa.text("DELETE FROM usuario WHERE email = :email"),
            {"email": datos["email"]},
        )

    # Solo borra un rol si ningún usuario lo tiene asignado.
    conexion.execute(
        sa.text(
            "DELETE FROM rol WHERE nombre IN ('usuario', 'admin') "
            "AND NOT EXISTS (SELECT 1 FROM integra_rol ir WHERE ir.id_rol = rol.id)"
        )
    )
