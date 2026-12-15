from datetime import date
from typing import Annotated, Literal

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from config.bd.database import get_db
from config.bd.models import Usuario
from config.helpers.seguridad import get_current_user
from controllers import solicitudes as solicitudes_controller
from controllers import viaje as viaje_controller
from schemas.paginado import Paginado
from schemas.solicitudes import SolicitudResponse
from schemas.viaje import CrearViaje, UpdateViaje, ViajeDetalleResponse, ViajeResponse

router = APIRouter(prefix="/viajes", tags=["Viajes"])


@router.get("/", response_model=Paginado[ViajeResponse])
def listar_viajes(
    db: Annotated[Session, Depends(get_db)],
    _usuario_actual: Annotated[Usuario, Depends(get_current_user)],
    origen: Annotated[int | None, Query(gt=0, description="ID de la localidad de origen")] = None,
    destino: Annotated[int | None, Query(gt=0, description="ID de la localidad de destino")] = None,
    fecha: Annotated[date | None, Query(description="Fecha de salida (AAAA-MM-DD)")] = None,
    limit: int = 10,
    offset: int = 0,
) -> Paginado[ViajeResponse]:
    return viaje_controller.listar_viajes(
        db=db,
        id_localidad_origen=origen,
        id_localidad_destino=destino,
        fecha=fecha,
        limit=limit,
        offset=offset,
    )


@router.get(
    "/todos",
    summary="Listar todos los viajes (activos, finalizados y cancelados)",
    response_model=Paginado[ViajeResponse],
)
def listar_todos_los_viajes(
    db: Annotated[Session, Depends(get_db)],
    _usuario_actual: Annotated[Usuario, Depends(get_current_user)],
    estado: Annotated[
        Literal["activo", "finalizado", "cancelado"] | None,
        Query(description="Filtra por estado del viaje"),
    ] = None,
    limit: int = 10,
    offset: int = 0,
) -> Paginado[ViajeResponse]:
    return viaje_controller.listar_todos_los_viajes(
        db=db,
        estado=estado,
        limit=limit,
        offset=offset,
    )


@router.get(
    "/mis-viajes",
    summary="Ver mis viajes: los que organizo o en los que participo (RF-08)",
    response_model=Paginado[ViajeResponse],
)
def listar_mis_viajes(
    db: Annotated[Session, Depends(get_db)],
    usuario_actual: Annotated[Usuario, Depends(get_current_user)],
    rol: Annotated[
        Literal["organizador", "pasajero"],
        Query(description="organizador: los que organizo. pasajero: en los que participo"),
    ],
    limit: int = 10,
    offset: int = 0,
) -> Paginado[ViajeResponse]:
    return viaje_controller.listar_mis_viajes(
        db=db,
        usuario=usuario_actual,
        rol=rol,
        limit=limit,
        offset=offset,
    )


@router.get(
    "/{viaje_id}",
    summary="Ver el detalle de un viaje",
    response_model=ViajeDetalleResponse,
)
def obtener_detalle_viaje(
    viaje_id: int,
    db: Annotated[Session, Depends(get_db)],
    _usuario_actual: Annotated[Usuario, Depends(get_current_user)],
) -> ViajeDetalleResponse:
    return viaje_controller.obtener_detalle_viaje(db=db, viaje_id=viaje_id)


@router.post(
    "/",
    response_model=ViajeResponse,
    status_code=status.HTTP_201_CREATED,
)
def crear_viaje(
    viaje_data: CrearViaje,
    db: Annotated[Session, Depends(get_db)],
    usuario_actual: Annotated[Usuario, Depends(get_current_user)],
) -> ViajeResponse:
    return viaje_controller.crear_viaje(
        db=db, viaje_data=viaje_data, usuario=usuario_actual
    )


@router.patch("/{viaje_id}", response_model=ViajeResponse)
def actualizar_viaje(
    viaje_id: int,
    viaje_data: UpdateViaje,
    db: Annotated[Session, Depends(get_db)],
    usuario_actual: Annotated[Usuario, Depends(get_current_user)],
) -> ViajeResponse:
    return viaje_controller.actualizar_viaje(
        db=db,
        viaje_id=viaje_id,
        viaje_data=viaje_data,
        usuario=usuario_actual,
    )


@router.post("/{viaje_id}/cancelar", response_model=ViajeResponse)
def cancelar_viaje(
    viaje_id: int,
    db: Annotated[Session, Depends(get_db)],
    usuario_actual: Annotated[Usuario, Depends(get_current_user)],
) -> ViajeResponse:
    return viaje_controller.cancelar_viaje(
        db=db, viaje_id=viaje_id, usuario=usuario_actual
    )


@router.post(
    "/{viaje_id}/finalizar",
    summary="Finalizar un viaje manualmente (solo organizador)",
    response_model=ViajeResponse,
)
def finalizar_viaje(
    viaje_id: int,
    db: Annotated[Session, Depends(get_db)],
    usuario_actual: Annotated[Usuario, Depends(get_current_user)],
) -> ViajeResponse:
    return viaje_controller.finalizar_viaje(
        db=db, viaje_id=viaje_id, usuario=usuario_actual
    )


@router.post(
    "/{viaje_id}/salir",
    summary="Bajarse de un viaje activo o cancelar mi solicitud como pasajero",
    response_model=SolicitudResponse,
)
def salir_de_viaje(
    viaje_id: int,
    db: Annotated[Session, Depends(get_db)],
    usuario_actual: Annotated[Usuario, Depends(get_current_user)],
) -> SolicitudResponse:
    return solicitudes_controller.salir_de_viaje(
        db=db, id_viaje=viaje_id, usuario=usuario_actual
    )
