from datetime import date

from sqlalchemy.orm import Session

from config.bd.models import Localidad, Usuario, Vehiculo, Viaje
from schemas.paginado import Paginado
from schemas.viaje import (
    CrearViaje,
    LocalidadViajeResumen,
    OrganizadorViajeResumen,
    UpdateViaje,
    VehiculoViajeResumen,
    ViajeDetalleResponse,
    ViajeResponse,
)
from services import calificacion as calificacion_service
from services import viaje as viaje_service


def armar_viaje_response(db: Session, viaje: Viaje) -> ViajeResponse:
    """Arma ViajeResponse con lugares libres, localidades, vehículo y organizador."""
    origen = db.get(Localidad, viaje.id_localidad_origen)
    destino = db.get(Localidad, viaje.id_localidad_destino)
    vehiculo = db.get(Vehiculo, viaje.id_vehiculo)
    organizador = db.get(Usuario, vehiculo.id_usuario) if vehiculo else None

    organizador_datos: OrganizadorViajeResumen | None = None
    if organizador is not None:
        promedio, total = calificacion_service.obtener_resumen_reputacion(
            db, organizador.id
        )
        organizador_datos = OrganizadorViajeResumen(
            id=organizador.id,
            nombre=organizador.nombre,
            apellido=organizador.apellido,
            email=organizador.email,
            imagen=organizador.imagen,
            promedio_calificacion=promedio,
            total_calificaciones=total,
        )

    return ViajeResponse(
        id=viaje.id,
        fecha_salida=viaje.fecha_salida,
        fecha_creacion=viaje.fecha_creacion,
        descripcion=viaje.descripcion,
        active=viaje.active,
        estado=viaje.estado,
        costo_por_persona=viaje.costo_por_persona,
        id_vehiculo=viaje.id_vehiculo,
        id_localidad_origen=viaje.id_localidad_origen,
        id_localidad_destino=viaje.id_localidad_destino,
        lugares_libres=viaje_service.calcular_lugares_libres(db, viaje),
        localidad_origen=(
            LocalidadViajeResumen.model_validate(origen) if origen else None
        ),
        localidad_destino=(
            LocalidadViajeResumen.model_validate(destino) if destino else None
        ),
        vehiculo_datos=(
            VehiculoViajeResumen.model_validate(vehiculo) if vehiculo else None
        ),
        organizador_datos=organizador_datos,
    )


def crear_viaje(
    db: Session, viaje_data: CrearViaje, usuario: Usuario
) -> ViajeResponse:
    viaje = viaje_service.crear_viaje(db=db, viaje_data=viaje_data, usuario=usuario)
    return armar_viaje_response(db, viaje)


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
    return armar_viaje_response(db, viaje)


def cancelar_viaje(db: Session, viaje_id: int, usuario: Usuario) -> ViajeResponse:
    viaje = viaje_service.cancelar_viaje(db=db, viaje_id=viaje_id, usuario=usuario)
    return armar_viaje_response(db, viaje)


def finalizar_viaje(db: Session, viaje_id: int, usuario: Usuario) -> ViajeResponse:
    viaje = viaje_service.finalizar_viaje(db=db, viaje_id=viaje_id, usuario=usuario)
    return armar_viaje_response(db, viaje)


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
    items = [armar_viaje_response(db, viaje) for viaje in resultado["items"]]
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
    items = [armar_viaje_response(db, viaje) for viaje in resultado["items"]]
    return Paginado[ViajeResponse](
        items=items,
        total=resultado["total"],
        limit=resultado["limit"],
        offset=resultado["offset"],
    )


def obtener_detalle_viaje(db: Session, viaje_id: int) -> ViajeDetalleResponse:
    datos = viaje_service.obtener_detalle_viaje(db=db, viaje_id=viaje_id)
    base = armar_viaje_response(db, datos["viaje"]).model_dump()
    return ViajeDetalleResponse(
        **base,
        origen=datos["origen"],
        destino=datos["destino"],
        vehiculo=datos["vehiculo"],
        organizador=datos["organizador"],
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
    items = [armar_viaje_response(db, viaje) for viaje in resultado["items"]]
    return Paginado[ViajeResponse](
        items=items,
        total=resultado["total"],
        limit=resultado["limit"],
        offset=resultado["offset"],
    )
