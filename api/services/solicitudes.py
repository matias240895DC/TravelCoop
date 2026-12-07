from fastapi import HTTPException, status
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from config.bd.models import IntegraRol, PasajeroViaje, Rol, Usuario, Vehiculo, Viaje
from schemas.solicitudes import SolicitudResponse


def _usuario_es_admin(db: Session, id_usuario: int) -> bool:
    """Verifica si el usuario tiene el rol 'admin' activo."""
    consulta = (
        select(IntegraRol.id)
        .join(Rol, Rol.id == IntegraRol.id_rol)
        .where(
            IntegraRol.id_usuario == id_usuario,
            Rol.nombre == "admin",
            Rol.active.is_(True),
        )
    )
    return db.execute(consulta).first() is not None


def _es_organizador_del_viaje(db: Session, viaje: Viaje, id_usuario: int) -> bool:
    vehiculo = db.scalar(select(Vehiculo).where(Vehiculo.id == viaje.id_vehiculo))
    if vehiculo and vehiculo.id_usuario == id_usuario:
        return True

    organizador = db.scalar(
        select(PasajeroViaje).where(
            PasajeroViaje.id_viaje == viaje.id,
            PasajeroViaje.id_usuario == id_usuario,
            PasajeroViaje.rol_participacion == "organizador",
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

    ocupados = db.scalar(
        select(func.count(PasajeroViaje.id)).where(
            PasajeroViaje.id_viaje == viaje.id,
            PasajeroViaje.rol_participacion == "pasajero",
            PasajeroViaje.estado_reserva == "aceptada",
        )
    ) or 0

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

    viaje = db.scalar(
        select(Viaje).where(Viaje.id == id_viaje, Viaje.active.is_(True))
    )
    if not viaje:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Viaje no encontrado o inactivo",
        )

    if _es_organizador_del_viaje(db, viaje, usuario.id):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="El organizador no puede solicitar un lugar en su propio viaje",
        )

    existente = db.scalar(
        select(PasajeroViaje).where(
            PasajeroViaje.id_viaje == id_viaje,
            PasajeroViaje.id_usuario == usuario.id,
        )
    )
    if existente:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Ya tenés una solicitud o participación registrada en este viaje",
        )

    if _cupos_disponibles(db, viaje) <= 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No hay lugares disponibles en este viaje",
        )

    nueva_solicitud = PasajeroViaje(
        id_viaje=id_viaje,
        id_usuario=usuario.id,
        estado_reserva="pendiente",
        rol_participacion="pasajero",
    )
    db.add(nueva_solicitud)
    db.commit()
    db.refresh(nueva_solicitud)
    return SolicitudResponse.model_validate(nueva_solicitud)


def resolver_solicitud(
    db: Session,
    id_solicitud: int,
    nuevo_estado: str,
    usuario: Usuario,
) -> SolicitudResponse:
    """Acepta o rechaza una solicitud. Permite actuar al organizador del viaje o a un admin."""
    if not usuario.active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Usuario bloqueado",
        )

    if nuevo_estado not in ("aceptada", "rechazada"):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Estado inválido. Debe ser 'aceptada' o 'rechazada'",
        )

    solicitud = db.scalar(
        select(PasajeroViaje).where(
            PasajeroViaje.id == id_solicitud,
            PasajeroViaje.rol_participacion == "pasajero",
        )
    )
    if not solicitud:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Solicitud no encontrada",
        )

    viaje = db.scalar(select(Viaje).where(Viaje.id == solicitud.id_viaje))
    if not viaje:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Viaje no encontrado",
        )

    es_org = _es_organizador_del_viaje(db, viaje, usuario.id)
    es_adm = _usuario_es_admin(db, usuario.id)
    if not (es_org or es_adm):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Solo el organizador del viaje o un administrador puede resolver solicitudes",
        )

    if solicitud.estado_reserva == nuevo_estado:
        return SolicitudResponse.model_validate(solicitud)

    if nuevo_estado == "aceptada" and _cupos_disponibles(db, viaje) <= 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No quedan cupos disponibles en este viaje",
        )

    solicitud.estado_reserva = nuevo_estado
    db.commit()
    db.refresh(solicitud)
    return SolicitudResponse.model_validate(solicitud)


def listar_solicitudes_viaje(
    db: Session,
    id_viaje: int,
    usuario: Usuario,
) -> list[SolicitudResponse]:
    viaje = db.scalar(select(Viaje).where(Viaje.id == id_viaje))
    if not viaje:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Viaje no encontrado",
        )

    if not (_es_organizador_del_viaje(db, viaje, usuario.id) or _usuario_es_admin(db, usuario.id)):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="No tenés permiso para ver las solicitudes de este viaje",
        )

    solicitudes = db.scalars(
        select(PasajeroViaje).where(
            PasajeroViaje.id_viaje == id_viaje,
            PasajeroViaje.rol_participacion == "pasajero",
        )
    )
    return [SolicitudResponse.model_validate(s) for s in solicitudes]