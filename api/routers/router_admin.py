from typing import Annotated

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from config.bd.database import get_db
from config.helpers.seguridad import require_admin
from controllers import admin as admin_controller
from schemas.admin import UsuarioAdmin

# Todas las rutas de este archivo pasan primero por require_admin.
router = APIRouter(
    prefix="/admin",
    tags=["Admin"],
    dependencies=[Depends(require_admin)],
)


@router.get(
    "/usuarios",
    summary="Listar todos los usuarios",
    response_model=list[UsuarioAdmin],
)
def listar_usuarios(db: Annotated[Session, Depends(get_db)]) -> list[UsuarioAdmin]:
    return admin_controller.listar_usuarios(db)