from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from config.bd.models import Rol
from schemas.rol import RolCreate, RolFiltros, RolUpdate

# Roles que usa el código: el registro busca "usuario" y require_admin busca "admin".
# No se pueden renombrar ni desactivar, porque la app dejaría de funcionar.
ROLES_BASE = ("usuario", "admin")


def _buscar_rol(db: Session, id_rol: int) -> Rol:
    """Devuelve el rol o responde 404 si no existe."""
    rol = db.get(Rol, id_rol)
    if rol is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"El rol con ID {id_rol} no existe.",
        )
    return rol


def _verificar_nombre_libre(
    db: Session, nombre: str, id_rol: int | None = None
) -> None:
    """Responde 409 si otro rol ya usa ese nombre."""
    consulta = select(Rol).where(Rol.nombre == nombre)
    if id_rol is not None:
        consulta = consulta.where(Rol.id != id_rol)
    if db.scalars(consulta).first() is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"Ya existe un rol llamado '{nombre}'.",
        )


def _proteger_rol_base(rol: Rol, accion: str) -> None:
    """Responde 400 si se intenta cambiar un rol que el código necesita."""
    if rol.nombre in ROLES_BASE:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"El rol '{rol.nombre}' es del sistema y no se puede {accion}.",
        )


def filtrar_roles(db: Session, filtros: RolFiltros) -> list[Rol]:
    """Devuelve los roles que cumplen los filtros enviados, ordenados por id."""
    consulta = select(Rol)
    if filtros.nombre:
        consulta = consulta.where(Rol.nombre.ilike(f"%{filtros.nombre}%"))
    if filtros.active is not None:
        consulta = consulta.where(Rol.active.is_(filtros.active))
    return list(db.scalars(consulta.order_by(Rol.id)))


def crear_rol(db: Session, datos: RolCreate) -> Rol:
    """Crea un rol nuevo, activo. Responde 409 si el nombre ya existe."""
    nombre = datos.nombre.strip().lower()
    _verificar_nombre_libre(db, nombre)

    rol = Rol(nombre=nombre, descripcion=datos.descripcion, active=True)
    db.add(rol)
    db.commit()
    db.refresh(rol)
    return rol


def editar_rol(db: Session, id_rol: int, datos: RolUpdate) -> Rol:
    """Cambia solo los campos enviados. Los roles base no se pueden renombrar."""
    rol = _buscar_rol(db, id_rol)
    cambios = datos.model_dump(exclude_unset=True)

    if cambios.get("nombre"):
        cambios["nombre"] = cambios["nombre"].strip().lower()
        if cambios["nombre"] != rol.nombre:
            _proteger_rol_base(rol, "renombrar")
            _verificar_nombre_libre(db, cambios["nombre"], id_rol)

    for campo, valor in cambios.items():
        setattr(rol, campo, valor)

    db.commit()
    db.refresh(rol)
    return rol


def activar_rol(db: Session, id_rol: int) -> Rol:
    """Vuelve a habilitar un rol."""
    rol = _buscar_rol(db, id_rol)
    rol.active = True
    db.commit()
    db.refresh(rol)
    return rol


def desactivar_rol(db: Session, id_rol: int) -> Rol:
    """Desactiva un rol. Los roles base no se pueden desactivar."""
    rol = _buscar_rol(db, id_rol)
    _proteger_rol_base(rol, "desactivar")
    rol.active = False
    db.commit()
    db.refresh(rol)
    return rol
    