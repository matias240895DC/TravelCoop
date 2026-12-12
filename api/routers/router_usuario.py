from typing import Annotated

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from config.bd.database import get_db
from config.bd.models import Usuario
from config.helpers.seguridad import require_admin
from controllers import usuario as usuario_controller
from schemas.usuario import (
    UsuarioCreate,
    UsuarioFiltros,
    UsuarioResponse,
    UsuarioUpdate,
)

# Todas las rutas de este archivo pasan primero por require_admin:
# sin token responde 401, y si el usuario no es admin responde 403.
router = APIRouter(
    prefix="/usuarios",
    tags=["Usuarios"],
    dependencies=[Depends(require_admin)],
)


@router.get(
    "",
    summary="Filtrar usuarios",
    response_model=list[UsuarioResponse],
)
def filtrar_usuarios(
    filtros: Annotated[UsuarioFiltros, Query()],
    db: Annotated[Session, Depends(get_db)],
) -> list[UsuarioResponse]:
    return usuario_controller.filtrar_usuarios(db, filtros)


@router.post(
    "",
    summary="Crear un usuario",
    response_model=UsuarioResponse,
    status_code=status.HTTP_201_CREATED,
)
def crear_usuario(
    datos: UsuarioCreate,
    db: Annotated[Session, Depends(get_db)],
) -> UsuarioResponse:
    return usuario_controller.crear_usuario(db, datos)


@router.patch(
    "/{id_usuario}",
    summary="Editar un usuario",
    response_model=UsuarioResponse,
)
def editar_usuario(
    id_usuario: int,
    datos: UsuarioUpdate,
    db: Annotated[Session, Depends(get_db)],
) -> UsuarioResponse:
    return usuario_controller.editar_usuario(db, id_usuario, datos)


@router.patch(
    "/{id_usuario}/activar",
    summary="Activar un usuario",
    response_model=UsuarioResponse,
)
def activar_usuario(
    id_usuario: int,
    db: Annotated[Session, Depends(get_db)],
) -> UsuarioResponse:
    return usuario_controller.activar_usuario(db, id_usuario)


@router.patch(
    "/{id_usuario}/desactivar",
    summary="Desactivar (bloquear) un usuario",
    response_model=UsuarioResponse,
)
def desactivar_usuario(
    id_usuario: int,
    db: Annotated[Session, Depends(get_db)],
    admin: Annotated[Usuario, Depends(require_admin)],
) -> UsuarioResponse:
    return usuario_controller.desactivar_usuario(db, id_usuario, admin.id)