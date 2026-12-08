from typing import Annotated

import jwt
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from config.bd.database import get_db
from config.bd.models import Usuario
from config.settings import settings
from services.admin import es_admin

# Lee el header "Authorization: Bearer <token>" y activa el botón Authorize de Swagger.
esquema_bearer = HTTPBearer(auto_error=False)


def get_current_user(
    credenciales: Annotated[
        HTTPAuthorizationCredentials | None, Depends(esquema_bearer)
    ],
    db: Annotated[Session, Depends(get_db)],
) -> Usuario:
    """Devuelve el usuario dueño del token. 401 si falta o es inválido, 403 si está bloqueado."""
    error_401 = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Token faltante o inválido",
        headers={"WWW-Authenticate": "Bearer"},
    )

    if credenciales is None:
        raise error_401

    try:
        payload = jwt.decode(
            credenciales.credentials,
            settings.jwt_secret,
            algorithms=[settings.jwt_algorithm],
        )
        id_usuario = int(payload["sub"])
    except (jwt.InvalidTokenError, KeyError, ValueError):
        raise error_401 from None

    usuario = db.get(Usuario, id_usuario)
    if usuario is None:
        raise error_401

    if not usuario.active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Usuario bloqueado",
        )

    return usuario
    raise HTTPException(
        status_code=status.HTTP_501_NOT_IMPLEMENTED,
        detail="La autenticación todavía no está conectada",
    )


def require_admin(
    usuario: Annotated[Usuario, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
) -> Usuario:
    """Deja pasar solo a usuarios admin que no estén bloqueados."""
    if not usuario.active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Usuario bloqueado",
        )
    if not es_admin(db, usuario.id):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Se necesita rol de administrador",
        )
    return usuario