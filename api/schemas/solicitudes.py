from datetime import datetime

from pydantic import BaseModel, ConfigDict


class UsuarioSolicitudResumen(BaseModel):
    """Datos públicos y reputación del usuario que realiza la solicitud."""

    id: int
    nombre: str
    apellido: str
    email: str
    imagen: str | None
    promedio_calificacion: float | None = None
    total_calificaciones: int = 0


class ViajeSolicitudResumen(BaseModel):
    """Resumen del viaje asociado a la solicitud."""

    id: int
    fecha_salida: datetime
    estado: str
    origen: str
    destino: str


class SolicitudResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    id_viaje: int
    id_usuario: int
    estado_reserva: str
    rol_participacion: str
    usuario: UsuarioSolicitudResumen | None = None
    viaje: ViajeSolicitudResumen | None = None
