from typing import Any

from fastapi import HTTPException, status
from sqlalchemy import func, select
from sqlalchemy.orm import Session, joinedload

from config.bd.models import Calificacion, PasajeroViaje, Rol, Usuario, Vehiculo, Viaje
from config.helpers.paginado import LIMITE_POR_DEFECTO, paginar
from schemas.calificacion import CalificacionCreate


def obtener_resumen_reputacion(
    db: Session, id_usuario: int
) -> tuple[float | None, int]:
    """Devuelve (promedio_calificacion, total_calificaciones) recibidas por un usuario."""
    fila = db.execute(
        select(
            func.avg(Calificacion.puntuacion),
            func.count(Calificacion.id),
        ).where(Calificacion.id_usuario_calificado == id_usuario)
    ).one()
    promedio, total = fila
    total_int = int(total or 0)
    if total_int == 0 or promedio is None:
        return None, 0
    return round(float(promedio), 2), total_int


def _obtener_participantes_del_viaje(db: Session, viaje: Viaje) -> dict[int, str]:
    """Devuelve {id_usuario: rol_participacion} del organizador y pasajeros aceptados."""
    participantes: dict[int, str] = {}

    vehiculo = db.get(Vehiculo, viaje.id_vehiculo)
    if vehiculo is not None:
        participantes[vehiculo.id_usuario] = "organizador"

    filas = db.execute(
        select(PasajeroViaje.id_usuario, Rol.nombre)
        .join(Rol, Rol.id == PasajeroViaje.id_rol)
        .where(
            PasajeroViaje.id_viaje == viaje.id,
            (Rol.nombre == "organizador")
            | (
                (Rol.nombre == "pasajero")
                & (PasajeroViaje.estado_reserva == "aceptada")
            ),
        )
    ).all()
    for id_usuario, rol_nombre in filas:
        participantes[id_usuario] = rol_nombre

    return participantes


def _normalizar_descripcion(descripcion: str | None) -> str | None:
    if descripcion is None:
        return None
    limpia = descripcion.strip()
    return limpia or None


def crear_calificacion(
    db: Session,
    id_viaje: int,
    datos: CalificacionCreate,
    usuario_actual: Usuario,
) -> Calificacion:
    """Crea una calificación entre compañeros de un viaje finalizado."""
    viaje = db.get(Viaje, id_viaje)
    if viaje is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"El viaje con ID {id_viaje} no existe.",
        )

    if viaje.estado != "finalizado":
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Solo se pueden dejar calificaciones cuando el viaje está finalizado.",
        )

    if datos.id_usuario_calificado == usuario_actual.id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No podés calificarte a vos mismo.",
        )

    participantes = _obtener_participantes_del_viaje(db, viaje)

    if usuario_actual.id not in participantes:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Solo quienes participaron de este viaje pueden dejar calificaciones.",
        )

    if datos.id_usuario_calificado not in participantes:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="El usuario a calificar no participó de este viaje.",
        )

    existente = db.scalar(
        select(Calificacion.id).where(
            Calificacion.id_viaje == id_viaje,
            Calificacion.id_usuario_calificador == usuario_actual.id,
            Calificacion.id_usuario_calificado == datos.id_usuario_calificado,
        )
    )
    if existente is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Ya calificaste a este usuario en este viaje.",
        )

    calificacion = Calificacion(
        id_viaje=id_viaje,
        id_usuario_calificador=usuario_actual.id,
        id_usuario_calificado=datos.id_usuario_calificado,
        puntuacion=datos.puntuacion,
        descripcion=_normalizar_descripcion(datos.descripcion),
    )
    db.add(calificacion)
    db.commit()

    calificacion_cargada = db.scalar(
        select(Calificacion)
        .options(
            joinedload(Calificacion.calificador),
            joinedload(Calificacion.calificado),
        )
        .where(Calificacion.id == calificacion.id)
    )
    return calificacion_cargada if calificacion_cargada is not None else calificacion


def listar_calificaciones_viaje(
    db: Session,
    id_viaje: int,
    limit: int = LIMITE_POR_DEFECTO,
    offset: int = 0,
) -> dict[str, Any]:
    """Lista las calificaciones registradas en un viaje, paginadas."""
    viaje = db.get(Viaje, id_viaje)
    if viaje is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"El viaje con ID {id_viaje} no existe.",
        )

    consulta = (
        select(Calificacion)
        .options(
            joinedload(Calificacion.calificador),
            joinedload(Calificacion.calificado),
        )
        .where(Calificacion.id_viaje == id_viaje)
        .order_by(Calificacion.id.desc())
    )
    return paginar(db, consulta, limit=limit, offset=offset)


def listar_calificaciones_usuario(
    db: Session,
    id_usuario: int,
    limit: int = LIMITE_POR_DEFECTO,
    offset: int = 0,
) -> dict[str, Any]:
    """Devuelve reputación y calificaciones recibidas por un usuario."""
    usuario = db.get(Usuario, id_usuario)
    if usuario is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"El usuario con ID {id_usuario} no existe.",
        )

    promedio, total = obtener_resumen_reputacion(db, id_usuario)
    consulta = (
        select(Calificacion)
        .options(
            joinedload(Calificacion.calificador),
            joinedload(Calificacion.calificado),
        )
        .where(Calificacion.id_usuario_calificado == id_usuario)
        .order_by(Calificacion.id.desc())
    )
    paginado = paginar(db, consulta, limit=limit, offset=offset)

    return {
        "usuario": usuario,
        "promedio_calificacion": promedio,
        "total_calificaciones": total,
        "calificaciones": paginado,
    }


def listar_participantes_viaje(
    db: Session,
    id_viaje: int,
    usuario_actual: Usuario,
) -> list[dict[str, Any]]:
    """Lista el organizador y los pasajeros aceptados de un viaje, indicando a quién ya calificó."""
    viaje = db.get(Viaje, id_viaje)
    if viaje is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"El viaje con ID {id_viaje} no existe.",
        )

    participantes = _obtener_participantes_del_viaje(db, viaje)
    if not participantes:
        return []

    usuarios = list(
        db.scalars(
            select(Usuario).where(Usuario.id.in_(participantes.keys()))
        ).all()
    )
    ya_calificados = set(
        db.scalars(
            select(Calificacion.id_usuario_calificado).where(
                Calificacion.id_viaje == id_viaje,
                Calificacion.id_usuario_calificador == usuario_actual.id,
            )
        ).all()
    )

    resultado = [
        {
            "id_usuario": u.id,
            "nombre": u.nombre,
            "apellido": u.apellido,
            "email": u.email,
            "imagen": u.imagen,
            "rol_participacion": participantes[u.id],
            "ya_calificado": u.id in ya_calificados,
        }
        for u in usuarios
    ]
    resultado.sort(
        key=lambda item: (0 if item["rol_participacion"] == "organizador" else 1, item["id_usuario"])
    )
    return resultado
