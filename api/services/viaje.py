from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from config.bd.models import Viaje
from schemas.viaje import CrearViaje, UpdateViaje


def crear_viaje(db: Session, viaje_data: CrearViaje) -> Viaje:
    result = db.execute(select(Viaje).where(Viaje.id == viaje_data.id))
    if result.scalar_one_or_none():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"El viaje con ID {viaje_data.id} ya existe.",
        )

    if viaje_data.id_localidad_origen == viaje_data.id_localidad_destino:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="La localidad de origen y destino no pueden ser la misma.",
        )

    nuevo_viaje = Viaje(**viaje_data.model_dump())
    db.add(nuevo_viaje)
    db.commit()
    db.refresh(nuevo_viaje)
    return nuevo_viaje


def eliminar_viaje(db: Session, viaje_id: int) -> Viaje:
    result = db.execute(select(Viaje).where(Viaje.id == viaje_id))
    viaje = result.scalar_one_or_none()
    if not viaje:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"El viaje con ID {viaje_id} no existe.",
        )

    db.delete(viaje)
    db.commit()
    return viaje


def actualizar_viaje(
    db: Session,
    viaje_id: int,
    viaje_data: UpdateViaje,
) -> Viaje:
    result = db.execute(select(Viaje).where(Viaje.id == viaje_id))
    viaje = result.scalar_one_or_none()
    if not viaje:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"El viaje con ID {viaje_id} no existe.",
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
