from sqlalchemy.orm import Session

from schemas.admin import UsuarioAdmin
from schemas.paginado import Paginado
from schemas.solicitudes import SolicitudResponse
from schemas.viaje import ViajeResponse
from services import admin as admin_service


def listar_usuarios(db: Session) -> list[UsuarioAdmin]:
    usuarios = admin_service.listar_usuarios(db)
    return [UsuarioAdmin.model_validate(u) for u in usuarios]


def listar_solicitudes(
    db: Session,
    estado: str | None,
    id_viaje: int | None,
    limit: int,
    offset: int,
) -> Paginado[SolicitudResponse]:
    resultado = admin_service.listar_solicitudes(db, estado, id_viaje, limit, offset)
    return Paginado[SolicitudResponse].model_validate(resultado)


def listar_viajes(
    db: Session,
    active: bool | None,
    limit: int,
    offset: int,
) -> Paginado[ViajeResponse]:
    resultado = admin_service.listar_viajes(db, active, limit, offset)
    return Paginado[ViajeResponse].model_validate(resultado)