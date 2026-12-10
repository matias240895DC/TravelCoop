from sqlalchemy.orm import Session

from schemas.usuario import (
    UsuarioCreate,
    UsuarioFiltros,
    UsuarioResponse,
    UsuarioUpdate,
)
from services import usuario as usuario_service

# El controller recibe el pedido del router, llama al service
# y devuelve la respuesta con la forma del schema. No tiene lógica de negocio.


def filtrar_usuarios(db: Session, filtros: UsuarioFiltros) -> list[UsuarioResponse]:
    usuarios = usuario_service.filtrar_usuarios(db, filtros)
    return [UsuarioResponse.model_validate(u) for u in usuarios]


def crear_usuario(db: Session, datos: UsuarioCreate) -> UsuarioResponse:
    usuario = usuario_service.crear_usuario(db, datos)
    return UsuarioResponse.model_validate(usuario)


def editar_usuario(
    db: Session, id_usuario: int, datos: UsuarioUpdate
) -> UsuarioResponse:
    usuario = usuario_service.editar_usuario(db, id_usuario, datos)
    return UsuarioResponse.model_validate(usuario)


def activar_usuario(db: Session, id_usuario: int) -> UsuarioResponse:
    usuario = usuario_service.activar_usuario(db, id_usuario)
    return UsuarioResponse.model_validate(usuario)


def desactivar_usuario(
    db: Session, id_usuario: int, id_admin_actual: int
) -> UsuarioResponse:
    usuario = usuario_service.desactivar_usuario(db, id_usuario, id_admin_actual)
    return UsuarioResponse.model_validate(usuario)