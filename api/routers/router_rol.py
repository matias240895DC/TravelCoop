from typing import Annotated

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from config.bd.database import get_db
from config.helpers.seguridad import require_admin
from controllers import rol as rol_controller
from schemas.rol import RolCreate, RolFiltros, RolResponse, RolUpdate

# Todas las rutas de este archivo pasan primero por require_admin:
# sin token responde 401, y si el usuario no es admin responde 403.
router = APIRouter(
    prefix="/roles",
    tags=["Roles"],
    dependencies=[Depends(require_admin)],
)


@router.get(
    "",
    summary="Filtrar roles",
    response_model=list[RolResponse],
)
def filtrar_roles(
    filtros: Annotated[RolFiltros, Query()],
    db: Annotated[Session, Depends(get_db)],
) -> list[RolResponse]:
    return rol_controller.filtrar_roles(db, filtros)


@router.post(
    "",
    summary="Crear un rol",
    response_model=RolResponse,
    status_code=status.HTTP_201_CREATED,
)
def crear_rol(
    datos: RolCreate,
    db: Annotated[Session, Depends(get_db)],
) -> RolResponse:
    return rol_controller.crear_rol(db, datos)


@router.patch(
    "/{id_rol}",
    summary="Editar un rol",
    response_model=RolResponse,
)
def editar_rol(
    id_rol: int,
    datos: RolUpdate,
    db: Annotated[Session, Depends(get_db)],
) -> RolResponse:
    return rol_controller.editar_rol(db, id_rol, datos)


@router.patch(
    "/{id_rol}/activar",
    summary="Activar un rol",
    response_model=RolResponse,
)
def activar_rol(
    id_rol: int,
    db: Annotated[Session, Depends(get_db)],
) -> RolResponse:
    return rol_controller.activar_rol(db, id_rol)


@router.patch(
    "/{id_rol}/desactivar",
    summary="Desactivar un rol",
    response_model=RolResponse,
)
def desactivar_rol(
    id_rol: int,
    db: Annotated[Session, Depends(get_db)],
) -> RolResponse:
    return rol_controller.desactivar_rol(db, id_rol)