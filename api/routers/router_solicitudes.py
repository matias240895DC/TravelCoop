from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from config.bd.database import get_db
from config.bd.models import Usuario
from controllers import solicitudes as solicitudes_controller
from schemas.solicitudes import SolicitudResponse

router = APIRouter(tags=["Solicitudes"])


def get_current_user_provisorio() -> Usuario:
    """PROVISORIO: se reemplaza por el get_current_user de Letizia (JWT)."""
    raise HTTPException(
        status_code=status.HTTP_501_NOT_IMPLEMENTED,
        detail="La autenticación todavía no está conectada",
    )


@router.post(
    "/viajes/{id_viaje}/solicitudes",
    summary="Pedir un lugar en un viaje",
    response_model=SolicitudResponse,
    status_code=status.HTTP_201_CREATED,
)
def pedir_lugar(
    id_viaje: int,
    db: Annotated[Session, Depends(get_db)],
    usuario_actual: Annotated[Usuario, Depends(get_current_user_provisorio)],
) -> SolicitudResponse:
    return solicitudes_controller.solicitar_lugar(db, id_viaje, usuario_actual)


@router.get(
    "/viajes/{id_viaje}/solicitudes",
    summary="Listar solicitudes de un viaje",
    response_model=list[SolicitudResponse],
)
def ver_solicitudes_del_viaje(
    id_viaje: int,
    db: Annotated[Session, Depends(get_db)],
    usuario_actual: Annotated[Usuario, Depends(get_current_user_provisorio)],
) -> list[SolicitudResponse]:
    return solicitudes_controller.listar_solicitudes_viaje(db, id_viaje, usuario_actual)


@router.patch(
    "/solicitudes/{id_solicitud}/aceptar",
    summary="Aceptar una solicitud",
    response_model=SolicitudResponse,
)
def aceptar_solicitud(
    id_solicitud: int,
    db: Annotated[Session, Depends(get_db)],
    usuario_actual: Annotated[Usuario, Depends(get_current_user_provisorio)],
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
    usuario_actual: Annotated[Usuario, Depends(get_current_user_provisorio)],
) -> SolicitudResponse:
    return solicitudes_controller.rechazar_solicitud(db, id_solicitud, usuario_actual)