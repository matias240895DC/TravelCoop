from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from config.bd.models import IntegraRol, Rol
from schemas.rol import RolCreate, RolFiltros, RolUpdate


def obtener_rol_activo(db: Session, nombre: str) -> Rol:
    """Busca un rol activo por nombre en la tabla parámetro 'rol'."""
    rol = db.scalars(
        select(Rol).where(Rol.nombre == nombre, Rol.active.is_(True))
    ).first()
    if rol is None:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"El rol '{nombre}' no está configurado o está inactivo en la base de datos.",
        )
    return rol


def asignar_rol_usuario(db: Session, id_usuario: int, id_rol: int) -> None:
    """Asigna el rol al usuario en integra_rol si todavía no lo tiene."""
    existente = db.scalars(
        select(IntegraRol).where(
            IntegraRol.id_usuario == id_usuario,
            IntegraRol.id_rol == id_rol,
        )
    ).first()
    if existente is None:
        db.add(IntegraRol(id_usuario=id_usuario, id_rol=id_rol))


def obtener_roles_usuario(db: Session, id_usuario: int) -> list[str]:
    """Devuelve los nombres de los roles activos asignados al usuario en integra_rol."""
    return list(
        db.scalars(
            select(Rol.nombre)
            .join(IntegraRol, IntegraRol.id_rol == Rol.id)
            .where(
                IntegraRol.id_usuario == id_usuario,
                Rol.active.is_(True),
            )
            .order_by(Rol.id)
        ).all()
    )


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
    """Responde 400 si se intenta modificar un rol del sistema."""
    if rol.nombre in ("admin", "organizador", "pasajero"):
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
    """Cambia solo los campos enviados. Los roles del sistema no se pueden renombrar."""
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
    """Desactiva un rol. Los roles del sistema no se pueden desactivar."""
    rol = _buscar_rol(db, id_rol)
    _proteger_rol_base(rol, "desactivar")
    rol.active = False
    db.commit()
    db.refresh(rol)
    return rol
