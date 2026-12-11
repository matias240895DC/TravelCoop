from decimal import Decimal

from pydantic import BaseModel, ConfigDict


class LocalidadResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    id_georef: str | None
    nombre: str
    ciudad: str | None
    provincia: str | None
    pais: str
    latitud: Decimal | None
    longitud: Decimal | None


class ImportacionLocalidades(BaseModel):
    importadas: int
