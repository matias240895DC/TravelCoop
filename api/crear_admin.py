"""Crea el usuario administrador usando el rol admin precargado por migraciones (RF-01).

Uso, parado en la carpeta api/:
    docker compose exec app python crear_admin.py

También corre automáticamente desde docker-compose.yml tras `alembic upgrade head`.
Lee ADMIN_EMAIL, ADMIN_PASSWORD, ADMIN_NOMBRE, ADMIN_APELLIDO y ADMIN_DNI del .env.
Se puede correr varias veces: lo que ya existe no se duplica.
"""

import sys

from sqlalchemy import or_, select
from sqlalchemy.orm import Session

from config.bd.database import SessionLocal
from config.bd.models import Rol, Usuario
from config.settings import settings
from services.auth import hashear_password
from services.rol import asignar_rol_usuario, obtener_rol_activo


def crear_usuario_admin(db: Session, rol_admin: Rol) -> None:
    """Crea el admin con los datos del .env si aún no existe."""
    email = settings.admin_email.strip().lower()
    password = settings.admin_password
    if not email or not password:
        print(
            "AVISO: Faltan ADMIN_EMAIL o ADMIN_PASSWORD en el .env. "
            "Se omitió la creación automática del admin."
        )
        return

    admin = db.scalars(
        select(Usuario).where(
            or_(Usuario.email == email, Usuario.dni == settings.admin_dni)
        )
    ).first()
    if admin is None:
        admin = Usuario(
            nombre=settings.admin_nombre,
            apellido=settings.admin_apellido,
            dni=settings.admin_dni,
            email=email,
            password=hashear_password(password),
            active=True,
        )
        db.add(admin)
        db.flush()
        print(f"Usuario admin creado: {email}")
    else:
        print(f"Usuario admin ya existente: {admin.email}")

    asignar_rol_usuario(db, admin.id, rol_admin.id)
    print(f"Rol '{rol_admin.nombre}' (id={rol_admin.id}) verificado.")


def main() -> int:
    db = SessionLocal()
    try:
        rol_admin = obtener_rol_activo(db, "admin")
        crear_usuario_admin(db, rol_admin)
        db.commit()  # Todo se guarda junto al final.
        return 0
    finally:
        db.close()


if __name__ == "__main__":
    sys.exit(main())
