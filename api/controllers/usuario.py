from sqlalchemy.orm import Session

from config.bd.models import Usuario
from schemas.usuario import (
    UsuarioCreate,
    UsuarioFiltros,
    UsuarioResponse,
    UsuarioUpdate,
)
from services import rol as rol_service
from services import usuario as usuario_service

# El controller recibe el pedido del router, llama al service
# y devuelve la respuesta con la forma del schema. No tiene lógica de negocio.


def _armar_usuario_response(db: Session, usuario: Usuario) -> UsuarioResponse:
    return UsuarioResponse.model_validate(usuario).model_copy(
        update={"roles": rol_service.obtener_roles_usuario(db, usuario.id)}
    )


def filtrar_usuarios(db: Session, filtros: UsuarioFiltros) -> list[UsuarioResponse]:
    usuarios = usuario_service.filtrar_usuarios(db, filtros)
    return [_armar_usuario_response(db, u) for u in usuarios]


def crear_usuario(db: Session, datos: UsuarioCreate) -> UsuarioResponse:
    usuario = usuario_service.crear_usuario(db, datos)
    return _armar_usuario_response(db, usuario)


def editar_usuario(
    db: Session, id_usuario: int, datos: UsuarioUpdate
) -> UsuarioResponse:
    usuario = usuario_service.editar_usuario(db, id_usuario, datos)
    return _armar_usuario_response(db, usuario)


def activar_usuario(db: Session, id_usuario: int) -> UsuarioResponse:
    usuario = usuario_service.activar_usuario(db, id_usuario)
    return _armar_usuario_response(db, usuario)


def desactivar_usuario(
    db: Session, id_usuario: int, id_admin_actual: int
) -> UsuarioResponse:
    usuario = usuario_service.desactivar_usuario(db, id_usuario, id_admin_actual)
    return _armar_usuario_response(db, usuario)

def ver_mi_perfil(db: Session, usuario_actual: Usuario) -> UsuarioResponse:
    return _armar_usuario_response(db, usuario_actual)
