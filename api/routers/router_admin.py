from typing import Annotated, Literal

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from config.bd.database import get_db
from config.bd.models import Usuario
from config.helpers.paginado import LIMITE_POR_DEFECTO
from config.helpers.seguridad import require_admin
from controllers import admin as admin_controller
from schemas.admin import UsuarioAdmin
from schemas.paginado import Paginado
from schemas.solicitudes import SolicitudResponse
from schemas.viaje import ViajeResponse

# Todas las rutas de este archivo pasan primero por require_admin.
router = APIRouter(
    prefix="/admin",
    tags=["Admin"],
    dependencies=[Depends(require_admin)],
)


@router.get(
    "/usuarios",
    summary="Listar todos los usuarios",
    response_model=list[UsuarioAdmin],
)
def listar_usuarios(db: Annotated[Session, Depends(get_db)]) -> list[UsuarioAdmin]:
    return admin_controller.listar_usuarios(db)


@router.get(
    "/solicitudes",
    summary="Listar las solicitudes de todos los viajes",
    response_model=Paginado[SolicitudResponse],
)
def listar_solicitudes(
    db: Annotated[Session, Depends(get_db)],
    usuario_actual: Annotated[Usuario, Depends(require_admin)],
    estado: Annotated[
        Literal["pendiente", "aceptada", "rechazada", "cancelada"] | None,
        Query(description="Filtra por estado de la solicitud"),
    ] = None,
    id_viaje: Annotated[int | None, Query(gt=0, description="Filtra por viaje")] = None,
    limit: int = LIMITE_POR_DEFECTO,
    offset: int = 0,
) -> Paginado[SolicitudResponse]:
    return admin_controller.listar_solicitudes(
        db=db,
        usuario=usuario_actual,
        estado=estado,
        id_viaje=id_viaje,
        limit=limit,
        offset=offset,
    )


@router.get(
    "/viajes",
    summary="Listar todos los viajes",
    response_model=Paginado[ViajeResponse],
)
def listar_viajes(
    db: Annotated[Session, Depends(get_db)],
    active: Annotated[
        bool | None,
        Query(description="Filtra por viajes activos o cancelados"),
    ] = None,
    limit: int = LIMITE_POR_DEFECTO,
    offset: int = 0,
) -> Paginado[ViajeResponse]:
    return admin_controller.listar_viajes(
        db=db,
        active=active,
        limit=limit,
        offset=offset,
    )
