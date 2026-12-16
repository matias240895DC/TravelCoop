from typing import Annotated

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from config.bd.database import get_db
from config.bd.models import Usuario
from config.helpers.paginado import LIMITE_POR_DEFECTO
from config.helpers.seguridad import get_current_user
from controllers import calificacion as calificacion_controller
from schemas.calificacion import (
    CalificacionCreate,
    CalificacionResponse,
    ParticipanteViajeResponse,
    ResumenCalificacionesUsuario,
)
from schemas.paginado import Paginado

router = APIRouter(tags=["Calificaciones"])


@router.post(
    "/viajes/{viaje_id}/calificaciones",
    summary="Calificar a un compañero de un viaje finalizado",
    response_model=CalificacionResponse,
    status_code=status.HTTP_201_CREATED,
)
def crear_calificacion(
    viaje_id: int,
    datos: CalificacionCreate,
    db: Annotated[Session, Depends(get_db)],
    usuario_actual: Annotated[Usuario, Depends(get_current_user)],
) -> CalificacionResponse:
    return calificacion_controller.crear_calificacion(
        db=db,
        id_viaje=viaje_id,
        datos=datos,
        usuario_actual=usuario_actual,
    )


@router.get(
    "/viajes/{viaje_id}/calificaciones",
    summary="Listar calificaciones realizadas en un viaje",
    response_model=Paginado[CalificacionResponse],
)
def listar_calificaciones_viaje(
    viaje_id: int,
    db: Annotated[Session, Depends(get_db)],
    _usuario_actual: Annotated[Usuario, Depends(get_current_user)],
    limit: int = LIMITE_POR_DEFECTO,
    offset: int = 0,
) -> Paginado[CalificacionResponse]:
    return calificacion_controller.listar_calificaciones_viaje(
        db=db,
        id_viaje=viaje_id,
        limit=limit,
        offset=offset,
    )


@router.get(
    "/viajes/{viaje_id}/participantes",
    summary="Listar participantes de un viaje (organizador y pasajeros aceptados)",
    response_model=list[ParticipanteViajeResponse],
)
def listar_participantes_viaje(
    viaje_id: int,
    db: Annotated[Session, Depends(get_db)],
    usuario_actual: Annotated[Usuario, Depends(get_current_user)],
) -> list[ParticipanteViajeResponse]:
    return calificacion_controller.listar_participantes_viaje(
        db=db,
        id_viaje=viaje_id,
        usuario_actual=usuario_actual,
    )


@router.get(
    "/usuarios/{id_usuario}/calificaciones",
    summary="Ver reputación y calificaciones recibidas de un usuario",
    response_model=ResumenCalificacionesUsuario,
)
def listar_calificaciones_usuario(
    id_usuario: int,
    db: Annotated[Session, Depends(get_db)],
    _usuario_actual: Annotated[Usuario, Depends(get_current_user)],
    limit: int = LIMITE_POR_DEFECTO,
    offset: int = 0,
) -> ResumenCalificacionesUsuario:
    return calificacion_controller.listar_calificaciones_usuario(
        db=db,
        id_usuario=id_usuario,
        limit=limit,
        offset=offset,
    )
