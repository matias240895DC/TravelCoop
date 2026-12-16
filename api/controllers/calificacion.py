from sqlalchemy.orm import Session

from config.bd.models import Calificacion, Usuario
from config.helpers.paginado import LIMITE_POR_DEFECTO
from schemas.calificacion import (
    CalificacionCreate,
    CalificacionRecibidaResponse,
    CalificacionResponse,
    ParticipanteViajeResponse,
    ResumenCalificacionesUsuario,
    UsuarioCalificacionResumen,
)
from schemas.paginado import Paginado
from services import calificacion as calificacion_service


def _a_response(calificacion: Calificacion) -> CalificacionResponse:
    return CalificacionResponse(
        id=calificacion.id,
        id_viaje=calificacion.id_viaje,
        puntuacion=calificacion.puntuacion,
        descripcion=calificacion.descripcion,
        calificador=UsuarioCalificacionResumen.model_validate(calificacion.calificador),
        calificado=UsuarioCalificacionResumen.model_validate(calificacion.calificado),
    )


def crear_calificacion(
    db: Session,
    id_viaje: int,
    datos: CalificacionCreate,
    usuario_actual: Usuario,
) -> CalificacionResponse:
    calificacion = calificacion_service.crear_calificacion(
        db=db,
        id_viaje=id_viaje,
        datos=datos,
        usuario_actual=usuario_actual,
    )
    return _a_response(calificacion)


def listar_calificaciones_viaje(
    db: Session,
    id_viaje: int,
    limit: int = LIMITE_POR_DEFECTO,
    offset: int = 0,
) -> Paginado[CalificacionResponse]:
    resultado = calificacion_service.listar_calificaciones_viaje(
        db=db,
        id_viaje=id_viaje,
        limit=limit,
        offset=offset,
    )
    return Paginado[CalificacionResponse](
        items=[_a_response(c) for c in resultado["items"]],
        total=resultado["total"],
        limit=resultado["limit"],
        offset=resultado["offset"],
    )


def _a_recibida_response(calificacion: Calificacion) -> CalificacionRecibidaResponse:
    return CalificacionRecibidaResponse(
        id=calificacion.id,
        id_viaje=calificacion.id_viaje,
        puntuacion=calificacion.puntuacion,
        descripcion=calificacion.descripcion,
        calificador=UsuarioCalificacionResumen.model_validate(calificacion.calificador),
    )


def listar_calificaciones_usuario(
    db: Session,
    id_usuario: int,
    limit: int = LIMITE_POR_DEFECTO,
    offset: int = 0,
) -> ResumenCalificacionesUsuario:
    datos = calificacion_service.listar_calificaciones_usuario(
        db=db,
        id_usuario=id_usuario,
        limit=limit,
        offset=offset,
    )
    usuario = datos["usuario"]
    pag = datos["calificaciones"]
    return ResumenCalificacionesUsuario(
        id_usuario=usuario.id,
        nombre=usuario.nombre,
        apellido=usuario.apellido,
        email=usuario.email,
        imagen=usuario.imagen,
        promedio_calificacion=datos["promedio_calificacion"],
        total_calificaciones=datos["total_calificaciones"],
        calificaciones=Paginado[CalificacionRecibidaResponse](
            items=[_a_recibida_response(c) for c in pag["items"]],
            total=pag["total"],
            limit=pag["limit"],
            offset=pag["offset"],
        ),
    )


def listar_participantes_viaje(
    db: Session,
    id_viaje: int,
    usuario_actual: Usuario,
) -> list[ParticipanteViajeResponse]:
    participantes = calificacion_service.listar_participantes_viaje(
        db=db,
        id_viaje=id_viaje,
        usuario_actual=usuario_actual,
    )
    return [ParticipanteViajeResponse(**item) for item in participantes]
