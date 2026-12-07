from pydantic import BaseModel, ConfigDict


class SolicitudResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    id_viaje: int
    id_usuario: int
    estado_reserva: str
    rol_participacion: str