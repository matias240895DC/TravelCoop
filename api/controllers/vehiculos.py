from sqlalchemy.orm import Session

from config.bd.models import Usuario, Vehiculo
from schemas.vehiculos import (
    UsuarioVehiculoResumen,
    VehiculoCreate,
    VehiculoEliminadoResponse,
    VehiculoResponse,
    VehiculoUpdate,
)
from services import vehiculos as vehiculos_service


def _armar_vehiculo_response(db: Session, vehiculo: Vehiculo) -> VehiculoResponse:
    dueno = db.get(Usuario, vehiculo.id_usuario)
    return VehiculoResponse(
        id=vehiculo.id,
        patente=vehiculo.patente,
        marca=vehiculo.marca,
        modelo=vehiculo.modelo,
        lugares=vehiculo.lugares,
        descripcion=vehiculo.descripcion,
        id_usuario=vehiculo.id_usuario,
        usuario=UsuarioVehiculoResumen.model_validate(dueno) if dueno else None,
    )


def crear_vehiculo(
    db: Session,
    datos: VehiculoCreate,
    usuario: Usuario,
) -> VehiculoResponse:
    vehiculo = vehiculos_service.crear_vehiculo(db=db, datos=datos, usuario=usuario)
    return _armar_vehiculo_response(db, vehiculo)


def listar_vehiculos(db: Session, usuario: Usuario) -> list[VehiculoResponse]:
    vehiculos = vehiculos_service.listar_vehiculos(db=db, usuario=usuario)
    return [_armar_vehiculo_response(db, vehiculo) for vehiculo in vehiculos]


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
    return _armar_vehiculo_response(db, vehiculo)


def eliminar_vehiculo(
    db: Session,
    id_vehiculo: int,
    usuario: Usuario,
) -> VehiculoEliminadoResponse:
    vehiculos_service.eliminar_vehiculo(
        db=db,
        id_vehiculo=id_vehiculo,
        usuario=usuario,
    )
    return VehiculoEliminadoResponse(mensaje="Vehículo eliminado correctamente")
