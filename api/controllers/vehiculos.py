from sqlalchemy.orm import Session

from config.bd.models import Usuario
from schemas.vehiculos import VehiculoCreate, VehiculoResponse, VehiculoUpdate
from services import vehiculos as vehiculos_service


def crear_vehiculo(
    db: Session,
    datos: VehiculoCreate,
    usuario: Usuario,
) -> VehiculoResponse:
    vehiculo = vehiculos_service.crear_vehiculo(db=db, datos=datos, usuario=usuario)
    return VehiculoResponse.model_validate(vehiculo)


def listar_vehiculos(db: Session, usuario: Usuario) -> list[VehiculoResponse]:
    vehiculos = vehiculos_service.listar_vehiculos(db=db, usuario=usuario)
    return [VehiculoResponse.model_validate(vehiculo) for vehiculo in vehiculos]


def editar_vehiculo(
    db: Session,
    id_vehiculo: int,
    datos: VehiculoUpdate,
    usuario: Usuario,
) -> VehiculoResponse:
    vehiculo = vehiculos_service.editar_vehiculo(
        db=db,
        id_vehiculo=id_vehiculo,
        datos=datos,
        usuario=usuario,
    )
    return VehiculoResponse.model_validate(vehiculo)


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
