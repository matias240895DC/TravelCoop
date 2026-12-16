from sqlalchemy.orm import Session

from config.bd.models import Usuario
from config.helpers.paginado import LIMITE_POR_DEFECTO
from schemas.paginado import Paginado
from schemas.solicitudes import SolicitudResponse
from services import solicitudes as solicitudes_service


def solicitar_lugar(
    db: Session,
    id_viaje: int,
    usuario: Usuario,
) -> SolicitudResponse:
    return solicitudes_service.crear_solicitud(db, id_viaje, usuario)


def aceptar_solicitud(
    db: Session,
    id_solicitud: int,
    usuario: Usuario,
) -> SolicitudResponse:
    return solicitudes_service.resolver_solicitud(db, id_solicitud, "aceptada", usuario)


def rechazar_solicitud(
    db: Session,
    id_solicitud: int,
    usuario: Usuario,
) -> SolicitudResponse:
    return solicitudes_service.resolver_solicitud(db, id_solicitud, "rechazada", usuario)


def salir_de_viaje(
    db: Session,
    id_viaje: int,
    usuario: Usuario,
) -> SolicitudResponse:
    return solicitudes_service.salir_de_viaje(db, id_viaje, usuario)


def listar_mis_solicitudes(
    db: Session,
    usuario: Usuario,
    estado: str | None = None,
    limit: int = LIMITE_POR_DEFECTO,
    offset: int = 0,
) -> Paginado[SolicitudResponse]:
    resultado = solicitudes_service.listar_mis_solicitudes(
        db=db,
        usuario=usuario,
        estado=estado,
        limit=limit,
        offset=offset,
    )
    items = [
        solicitudes_service.armar_solicitud_response(db, s)
        for s in resultado["items"]
    ]
    return Paginado[SolicitudResponse](
        items=items,
        total=resultado["total"],
        limit=resultado["limit"],
        offset=resultado["offset"],
    )


def listar_solicitudes_viaje(
    db: Session,
    usuario: Usuario,
    id_viaje: int | None = None,
    estado: str | None = None,
    limit: int = LIMITE_POR_DEFECTO,
    offset: int = 0,
) -> Paginado[SolicitudResponse]:
    resultado = solicitudes_service.listar_solicitudes_viaje(
        db=db,
        usuario=usuario,
        id_viaje=id_viaje,
        estado=estado,
        limit=limit,
        offset=offset,
    )
    items = [
        solicitudes_service.armar_solicitud_response(db, s)
        for s in resultado["items"]
    ]
    return Paginado[SolicitudResponse](
        items=items,
        total=resultado["total"],
        limit=resultado["limit"],
        offset=resultado["offset"],
    )
