from typing import Annotated

from fastapi import Depends, HTTPException, status
from sqlalchemy.orm import Session

from config.bd.database import get_db
from config.bd.models import Usuario
from services.admin import es_admin


def get_current_user() -> Usuario:
    """PROVISORIA: se reemplaza por la de Letizia (login con JWT)."""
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