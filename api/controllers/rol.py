from sqlalchemy.orm import Session

from schemas.rol import RolCreate, RolFiltros, RolResponse, RolUpdate
from services import rol as rol_service

# El controller recibe el pedido del router, llama al service
# y devuelve la respuesta con la forma del schema. No tiene lógica de negocio.


def filtrar_roles(db: Session, filtros: RolFiltros) -> list[RolResponse]:
    roles = rol_service.filtrar_roles(db, filtros)
    return [RolResponse.model_validate(r) for r in roles]


def crear_rol(db: Session, datos: RolCreate) -> RolResponse:
    rol = rol_service.crear_rol(db, datos)
    return RolResponse.model_validate(rol)


def editar_rol(db: Session, id_rol: int, datos: RolUpdate) -> RolResponse:
    rol = rol_service.editar_rol(db, id_rol, datos)
    return RolResponse.model_validate(rol)


def activar_rol(db: Session, id_rol: int) -> RolResponse:
    rol = rol_service.activar_rol(db, id_rol)
    return RolResponse.model_validate(rol)


def desactivar_rol(db: Session, id_rol: int) -> RolResponse:
    rol = rol_service.desactivar_rol(db, id_rol)
    return RolResponse.model_validate(rol)