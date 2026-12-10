from sqlalchemy.orm import Session

from config.bd.models import Usuario
from schemas.viaje import CrearViaje, UpdateViaje, ViajeResponse
from services import viaje as viaje_service


def crear_viaje(
    db: Session, viaje_data: CrearViaje, usuario: Usuario
) -> ViajeResponse:
    viaje = viaje_service.crear_viaje(db=db, viaje_data=viaje_data, usuario=usuario)
    return ViajeResponse.model_validate(viaje)


def actualizar_viaje(
    db: Session,
    viaje_id: int,
    viaje_data: UpdateViaje,
    usuario: Usuario,
) -> ViajeResponse:
    viaje = viaje_service.actualizar_viaje(
        db=db,
        viaje_id=viaje_id,
        viaje_data=viaje_data,
        usuario=usuario,
    )
    return ViajeResponse.model_validate(viaje)


def cancelar_viaje(db: Session, viaje_id: int, usuario: Usuario) -> ViajeResponse:
    viaje = viaje_service.cancelar_viaje(db=db, viaje_id=viaje_id, usuario=usuario)
    return ViajeResponse.model_validate(viaje)