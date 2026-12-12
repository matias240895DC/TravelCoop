from sqlalchemy.orm import Session

from config.bd.models import Usuario
from schemas.vehiculos import VehiculoCreate, VehiculoResponse, VehiculoUpdate
from services import vehiculos as vehiculos_service


def crear_vehiculo(
    db: Session,
    datos: VehiculoCreate,
    usuario: Usuario,
) -> VehiculoResponse:
    return vehiculos_service.crear_vehiculo(db=db, datos=datos, usuario=usuario)


def listar_vehiculos(
    db: Session,
    usuario: Usuario,
) -> list[VehiculoResponse]:
    return vehiculos_service.listar_vehiculos(db=db, usuario=usuario)


def editar_vehiculo(
    db: Session,
    id_vehiculo: int,
    datos: VehiculoUpdate,
    usuario: Usuario,
) -> VehiculoResponse:
    return vehiculos_service.editar_vehiculo(
        db=db,
        id_vehiculo=id_vehiculo,
        datos=datos,
        usuario=usuario,
    )


def eliminar_vehiculo(
    db: Session,
    id_vehiculo: int,
    usuario: Usuario,
) -> None:
    return vehiculos_service.eliminar_vehiculo(
        db=db,
        id_vehiculo=id_vehiculo,
        usuario=usuario,
    )
