from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field


class CrearViaje(BaseModel):
    fecha_salida: datetime = Field(..., description="Fecha y hora de salida del viaje")
    descripcion: str | None = Field(
        None, max_length=200, description="Descripción del viaje"
    )
    costo_por_persona: Decimal = Field(
        ...,
        ge=0,
        max_digits=10,
        decimal_places=2,
        description="Costo por persona del viaje",
    )
    id_vehiculo: int = Field(..., gt=0, description="ID de tu vehículo")
    id_localidad_origen: int = Field(..., gt=0, description="ID de la localidad de origen")
    id_localidad_destino: int = Field(..., gt=0, description="ID de la localidad de destino")


class UpdateViaje(BaseModel):
    fecha_salida: datetime | None = None
    descripcion: str | None = Field(None, max_length=200)
    active: bool | None = None
    costo_por_persona: Decimal | None = None
    id_vehiculo: int | None = Field(None, gt=0)
    id_localidad_origen: int | None = Field(None, gt=0)
    id_localidad_destino: int | None = Field(None, gt=0)


class DeleteViaje(BaseModel):
    id: int = Field(
        ..., gt=0, description="ID del viaje a eliminar, debe ser mayor a 0"
    )


class ViajeResponse(BaseModel):
    # Permite convertir automáticamente los atributos de un objeto en un diccionario
    model_config = ConfigDict(from_attributes=True)

    id: int
    fecha_salida: datetime
    fecha_creacion: datetime
    descripcion: str | None
    active: bool
    estado: str
    costo_por_persona: Decimal
    id_vehiculo: int
    id_localidad_origen: int
    id_localidad_destino: int
    lugares_libres: int = 0


class ViajeDetalleResponse(ViajeResponse):
    origen: str
    destino: str
    vehiculo: str
    organizador: str