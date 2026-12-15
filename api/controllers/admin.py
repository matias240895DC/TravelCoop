from sqlalchemy.orm import Session

from config.bd.models import Usuario
from schemas.admin import UsuarioAdmin
from schemas.paginado import Paginado
from schemas.solicitudes import SolicitudResponse
from schemas.viaje import ViajeResponse
from services import admin as admin_service
from services import solicitudes as solicitudes_service
from services import viaje as viaje_service


def listar_usuarios(db: Session) -> list[UsuarioAdmin]:
    usuarios = admin_service.listar_usuarios(db)
    return [UsuarioAdmin.model_validate(u) for u in usuarios]


def listar_solicitudes(
    db: Session,
    usuario: Usuario,
    estado: str | None,
    id_viaje: int | None,
    limit: int,
    offset: int,
) -> Paginado[SolicitudResponse]:
    # Usa la misma función que el organizador: un solo lugar busca solicitudes.
    resultado = solicitudes_service.listar_solicitudes_viaje(
        db=db,
        usuario=usuario,
        id_viaje=id_viaje,
        estado=estado,
        limit=limit,
        offset=offset,
    )
    return Paginado[SolicitudResponse].model_validate(resultado)


def listar_viajes(
    db: Session,
    active: bool | None,
    limit: int,
    offset: int,
) -> Paginado[ViajeResponse]:
    resultado = admin_service.listar_viajes(db, active, limit, offset)
    # Calcula los lugares libres de cada viaje, igual que la cartelera.
    items = [
        ViajeResponse.model_validate(viaje).model_copy(
            update={"lugares_libres": viaje_service.calcular_lugares_libres(db, viaje)}
        )
        for viaje in resultado["items"]
    ]
    return Paginado[ViajeResponse](
        items=items,
        total=resultado["total"],
        limit=resultado["limit"],
        offset=resultado["offset"],
    )