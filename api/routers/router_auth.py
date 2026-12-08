from typing import Annotated

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from config.bd.database import get_db
from controllers import auth as auth_controller
from schemas.auth import LoginRequest, RegistroRequest, TokenResponse, UsuarioResponse

router = APIRouter(prefix="/auth", tags=["Auth"])


@router.post(
    "/registro",
    summary="Registrar un usuario",
    response_model=UsuarioResponse,
    status_code=201,
)
def registro(
    datos: RegistroRequest, db: Annotated[Session, Depends(get_db)]
) -> UsuarioResponse:
    return auth_controller.registrar(db, datos)


@router.post("/login", summary="Iniciar sesión", response_model=TokenResponse)
def login(
    datos: LoginRequest, db: Annotated[Session, Depends(get_db)]
) -> TokenResponse:
    return auth_controller.iniciar_sesion(db, datos)