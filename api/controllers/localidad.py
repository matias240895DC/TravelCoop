from sqlalchemy.orm import Session

from schemas.localidad import ImportacionLocalidades, LocalidadResponse
from schemas.paginado import Paginado
from services import localidad as localidad_service


def importar_localidades(db: Session) -> ImportacionLocalidades:
    return localidad_service.importar_localidades(db=db)


def listar_localidades(
    db: Session,
    nombre: str | None,
    provincia: str | None,
    limit: int,
    offset: int,
) -> Paginado[LocalidadResponse]:
    resultado = localidad_service.listar_localidades(
        db=db,
        nombre=nombre,
        provincia=provincia,
        limit=limit,
        offset=offset,
    )
    return Paginado[LocalidadResponse].model_validate(resultado)


def listar_todas_localidades(
    db: Session,
    nombre: str | None,
    provincia: str | None,
) -> list[LocalidadResponse]:
    localidades = localidad_service.listar_todas_localidades(
        db=db,
        nombre=nombre,
        provincia=provincia,
    )
    return [LocalidadResponse.model_validate(loc) for loc in localidades]


def obtener_localidad(db: Session, id_localidad: int) -> LocalidadResponse:
    localidad = localidad_service.obtener_localidad(db=db, id_localidad=id_localidad)
    return LocalidadResponse.model_validate(localidad)
