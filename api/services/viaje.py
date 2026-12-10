from datetime import datetime

from fastapi import HTTPException, status
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from config.bd.models import Localidad, PasajeroViaje, Usuario, Vehiculo, Viaje
from schemas.viaje import CrearViaje, UpdateViaje


def crear_viaje(db: Session, viaje_data: CrearViaje, usuario: Usuario) -> Viaje:
    vehiculo = db.get(Vehiculo, viaje_data.id_vehiculo)
    if vehiculo is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"El vehículo {viaje_data.id_vehiculo} no existe.",
        )
    if vehiculo.id_usuario != usuario.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="El vehículo no te pertenece.",
        )

    fecha_salida = viaje_data.fecha_salida.replace(tzinfo=None)
    if fecha_salida <= datetime.now():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="La fecha de salida debe ser futura.",
        )

    if viaje_data.id_localidad_origen == viaje_data.id_localidad_destino:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="La localidad de origen y destino no pueden ser la misma.",
        )

    ids_localidades = (
        viaje_data.id_localidad_origen,
        viaje_data.id_localidad_destino,
    )
    for id_localidad in ids_localidades:
        if db.get(Localidad, id_localidad) is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"La localidad {id_localidad} no existe.",
            )

    datos = viaje_data.model_dump()
    datos["fecha_salida"] = fecha_salida
    nuevo_viaje = Viaje(**datos)
    db.add(nuevo_viaje)
    db.commit()
    db.refresh(nuevo_viaje)
    return nuevo_viaje


def _obtener_viaje_del_organizador(
    db: Session, viaje_id: int, usuario: Usuario
) -> Viaje:
    """Devuelve el viaje si existe y el usuario es su organizador."""
    viaje = db.get(Viaje, viaje_id)
    if viaje is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"El viaje con ID {viaje_id} no existe.",
        )

    vehiculo = db.get(Vehiculo, viaje.id_vehiculo)
    if vehiculo is None or vehiculo.id_usuario != usuario.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Solo el organizador puede modificar este viaje.",
        )
    return viaje


def cancelar_viaje(db: Session, viaje_id: int, usuario: Usuario) -> Viaje:
    """Cancela el viaje (active = False). No lo borra de la base."""
    viaje = _obtener_viaje_del_organizador(db, viaje_id, usuario)

    if not viaje.active:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="El viaje ya está cancelado.",
        )

    viaje.active = False
    db.commit()
    db.refresh(viaje)
    return viaje


def actualizar_viaje(
    db: Session,
    viaje_id: int,
    viaje_data: UpdateViaje,
    usuario: Usuario,
) -> Viaje:
    viaje = _obtener_viaje_del_organizador(db, viaje_id, usuario)
    if not viaje.active:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No se puede editar un viaje cancelado.",
        )
    datos_actualizados = viaje_data.model_dump(exclude_unset=True)
    origen = datos_actualizados.get("id_localidad_origen", viaje.id_localidad_origen)
    destino = datos_actualizados.get("id_localidad_destino", viaje.id_localidad_destino)
    if origen == destino:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="La localidad de origen y destino no pueden ser la misma.",
        )

    for campo, valor in datos_actualizados.items():
        setattr(viaje, campo, valor)

    db.commit()
    db.refresh(viaje)
    return viaje


def calcular_lugares_libres(db: Session, viaje: Viaje) -> int:
    """Lugares del vehículo menos los pasajeros con reserva aceptada."""
    vehiculo = db.get(Vehiculo, viaje.id_vehiculo)
    if vehiculo is None:
        return 0

    ocupados = (
        db.scalar(
            select(func.count(PasajeroViaje.id)).where(
                PasajeroViaje.id_viaje == viaje.id,
                PasajeroViaje.rol_participacion == "pasajero",
                PasajeroViaje.estado_reserva == "aceptada",
            )
        )
        or 0
    )
    return max(vehiculo.lugares - ocupados, 0)