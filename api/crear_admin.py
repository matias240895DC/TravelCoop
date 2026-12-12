"""Crea los roles base y el usuario administrador (RF-01).

Uso, parada en la carpeta api/:
    docker compose exec app python crear_admin.py

Lee ADMIN_EMAIL, ADMIN_PASSWORD, ADMIN_NOMBRE, ADMIN_APELLIDO y ADMIN_DNI del .env.
Se puede correr varias veces: lo que ya existe no se duplica.
"""

import os
import sys

from sqlalchemy import select
from sqlalchemy.orm import Session

from config.bd.database import SessionLocal
from config.bd.models import IntegraRol, Rol, Usuario
from services.auth import hashear_password
from services.rol import ROLES_BASE

DESCRIPCIONES = {
    "usuario": "Publica viajes, gestiona sus solicitudes y pide lugar en viajes ajenos",
    "admin": "Administra usuarios y roles, y ve todos los viajes y solicitudes",
}


def crear_roles_base(db: Session) -> dict[str, Rol]:
    """Crea los roles "usuario" y "admin" si no existen. Devuelve los dos."""
    roles = {}
    for nombre in ROLES_BASE:
        rol = db.scalars(select(Rol).where(Rol.nombre == nombre)).first()
        if rol is None:
            rol = Rol(nombre=nombre, descripcion=DESCRIPCIONES[nombre], active=True)
            db.add(rol)
            db.flush()
            print(f"Rol creado: {nombre}")
        else:
            print(f"Rol ya existente: {nombre}")
        roles[nombre] = rol
    return roles


def crear_usuario_admin(db: Session, rol_admin: Rol) -> bool:
    """Crea el admin con los datos del .env. Devuelve False si faltan datos."""
    email = os.environ.get("ADMIN_EMAIL", "").strip().lower()
    password = os.environ.get("ADMIN_PASSWORD", "")
    if not email or not password:
        print("Faltan ADMIN_EMAIL o ADMIN_PASSWORD en el .env. No se creó el admin.")
        return False

    admin = db.scalars(select(Usuario).where(Usuario.email == email)).first()
    if admin is None:
        admin = Usuario(
            nombre=os.environ.get("ADMIN_NOMBRE", "Admin"),
            apellido=os.environ.get("ADMIN_APELLIDO", "TravelCoop"),
            dni=os.environ.get("ADMIN_DNI", "00000000"),
            email=email,
            password=hashear_password(password),
            active=True,
        )
        db.add(admin)
        db.flush()
        print(f"Usuario admin creado: {email}")
    else:
        print(f"Usuario admin ya existente: {email}")

    tiene_rol = db.scalars(
        select(IntegraRol).where(
            IntegraRol.id_usuario == admin.id, IntegraRol.id_rol == rol_admin.id
        )
    ).first()
    if tiene_rol is None:
        db.add(IntegraRol(id_usuario=admin.id, id_rol=rol_admin.id))
        print("Rol admin asignado.")
    return True


def main() -> int:
    db = SessionLocal()
    try:
        roles = crear_roles_base(db)
        ok = crear_usuario_admin(db, roles["admin"])
        db.commit()  # Todo se guarda junto al final.
        return 0 if ok else 1
    finally:
        db.close()


if __name__ == "__main__":
    sys.exit(main())