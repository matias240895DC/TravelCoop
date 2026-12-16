from pydantic import BaseModel, ConfigDict, Field

from schemas.paginado import Paginado


class CalificacionCreate(BaseModel):
    """Datos para calificar a un compañero de un viaje finalizado."""

    id_usuario_calificado: int = Field(
        ..., gt=0, description="ID del usuario a calificar (organizador o pasajero)"
    )
    puntuacion: int = Field(..., ge=1, le=5, description="Puntaje del 1 al 5")
    descripcion: str | None = Field(
        default=None,
        max_length=500,
        description="Comentario opcional sobre la experiencia en el viaje",
    )


class UsuarioCalificacionResumen(BaseModel):
    """Datos identificatorios del usuario calificador o calificado."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    nombre: str
    apellido: str
    email: str
    imagen: str | None


class CalificacionResponse(BaseModel):
    """Respuesta de una calificación individual con los objetos calificador y calificado."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    id_viaje: int
    puntuacion: int
    descripcion: str | None
    calificador: UsuarioCalificacionResumen
    calificado: UsuarioCalificacionResumen


class CalificacionRecibidaResponse(BaseModel):
    """Calificación recibida por un usuario (omite 'calificado' por estar en la cabecera)."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    id_viaje: int
    puntuacion: int
    descripcion: str | None
    calificador: UsuarioCalificacionResumen


class ResumenCalificacionesUsuario(BaseModel):
    """Reputación y listado paginado de calificaciones recibidas por un usuario."""

    id_usuario: int
    nombre: str
    apellido: str
    email: str
    imagen: str | None
    promedio_calificacion: float | None
    total_calificaciones: int
    calificaciones: Paginado[CalificacionRecibidaResponse]


class ParticipanteViajeResponse(BaseModel):
    """Participante de un viaje (organizador o pasajero aceptado) elegible para calificar."""

    id_usuario: int
    nombre: str
    apellido: str
    email: str
    imagen: str | None
    rol_participacion: str
    ya_calificado: bool
