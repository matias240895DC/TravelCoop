from typing import Annotated

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from config.bd.database import get_db
from config.bd.models import Usuario
from config.helpers.seguridad import get_current_user
from controllers import vehiculos as vehiculos_controller
from schemas.vehiculos import (
    VehiculoCreate,
    VehiculoEliminadoResponse,
    VehiculoResponse,
    VehiculoUpdate,
)

router = APIRouter(prefix="/vehiculos", tags=["Vehiculos"])


@router.post(
    "/",
    summary="Crear un vehículo del usuario",
    response_model=VehiculoResponse,
    status_code=status.HTTP_201_CREATED,
)
def crear_vehiculo(
    datos: VehiculoCreate,
    db: Annotated[Session, Depends(get_db)],
    usuario: Annotated[Usuario, Depends(get_current_user)],
) -> VehiculoResponse:
    return vehiculos_controller.crear_vehiculo(db=db, datos=datos, usuario=usuario)


@router.get(
    "/",
    summary="Listar vehículos del usuario",
    response_model=list[VehiculoResponse],
)
def listar_vehiculos(
    db: Annotated[Session, Depends(get_db)],
    usuario: Annotated[Usuario, Depends(get_current_user)],
) -> list[VehiculoResponse]:
    return vehiculos_controller.listar_vehiculos(db=db, usuario=usuario)


@router.patch(
    "/{id_vehiculo}",
    summary="Editar un vehículo del usuario",
    response_model=VehiculoResponse,
)
def editar_vehiculo(
    id_vehiculo: int,
    datos: VehiculoUpdate,
    db: Annotated[Session, Depends(get_db)],
    usuario: Annotated[Usuario, Depends(get_current_user)],
) -> VehiculoResponse:
    return vehiculos_controller.editar_vehiculo(
        db=db,
        id_vehiculo=id_vehiculo,
        datos=datos,
        usuario=usuario,
    )


@router.delete(
    "/{id_vehiculo}",
    summary="Eliminar un vehículo del usuario",
    response_model=VehiculoEliminadoResponse,
    status_code=status.HTTP_200_OK,
)
def eliminar_vehiculo(
    id_vehiculo: int,
    db: Annotated[Session, Depends(get_db)],
    usuario: Annotated[Usuario, Depends(get_current_user)],
) -> VehiculoEliminadoResponse:
    return vehiculos_controller.eliminar_vehiculo(
        db=db,
        id_vehiculo=id_vehiculo,
        usuario=usuario,
    )
