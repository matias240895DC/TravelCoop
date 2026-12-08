from sqlalchemy.orm import Session

from schemas.viaje import CrearViaje, UpdateViaje, ViajeResponse
from services import viaje as viaje_service


def crear_viaje(db: Session, viaje_data: CrearViaje) -> ViajeResponse:
    viaje = viaje_service.crear_viaje(db=db, viaje_data=viaje_data)
    return ViajeResponse.model_validate(viaje)


def actualizar_viaje(
    db: Session,
    viaje_id: int,
    viaje_data: UpdateViaje,
) -> ViajeResponse:
    viaje = viaje_service.actualizar_viaje(
        db=db,
        viaje_id=viaje_id,
        viaje_data=viaje_data,
    )
    return ViajeResponse.model_validate(viaje)


def eliminar_viaje(db: Session, viaje_id: int) -> ViajeResponse:
    viaje = viaje_service.eliminar_viaje(db=db, viaje_id=viaje_id)
    return ViajeResponse.model_validate(viaje)