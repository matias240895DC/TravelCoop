from datetime import datetime
from typing import Any

from fastapi import HTTPException, status
from sqlalchemy import delete, func, select
from sqlalchemy.orm import Session, joinedload

from config.bd.models import Localidad, PasajeroViaje, Rol, Usuario, Vehiculo, Viaje
from config.helpers.paginado import LIMITE_POR_DEFECTO, paginar
from schemas.solicitudes import (
    SolicitudResponse,
    UsuarioSolicitudResumen,
    ViajeSolicitudResumen,
)
from services.admin import es_admin
from services.calificacion import obtener_resumen_reputacion
from services.rol import asignar_rol_usuario, obtener_rol_activo
from services.viaje import usuario_tiene_viaje_activo


def armar_solicitud_response(
    db: Session, solicitud: PasajeroViaje
) -> SolicitudResponse:
    """Arma SolicitudResponse con los datos del usuario (y su reputación) y resumen del viaje."""
    usuario = db.get(Usuario, solicitud.id_usuario)
    viaje = db.get(Viaje, solicitud.id_viaje)

    usuario_resumen: UsuarioSolicitudResumen | None = None
    if usuario is not None:
        promedio, total = obtener_resumen_reputacion(db, usuario.id)
        usuario_resumen = UsuarioSolicitudResumen(
            id=usuario.id,
            nombre=usuario.nombre,
            apellido=usuario.apellido,
            email=usuario.email,
            imagen=usuario.imagen,
            promedio_calificacion=promedio,
            total_calificaciones=total,
        )

    viaje_resumen: ViajeSolicitudResumen | None = None
    if viaje is not None:
        origen = db.get(Localidad, viaje.id_localidad_origen)
        destino = db.get(Localidad, viaje.id_localidad_destino)
        viaje_resumen = ViajeSolicitudResumen(
            id=viaje.id,
            fecha_salida=viaje.fecha_salida,
            estado=viaje.estado,
            origen=origen.nombre if origen else "",
            destino=destino.nombre if destino else "",
        )

    return SolicitudResponse(
        id=solicitud.id,
        id_viaje=solicitud.id_viaje,
        id_usuario=solicitud.id_usuario,
        estado_reserva=solicitud.estado_reserva,
        rol_participacion=solicitud.rol_participacion,
        usuario=usuario_resumen,
        viaje=viaje_resumen,
    )


def _ahora() -> datetime:
    """Fecha y hora actual del servidor (Argentina), igual que en viaje.py."""
    return datetime.now()


def _es_organizador_del_viaje(db: Session, viaje: Viaje, id_usuario: int) -> bool:
    vehiculo = db.scalar(select(Vehiculo).where(Vehiculo.id == viaje.id_vehiculo))
    if vehiculo and vehiculo.id_usuario == id_usuario:
        return True

    organizador = db.scalar(
        select(PasajeroViaje)
        .join(Rol, Rol.id == PasajeroViaje.id_rol)
        .where(
            PasajeroViaje.id_viaje == viaje.id,
            PasajeroViaje.id_usuario == id_usuario,
            Rol.nombre == "organizador",
        )
    )
    return organizador is not None


def _cupos_disponibles(db: Session, viaje: Viaje) -> int:
    vehiculo = db.scalar(select(Vehiculo).where(Vehiculo.id == viaje.id_vehiculo))
    if not vehiculo:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Vehículo asociado al viaje no encontrado",
        )

    ocupados = (
        db.scalar(
            select(func.count(PasajeroViaje.id))
            .join(Rol, Rol.id == PasajeroViaje.id_rol)
            .where(
                PasajeroViaje.id_viaje == viaje.id,
                Rol.nombre == "pasajero",
                PasajeroViaje.estado_reserva == "aceptada",
            )
        )
        or 0
    )

    return vehiculo.lugares - ocupados


def crear_solicitud(
    db: Session,
    id_viaje: int,
    usuario: Usuario,
) -> SolicitudResponse:
    if not usuario.active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Usuario bloqueado",
        )

    if usuario_tiene_viaje_activo(db, usuario.id):
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=(
                "Ya tenés un viaje activo como organizador o pasajero. "
                "Tenés que finalizarlo o bajarte antes de pedir lugar en otro."
            ),
        )

    viaje = db.scalar(
        select(Viaje).where(
            Viaje.id == id_viaje,
            Viaje.active.is_(True),
            Viaje.estado == "activo",
        )
    )
    if not viaje:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Viaje no encontrado o inactivo",
        )

    if viaje.fecha_salida <= _ahora():
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="El viaje ya salió: no se puede pedir lugar",
        )

    if _es_organizador_del_viaje(db, viaje, usuario.id):
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="El organizador no puede solicitar un lugar en su propio viaje",
        )

    existente = db.scalar(
        select(PasajeroViaje)
        .options(joinedload(PasajeroViaje.rol))
        .where(
            PasajeroViaje.id_viaje == id_viaje,
            PasajeroViaje.id_usuario == usuario.id,
        )
    )
    if existente and existente.estado_reserva != "cancelada":
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Ya tenés una solicitud o participación registrada en este viaje",
        )

    if _cupos_disponibles(db, viaje) <= 0:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="No hay lugares disponibles en este viaje",
        )

    if existente and existente.estado_reserva == "cancelada":
        existente.estado_reserva = "pendiente"
        db.commit()
        db.refresh(existente)
        return armar_solicitud_response(db, existente)

    rol_pasajero = obtener_rol_activo(db, "pasajero")

    nueva_solicitud = PasajeroViaje(
        id_viaje=id_viaje,
        id_usuario=usuario.id,
        estado_reserva="pendiente",
        id_rol=rol_pasajero.id,
    )
    db.add(nueva_solicitud)
    db.commit()
    db.refresh(nueva_solicitud)
    return armar_solicitud_response(db, nueva_solicitud)


def resolver_solicitud(
    db: Session,
    id_solicitud: int,
    nuevo_estado: str,
    usuario: Usuario,
) -> SolicitudResponse:
    """Acepta o rechaza una solicitud. Solo puede hacerlo el organizador del viaje."""
    if not usuario.active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Acceso denegado",
        )

    if nuevo_estado not in ("aceptada", "rechazada"):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Estado inválido. Debe ser 'aceptada' o 'rechazada'",
        )

    solicitud = db.scalar(
        select(PasajeroViaje)
        .join(Rol, Rol.id == PasajeroViaje.id_rol)
        .options(joinedload(PasajeroViaje.rol))
        .where(
            PasajeroViaje.id == id_solicitud,
            Rol.nombre == "pasajero",
        )
    )
    if not solicitud:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Solicitud no encontrada",
        )

    # Bloquea la fila del viaje en la transacción para evitar sobreventa ante aprobaciones simultáneas.
    viaje = db.scalar(
        select(Viaje).where(Viaje.id == solicitud.id_viaje).with_for_update()
    )
    if not viaje:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Viaje no encontrado",
        )

    if nuevo_estado == "aceptada" and (not viaje.active or viaje.estado != "activo"):
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="El viaje está cancelado o finalizado: no se pueden aceptar pasajeros",
        )

    if not _es_organizador_del_viaje(db, viaje, usuario.id):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Solo el organizador del viaje puede aprobar o rechazar solicitudes",
        )

    if solicitud.estado_reserva == "cancelada":
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="El pasajero ya canceló esta solicitud",
        )

    if solicitud.estado_reserva == "aceptada":
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="La solicitud ya fue aceptada",
        )

    if solicitud.estado_reserva == "rechazada":
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="La solicitud ya fue rechazada",
        )

    if nuevo_estado == "aceptada":
        if usuario_tiene_viaje_activo(db, solicitud.id_usuario):
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="El usuario ya forma parte de otro viaje activo",
            )
        if _cupos_disponibles(db, viaje) <= 0:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="No quedan cupos disponibles en este viaje",
            )

    solicitud.estado_reserva = nuevo_estado
    if nuevo_estado == "aceptada":
        asignar_rol_usuario(db, solicitud.id_usuario, solicitud.id_rol)
        # Al quedar aceptado en este viaje, se eliminan las demás solicitudes pendientes del usuario.
        db.execute(
            delete(PasajeroViaje).where(
                PasajeroViaje.id_usuario == solicitud.id_usuario,
                PasajeroViaje.id != solicitud.id,
                PasajeroViaje.estado_reserva == "pendiente",
            )
        )
    db.commit()
    db.refresh(solicitud)
    return armar_solicitud_response(db, solicitud)


def salir_de_viaje(
    db: Session,
    id_viaje: int,
    usuario: Usuario,
) -> SolicitudResponse:
    """Permite que el pasajero se baje de un viaje activo o cancele su solicitud pendiente."""
    solicitud = db.scalar(
        select(PasajeroViaje)
        .join(Rol, Rol.id == PasajeroViaje.id_rol)
        .options(joinedload(PasajeroViaje.rol))
        .where(
            PasajeroViaje.id_viaje == id_viaje,
            PasajeroViaje.id_usuario == usuario.id,
            Rol.nombre == "pasajero",
        )
    )
    if not solicitud:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No tenés una solicitud ni participación como pasajero en este viaje",
        )

    viaje = db.scalar(select(Viaje).where(Viaje.id == solicitud.id_viaje))
    if not viaje or viaje.estado != "activo":
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="El viaje ya finalizó o fue cancelado",
        )

    if solicitud.estado_reserva not in ("pendiente", "aceptada"):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"No se puede cancelar una solicitud en estado '{solicitud.estado_reserva}'",
        )

    solicitud.estado_reserva = "cancelada"
    db.commit()
    db.refresh(solicitud)
    return armar_solicitud_response(db, solicitud)


def listar_mis_solicitudes(
    db: Session,
    usuario: Usuario,
    estado: str | None = None,
    limit: int = LIMITE_POR_DEFECTO,
    offset: int = 0,
) -> dict[str, Any]:
    """Lista las solicitudes enviadas por el usuario autenticado."""
    consulta = (
        select(PasajeroViaje)
        .join(Rol, Rol.id == PasajeroViaje.id_rol)
        .options(joinedload(PasajeroViaje.rol))
        .where(
            PasajeroViaje.id_usuario == usuario.id,
            Rol.nombre == "pasajero",
        )
        .order_by(PasajeroViaje.id.desc())
    )
    if estado:
        consulta = consulta.where(PasajeroViaje.estado_reserva == estado)

    return paginar(db, consulta, limit, offset)


def listar_solicitudes_viaje(
    db: Session,
    usuario: Usuario,
    id_viaje: int | None = None,
    estado: str | None = None,
    limit: int = LIMITE_POR_DEFECTO,
    offset: int = 0,
) -> dict[str, Any]:
    """Lista solicitudes paginadas, con filtro opcional por estado.

    Con id_viaje: trae las de ese viaje (organizador o admin).
    Sin id_viaje: trae las de todos los viajes (solo admin).
    """
    es_adm = es_admin(db, usuario.id)

    consulta = (
        select(PasajeroViaje)
        .join(Rol, Rol.id == PasajeroViaje.id_rol)
        .options(joinedload(PasajeroViaje.rol))
        .where(Rol.nombre == "pasajero")
        .order_by(PasajeroViaje.id)
    )

    if id_viaje is None:
        if not es_adm:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Solo un admin puede ver las solicitudes de todos los viajes",
            )
    else:
        viaje = db.scalar(select(Viaje).where(Viaje.id == id_viaje))
        if not viaje:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Viaje no encontrado",
            )
        if not (es_adm or _es_organizador_del_viaje(db, viaje, usuario.id)):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="No tenés permiso para ver las solicitudes de este viaje",
            )
        consulta = consulta.where(PasajeroViaje.id_viaje == id_viaje)

    if estado:
        consulta = consulta.where(PasajeroViaje.estado_reserva == estado)

    return paginar(db, consulta, limit, offset)
