from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field


class CrearViaje(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int = Field(..., gt=0, description="ID del viaje, debe ser mayor a 0")
    fecha_salida: datetime = Field(..., description="Fecha de salida del viaje")
    fecha_creacion: datetime = Field(
        default_factory=datetime.now, description="Fecha de creación del viaje"
    )
    descripcion: str | None = Field(
        None, max_length=200, description="Descripción del viaje"
    )
    active: bool = Field(
        default=True, description="Indica si el viaje está activo o no"
    )
    costo_por_persona: Decimal = Field(
        ...,
        ge=0,
        max_digits=10,
        decimal_places=2,
        description="Costo por persona del viaje",
    )
    id_vehiculo: int = Field(
        ..., gt=0, description="ID del vehículo asociado al viaje, debe ser mayor a 0"
    )
    id_localidad_origen: int = Field(
        ...,
        gt=0,
        description="ID de la localidad de origen del viaje, debe ser mayor a 0",
    )
    id_localidad_destino: int = Field(
        ...,
        gt=0,
        description="ID de la localidad de destino del viaje, debe ser mayor a 0",
    )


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
    costo_por_persona: Decimal
    id_vehiculo: int
    id_localidad_origen: int
    id_localidad_destino: int
