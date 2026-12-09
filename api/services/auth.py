from datetime import UTC, datetime, timedelta

import bcrypt
import jwt
from fastapi import HTTPException, status
from sqlalchemy import or_, select
from sqlalchemy.orm import Session

from config.bd.models import IntegraRol, Rol, Usuario
from config.settings import settings
from schemas.auth import LoginRequest, RegistroRequest, TokenResponse

# Nombre del rol que reciben todos los que se registran, tal como figura en la tabla "rol".
NOMBRE_ROL_USUARIO = "usuario"


def hashear_password(password: str) -> str:
    """Convierte la contraseña en un hash bcrypt para guardarla en la base."""
    sal = bcrypt.gensalt()
    hash_bytes = bcrypt.hashpw(password.encode("utf-8"), sal)
    return hash_bytes.decode("utf-8")


def verificar_password(password: str, password_hash: str) -> bool:
    """Devuelve True si la contraseña corresponde al hash guardado."""
    return bcrypt.checkpw(password.encode("utf-8"), password_hash.encode("utf-8"))


def crear_token_acceso(id_usuario: int) -> str:
    """Crea un token JWT con el id del usuario y una fecha de vencimiento."""
    vence = datetime.now(UTC) + timedelta(minutes=settings.jwt_expire_minutes)
    payload = {"sub": str(id_usuario), "exp": vence}
    return jwt.encode(payload, settings.jwt_secret, algorithm=settings.jwt_algorithm)


def registrar_usuario(db: Session, datos: RegistroRequest) -> Usuario:
    """Crea un usuario nuevo con rol "usuario" y la contraseña hasheada."""
    email = datos.email.lower()

    repetido = db.scalars(
        select(Usuario).where(or_(Usuario.email == email, Usuario.dni == datos.dni))
    ).first()
    if repetido is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="El email o el DNI ya están registrados",
        )

    rol = db.scalars(
        select(Rol).where(Rol.nombre == NOMBRE_ROL_USUARIO, Rol.active.is_(True))
    ).first()
    if rol is None:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="El rol 'usuario' no está configurado en la base de datos",
        )

    usuario = Usuario(
        nombre=datos.nombre,
        apellido=datos.apellido,
        dni=datos.dni,
        email=email,
        password=hashear_password(datos.password),
    )
    db.add(usuario)
    db.flush()
    db.add(IntegraRol(id_usuario=usuario.id, id_rol=rol.id))
    db.commit()
    db.refresh(usuario)
    return usuario


def iniciar_sesion(db: Session, datos: LoginRequest) -> TokenResponse:
    """Valida email y contraseña y devuelve un token de acceso."""
    usuario = db.scalars(
        select(Usuario).where(Usuario.email == datos.email.lower())
    ).first()

    if usuario is None or not verificar_password(datos.password, usuario.password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Email o contraseña incorrectos",
        )

    if not usuario.active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Usuario bloqueado",
        )

    return TokenResponse(access_token=crear_token_acceso(usuario.id))