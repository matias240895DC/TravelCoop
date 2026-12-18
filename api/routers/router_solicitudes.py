from typing import Annotated, Literal

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from config.bd.database import get_db
from config.bd.models import Usuario
from config.helpers.paginado import LIMITE_POR_DEFECTO
from config.helpers.seguridad import get_current_user
from controllers import solicitudes as solicitudes_controller
from schemas.paginado import Paginado
from schemas.solicitudes import SolicitudResponse

router = APIRouter(tags=["Solicitudes"])


@router.post(
    "/viajes/{id_viaje}/solicitudes",
    summary="Pedir un lugar en un viaje",
    response_model=SolicitudResponse,
    status_code=status.HTTP_201_CREATED,
)
def pedir_lugar(
    id_viaje: int,
    db: Annotated[Session, Depends(get_db)],
    usuario_actual: Annotated[Usuario, Depends(get_current_user)],
) -> SolicitudResponse:
    return solicitudes_controller.solicitar_lugar(db, id_viaje, usuario_actual)


@router.get(
    "/viajes/{id_viaje}/solicitudes",
    summary="Listar solicitudes de un viaje",
    response_model=Paginado[SolicitudResponse],
)
def ver_solicitudes_del_viaje(
    id_viaje: int,
    db: Annotated[Session, Depends(get_db)],
    usuario_actual: Annotated[Usuario, Depends(get_current_user)],
    estado: Annotated[
        Literal["pendiente", "aceptada", "rechazada", "cancelada"] | None,
        Query(description="Filtra por estado de la solicitud"),
    ] = None,
    limit: int = LIMITE_POR_DEFECTO,
    offset: int = 0,
) -> Paginado[SolicitudResponse]:
    return solicitudes_controller.listar_solicitudes_viaje(
        db=db,
        usuario=usuario_actual,
        id_viaje=id_viaje,
        estado=estado,
        limit=limit,
        offset=offset,
    )


@router.get(
    "/solicitudes/mias",
    summary="Listar mis solicitudes como pasajero",
    response_model=Paginado[SolicitudResponse],
)
def ver_mis_solicitudes(
    db: Annotated[Session, Depends(get_db)],
    usuario_actual: Annotated[Usuario, Depends(get_current_user)],
    estado: Annotated[
        Literal["pendiente", "aceptada", "rechazada", "cancelada"] | None,
        Query(description="Filtra por estado de la solicitud"),
    ] = None,
    limit: int = LIMITE_POR_DEFECTO,
    offset: int = 0,
) -> Paginado[SolicitudResponse]:
    return solicitudes_controller.listar_mis_solicitudes(
        db=db,
        usuario=usuario_actual,
        estado=estado,
        limit=limit,
        offset=offset,
    )


@router.patch(
    "/solicitudes/{id_solicitud}/aceptar",
    summary="Aceptar una solicitud",
    response_model=SolicitudResponse,
)
def aceptar_solicitud(
    id_solicitud: int,
    db: Annotated[Session, Depends(get_db)],
    usuario_actual: Annotated[Usuario, Depends(get_current_user)],
) -> SolicitudResponse:
    return solicitudes_controller.aceptar_solicitud(db, id_solicitud, usuario_actual)


@router.patch(
    "/solicitudes/{id_solicitud}/rechazar",
    summary="Rechazar una solicitud",
    response_model=SolicitudResponse,
)
def rechazar_solicitud(
    id_solicitud: int,
    db: Annotated[Session, Depends(get_db)],
    usuario_actual: Annotated[Usuario, Depends(get_current_user)],
) -> SolicitudResponse:
    return solicitudes_controller.rechazar_solicitud(db, id_solicitud, usuario_actual)