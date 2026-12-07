from sqlalchemy.orm import Session

from schemas.admin import UsuarioAdmin
from services import admin as admin_service


def listar_usuarios(db: Session) -> list[UsuarioAdmin]:
    usuarios = admin_service.listar_usuarios(db)
    return [UsuarioAdmin.model_validate(u) for u in usuarios]
    