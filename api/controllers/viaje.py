from datetime import date

from sqlalchemy.orm import Session

from config.bd.models import Usuario
from schemas.paginado import Paginado
from schemas.viaje import (
    CrearViaje,
    UpdateViaje,
    ViajeDetalleResponse,
    ViajeResponse,
)
from services import viaje as viaje_service


def _con_lugares_libres(db: Session, viaje) -> ViajeResponse:
    """Arma la respuesta del viaje con sus lugares libres calculados."""
    return ViajeResponse.model_validate(viaje).model_copy(
        update={"lugares_libres": viaje_service.calcular_lugares_libres(db, viaje)}
    )


def crear_viaje(
    db: Session, viaje_data: CrearViaje, usuario: Usuario
) -> ViajeResponse:
    viaje = viaje_service.crear_viaje(db=db, viaje_data=viaje_data, usuario=usuario)
    return _con_lugares_libres(db, viaje)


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
    return _con_lugares_libres(db, viaje)


def cancelar_viaje(db: Session, viaje_id: int, usuario: Usuario) -> ViajeResponse:
    viaje = viaje_service.cancelar_viaje(db=db, viaje_id=viaje_id, usuario=usuario)
    return _con_lugares_libres(db, viaje)


def finalizar_viaje(db: Session, viaje_id: int, usuario: Usuario) -> ViajeResponse:
    viaje = viaje_service.finalizar_viaje(db=db, viaje_id=viaje_id, usuario=usuario)
    return _con_lugares_libres(db, viaje)


def listar_viajes(
    db: Session,
    id_localidad_origen: int | None,
    id_localidad_destino: int | None,
    fecha: date | None,
    limit: int,
    offset: int,
) -> Paginado[ViajeResponse]:
    resultado = viaje_service.listar_viajes(
        db=db,
        id_localidad_origen=id_localidad_origen,
        id_localidad_destino=id_localidad_destino,
        fecha=fecha,
        limit=limit,
        offset=offset,
    )
    items = [
        ViajeResponse.model_validate(viaje).model_copy(
            update={"lugares_libres": viaje_service.calcular_lugares_libres(db, viaje)}
        )
        for viaje in resultado["items"]
    ]
    return Paginado[ViajeResponse](
        items=items,
        total=resultado["total"],
        limit=resultado["limit"],
        offset=resultado["offset"],
    )


def listar_todos_los_viajes(
    db: Session,
    estado: str | None,
    limit: int,
    offset: int,
) -> Paginado[ViajeResponse]:
    resultado = viaje_service.listar_todos_los_viajes(
        db=db,
        estado=estado,
        limit=limit,
        offset=offset,
    )
    items = [
        ViajeResponse.model_validate(viaje).model_copy(
            update={"lugares_libres": viaje_service.calcular_lugares_libres(db, viaje)}
        )
        for viaje in resultado["items"]
    ]
    return Paginado[ViajeResponse](
        items=items,
        total=resultado["total"],
        limit=resultado["limit"],
        offset=resultado["offset"],
    )


def obtener_detalle_viaje(db: Session, viaje_id: int) -> ViajeDetalleResponse:
    datos = viaje_service.obtener_detalle_viaje(db=db, viaje_id=viaje_id)
    base = ViajeResponse.model_validate(datos["viaje"]).model_dump(
        exclude={"lugares_libres"}
    )
    return ViajeDetalleResponse(
        **base,
        origen=datos["origen"],
        destino=datos["destino"],
        vehiculo=datos["vehiculo"],
        organizador=datos["organizador"],
        lugares_libres=datos["lugares_libres"],
    )


def listar_mis_viajes(
    db: Session,
    usuario: Usuario,
    rol: str,
    limit: int,
    offset: int,
) -> Paginado[ViajeResponse]:
    resultado = viaje_service.listar_mis_viajes(
        db=db,
        usuario=usuario,
        rol=rol,
        limit=limit,
        offset=offset,
    )
    items = [
        ViajeResponse.model_validate(viaje).model_copy(
            update={"lugares_libres": viaje_service.calcular_lugares_libres(db, viaje)}
        )
        for viaje in resultado["items"]
    ]
    return Paginado[ViajeResponse](
        items=items,
        total=resultado["total"],
        limit=resultado["limit"],
        offset=resultado["offset"],
    )