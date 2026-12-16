from typing import Annotated

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from config.bd.database import get_db
from config.helpers.paginado import LIMITE_POR_DEFECTO
from config.helpers.seguridad import require_admin
from controllers import localidad as localidad_controller
from schemas.localidad import ImportacionLocalidades, LocalidadResponse
from schemas.paginado import Paginado

router = APIRouter(prefix="/localidades", tags=["Localidades"])


@router.get(
    "/importar",
    summary="Importar las localidades de Argentina desde la API del gobierno",
    response_model=ImportacionLocalidades,
    dependencies=[Depends(require_admin)],
)
def importar_localidades(
    db: Annotated[Session, Depends(get_db)],
) -> ImportacionLocalidades:
    return localidad_controller.importar_localidades(db=db)


@router.get(
    "/",
    summary="Listar localidades",
    response_model=Paginado[LocalidadResponse],
)
def listar_localidades(
    db: Annotated[Session, Depends(get_db)],
    nombre: Annotated[
        str | None,
        Query(description="Nombre de ciudad o localidad (ej: Posadas, Jardin America)"),
    ] = None,
    provincia: Annotated[
        str | None,
        Query(description="Nombre de provincia (ej: Misiones, Cordoba)"),
    ] = None,
    limit: int = LIMITE_POR_DEFECTO,
    offset: int = 0,
) -> Paginado[LocalidadResponse]:
    return localidad_controller.listar_localidades(
        db=db,
        nombre=nombre,
        provincia=provincia,
        limit=limit,
        offset=offset,
    )


@router.get(
    "/todas",
    summary="Listar todas las localidades sin paginar (para cargar en un select)",
    response_model=list[LocalidadResponse],
)
def listar_todas_localidades(
    db: Annotated[Session, Depends(get_db)],
    nombre: Annotated[
        str | None,
        Query(description="Nombre de ciudad o localidad (ej: Posadas, Jardin America)"),
    ] = None,
    provincia: Annotated[
        str | None,
        Query(description="Nombre de provincia (ej: Misiones, Cordoba)"),
    ] = None,
) -> list[LocalidadResponse]:
    return localidad_controller.listar_todas_localidades(
        db=db,
        nombre=nombre,
        provincia=provincia,
    )


@router.get(
    "/{id_localidad}",
    summary="Obtener una localidad",
    response_model=LocalidadResponse,
)
def obtener_localidad(
    id_localidad: int,
    db: Annotated[Session, Depends(get_db)],
) -> LocalidadResponse:
    return localidad_controller.obtener_localidad(db=db, id_localidad=id_localidad)
