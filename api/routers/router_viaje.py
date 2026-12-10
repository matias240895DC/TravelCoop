from typing import Annotated

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from config.bd.database import get_db
from config.bd.models import Usuario
from config.helpers.seguridad import get_current_user
from controllers import viaje as viaje_controller
from schemas.viaje import CrearViaje, UpdateViaje, ViajeResponse

router = APIRouter(prefix="/viajes", tags=["Viajes"])


@router.post(
    "/",
    response_model=ViajeResponse,
    status_code=status.HTTP_201_CREATED,
)
def crear_viaje(
    viaje_data: CrearViaje,
    db: Annotated[Session, Depends(get_db)],
    usuario_actual: Annotated[Usuario, Depends(get_current_user)],
) -> ViajeResponse:
    return viaje_controller.crear_viaje(
        db=db, viaje_data=viaje_data, usuario=usuario_actual
    )


@router.patch("/{viaje_id}", response_model=ViajeResponse)
def actualizar_viaje(
    viaje_id: int,
    viaje_data: UpdateViaje,
    db: Annotated[Session, Depends(get_db)],
    usuario_actual: Annotated[Usuario, Depends(get_current_user)],
) -> ViajeResponse:
    return viaje_controller.actualizar_viaje(
        db=db,
        viaje_id=viaje_id,
        viaje_data=viaje_data,
        usuario=usuario_actual,
    )


@router.post("/{viaje_id}/cancelar", response_model=ViajeResponse)
def cancelar_viaje(
    viaje_id: int,
    db: Annotated[Session, Depends(get_db)],
    usuario_actual: Annotated[Usuario, Depends(get_current_user)],
) -> ViajeResponse:
    return viaje_controller.cancelar_viaje(
        db=db, viaje_id=viaje_id, usuario=usuario_actual
    )