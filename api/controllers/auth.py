from sqlalchemy.orm import Session

from schemas.auth import LoginRequest, RegistroRequest, TokenResponse, UsuarioResponse
from services import auth as auth_service


def registrar(db: Session, datos: RegistroRequest) -> UsuarioResponse:
    usuario = auth_service.registrar_usuario(db, datos)
    return UsuarioResponse.model_validate(usuario)


def iniciar_sesion(db: Session, datos: LoginRequest) -> TokenResponse:
    return auth_service.iniciar_sesion(db, datos)