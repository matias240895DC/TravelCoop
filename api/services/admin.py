from typing import Any

from sqlalchemy import select
from sqlalchemy.orm import Session

from config.bd.models import IntegraRol, PasajeroViaje, Rol, Usuario, Viaje
from config.helpers.paginado import paginar

# Nombre del rol de administrador, tal como figura en la tabla "rol".
NOMBRE_ROL_ADMIN = "admin"


def es_admin(db: Session, id_usuario: int) -> bool:
    """Devuelve True si el usuario tiene el rol admin activo."""
    consulta = (
        select(IntegraRol.id)
        .join(Rol, Rol.id == IntegraRol.id_rol)
        .where(
            IntegraRol.id_usuario == id_usuario,
            Rol.nombre == NOMBRE_ROL_ADMIN,
            Rol.active.is_(True),
        )
    )
    return db.execute(consulta).first() is not None


def listar_usuarios(db: Session) -> list[Usuario]:
    """Devuelve todos los usuarios, ordenados por id."""
    return list(db.scalars(select(Usuario).order_by(Usuario.id)))


def listar_solicitudes(
    db: Session,
    estado: str | None,
    id_viaje: int | None,
    limit: int,
    offset: int,
) -> dict[str, Any]:
    """Devuelve las solicitudes de todos los viajes, paginadas (RF-09).

    Solo trae las filas de pasajeros: el organizador no es una solicitud.
    Se puede filtrar por estado (pendiente, aceptada, rechazada) y por viaje.
    """
    consulta = (
        select(PasajeroViaje)
        .where(PasajeroViaje.rol_participacion == "pasajero")
        .order_by(PasajeroViaje.id)
    )
    if estado:
        consulta = consulta.where(PasajeroViaje.estado_reserva == estado)
    if id_viaje:
        consulta = consulta.where(PasajeroViaje.id_viaje == id_viaje)

    return paginar(db, consulta, limit, offset)


def listar_viajes(
    db: Session,
    active: bool | None,
    limit: int,
    offset: int,
) -> dict[str, Any]:
    """Devuelve todos los viajes (activos y cancelados), paginados (RF-09)."""
    consulta = select(Viaje).order_by(Viaje.id)
    if active is not None:
        consulta = consulta.where(Viaje.active.is_(active))

    return paginar(db, consulta, limit, offset)