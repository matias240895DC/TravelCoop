from typing import Annotated

from fastapi import APIRouter, Depends, Request
from sqlalchemy.orm import Session

from config.bd.database import get_db
from config.helpers.limiter import LIMITE_AUTH, limiter
from controllers import auth as auth_controller
from schemas.auth import LoginRequest, RegistroRequest, TokenResponse, UsuarioResponse

router = APIRouter(prefix="/auth", tags=["Auth"])


@router.post(
    "/registro",
    summary="Registrar un usuario",
    response_model=UsuarioResponse,
    status_code=201,
)
@limiter.limit(LIMITE_AUTH)
def registro(
    request: Request,
    datos: RegistroRequest,
    db: Annotated[Session, Depends(get_db)],
) -> UsuarioResponse:
    return auth_controller.registrar(db, datos)


@router.post("/login", summary="Iniciar sesión", response_model=TokenResponse)
@limiter.limit(LIMITE_AUTH)
def login(
    request: Request,
    datos: LoginRequest,
    db: Annotated[Session, Depends(get_db)],
) -> TokenResponse:
    return auth_controller.iniciar_sesion(db, datos)