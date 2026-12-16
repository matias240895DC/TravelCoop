from fastapi import HTTPException, status
from sqlalchemy import or_, select
from sqlalchemy.orm import Session

from config.bd.models import IntegraRol, Rol, Usuario
from schemas.usuario import UsuarioCreate, UsuarioFiltros, UsuarioUpdate
from services.auth import hashear_password


def _buscar_usuario(db: Session, id_usuario: int) -> Usuario:
    """Devuelve el usuario o responde 404 si no existe."""
    usuario = db.get(Usuario, id_usuario)
    if usuario is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"El usuario con ID {id_usuario} no existe.",
        )
    return usuario


def _buscar_rol_activo(db: Session, nombre_rol: str) -> Rol:
    """Busca el rol por nombre. Responde 400 si no existe o está desactivado."""
    rol = db.scalars(select(Rol).where(Rol.nombre == nombre_rol)).first()
    if rol is None or not rol.active:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"El rol '{nombre_rol}' no existe o está desactivado.",
        )
    return rol


def filtrar_usuarios(db: Session, filtros: UsuarioFiltros) -> list[Usuario]:
    """Devuelve los usuarios que cumplen los filtros enviados, ordenados por id."""
    consulta = select(Usuario)

    # ilike busca sin importar mayúsculas: "ana" encuentra "Ana" y "Mariana".
    if filtros.nombre:
        consulta = consulta.where(Usuario.nombre.ilike(f"%{filtros.nombre}%"))
    if filtros.apellido:
        consulta = consulta.where(Usuario.apellido.ilike(f"%{filtros.apellido}%"))
    if filtros.email:
        consulta = consulta.where(Usuario.email.ilike(f"%{filtros.email}%"))
    if filtros.dni:
        consulta = consulta.where(Usuario.dni == filtros.dni)
    if filtros.active is not None:
        consulta = consulta.where(Usuario.active.is_(filtros.active))

    return list(db.scalars(consulta.order_by(Usuario.id)))


def crear_usuario(db: Session, datos: UsuarioCreate) -> Usuario:
    """Crea un usuario con la contraseña hasheada y, si se indica, le asigna el rol pedido."""
    email = datos.email.lower()

    repetido = db.scalars(
        select(Usuario).where(or_(Usuario.email == email, Usuario.dni == datos.dni))
    ).first()
    if repetido is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="El email o el DNI ya están registrados.",
        )

    rol = _buscar_rol_activo(db, datos.rol) if datos.rol else None

    usuario = Usuario(
        nombre=datos.nombre,
        apellido=datos.apellido,
        dni=datos.dni,
        email=email,
        password=hashear_password(datos.password),
        telefono=datos.telefono,
        direccion=datos.direccion,
        active=True,
    )
    db.add(usuario)
    db.flush()  # Asigna el id al usuario sin cerrar la operación todavía.

    if rol is not None:
        db.add(IntegraRol(id_usuario=usuario.id, id_rol=rol.id))
    db.commit()  # Usuario y rol se guardan juntos: o los dos, o ninguno.
    db.refresh(usuario)
    return usuario


def editar_usuario(db: Session, id_usuario: int, datos: UsuarioUpdate) -> Usuario:
    """Cambia solo los campos enviados. Responde 409 si el email nuevo ya está en uso."""
    usuario = _buscar_usuario(db, id_usuario)
    cambios = datos.model_dump(exclude_unset=True)

    if cambios.get("email"):
        cambios["email"] = cambios["email"].lower()
        otro = db.scalars(
            select(Usuario).where(
                Usuario.email == cambios["email"], Usuario.id != id_usuario
            )
        ).first()
        if otro is not None:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Ese email ya lo usa otro usuario.",
            )

    for campo, valor in cambios.items():
        setattr(usuario, campo, valor)

    db.commit()
    db.refresh(usuario)
    return usuario


def activar_usuario(db: Session, id_usuario: int) -> Usuario:
    """Vuelve a habilitar a un usuario bloqueado."""
    usuario = _buscar_usuario(db, id_usuario)
    if usuario.active:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="El usuario ya se encuentra activado.",
        )
    usuario.active = True
    db.commit()
    db.refresh(usuario)
    return usuario


def desactivar_usuario(db: Session, id_usuario: int, id_admin_actual: int) -> Usuario:
    """Bloquea a un usuario (RF-09): ya no puede hacer login ni usar la API.

    El admin no se puede bloquear a sí mismo, para no quedar todos afuera.
    """
    if id_usuario == id_admin_actual:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No podés desactivar tu propio usuario.",
        )
    usuario = _buscar_usuario(db, id_usuario)
    if not usuario.active:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="El usuario ya se encuentra desactivado.",
        )
    usuario.active = False
    db.commit()
    db.refresh(usuario)
    return usuario