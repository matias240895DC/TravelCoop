from sqlalchemy.orm import Session

from config.bd.models import Usuario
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


def listar_solicitudes_viaje(
    db: Session,
    id_viaje: int,
    usuario: Usuario,
) -> list[SolicitudResponse]:
    return solicitudes_service.listar_solicitudes_viaje(db, id_viaje, usuario)