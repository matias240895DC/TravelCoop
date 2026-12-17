from typing import Annotated

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from config.bd.database import get_db
from config.bd.models import Usuario
from config.helpers.seguridad import get_current_user
from controllers import usuario as usuario_controller
from schemas.usuario import UsuarioResponse

# Rutas del propio usuario logueado. Solo piden token (get_current_user),
# no piden ser admin. Sin token responde 401; si está bloqueado, 403.
router = APIRouter(prefix="/usuarios", tags=["Perfil"])


@router.get(
    "/me",
    summary="Ver mi perfil",
    response_model=UsuarioResponse,
)
def ver_mi_perfil(
    db: Annotated[Session, Depends(get_db)],
    usuario_actual: Annotated[Usuario, Depends(get_current_user)],
) -> UsuarioResponse:
    return usuario_controller.ver_mi_perfil(db, usuario_actual)