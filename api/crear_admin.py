"""Crea el usuario administrador usando el rol admin precargado por migraciones (RF-01).

Uso, parado en la carpeta api/:
    docker compose exec app python crear_admin.py

Lee ADMIN_EMAIL, ADMIN_PASSWORD, ADMIN_NOMBRE, ADMIN_APELLIDO y ADMIN_DNI del .env.
Se puede correr varias veces: lo que ya existe no se duplica.
"""

import sys

from sqlalchemy import select
from sqlalchemy.orm import Session

from config.bd.database import SessionLocal
from config.bd.models import Rol, Usuario
from config.settings import settings
from services.auth import hashear_password
from services.rol import asignar_rol_usuario, obtener_rol_activo


def crear_usuario_admin(db: Session, rol_admin: Rol) -> bool:
    """Crea el admin con los datos del .env. Devuelve False si faltan datos."""
    email = settings.admin_email.strip().lower()
    password = settings.admin_password
    if not email or not password:
        print("Faltan ADMIN_EMAIL o ADMIN_PASSWORD en el .env. No se creó el admin.")
        return False

    admin = db.scalars(select(Usuario).where(Usuario.email == email)).first()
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
        print(f"Usuario admin ya existente: {email}")

    asignar_rol_usuario(db, admin.id, rol_admin.id)
    print(f"Rol '{rol_admin.nombre}' (id={rol_admin.id}) verificado.")
    return True


def main() -> int:
    db = SessionLocal()
    try:
        rol_admin = obtener_rol_activo(db, "admin")
        ok = crear_usuario_admin(db, rol_admin)
        db.commit()  # Todo se guarda junto al final.
        return 0 if ok else 1
    finally:
        db.close()


if __name__ == "__main__":
    sys.exit(main())
