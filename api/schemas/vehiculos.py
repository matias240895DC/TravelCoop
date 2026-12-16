from pydantic import BaseModel, ConfigDict, Field


class VehiculoCreate(BaseModel):
    patente: str = Field(..., min_length=2, max_length=20)
    marca: str = Field(..., min_length=1, max_length=100)
    modelo: str = Field(..., min_length=1, max_length=100)
    lugares: int = Field(..., ge=1, le=50)
    descripcion: str | None = Field(None, max_length=500)


class VehiculoUpdate(BaseModel):
    patente: str | None = Field(default=None, min_length=2, max_length=20)
    marca: str | None = Field(default=None, min_length=1, max_length=100)
    modelo: str | None = Field(default=None, min_length=1, max_length=100)
    lugares: int | None = Field(default=None, ge=1, le=50)
    descripcion: str | None = Field(default=None, max_length=500)


class UsuarioVehiculoResumen(BaseModel):
    """Datos del dueño del vehículo."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    nombre: str
    apellido: str
    email: str


class VehiculoResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    patente: str
    marca: str
    modelo: str
    lugares: int
    descripcion: str | None
    id_usuario: int
    usuario: UsuarioVehiculoResumen | None = None


class VehiculoEliminadoResponse(BaseModel):
    mensaje: str
