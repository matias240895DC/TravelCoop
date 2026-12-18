from datetime import date, datetime, timedelta
from typing import Any

from fastapi import HTTPException, status
from sqlalchemy import delete, func, select
from sqlalchemy.orm import Session

from config.bd.models import Localidad, PasajeroViaje, Rol, Usuario, Vehiculo, Viaje
from config.helpers.paginado import paginar
from schemas.viaje import CrearViaje, UpdateViaje
from services.rol import asignar_rol_usuario, obtener_rol_activo


def usuario_tiene_viaje_activo(db: Session, id_usuario: int) -> bool:
    """Devuelve True si el usuario ya organiza o está aceptado como pasajero en un viaje activo."""
    organiza_por_vehiculo = db.scalar(
        select(Viaje.id)
        .join(Vehiculo, Vehiculo.id == Viaje.id_vehiculo)
        .where(
            Vehiculo.id_usuario == id_usuario,
            Viaje.estado == "activo",
        )
        .limit(1)
    )
    if organiza_por_vehiculo is not None:
        return True

    participa_activo = db.scalar(
        select(PasajeroViaje.id)
        .join(Viaje, Viaje.id == PasajeroViaje.id_viaje)
        .join(Rol, Rol.id == PasajeroViaje.id_rol)
        .where(
            PasajeroViaje.id_usuario == id_usuario,
            Viaje.estado == "activo",
            (Rol.nombre == "organizador")
            | ((Rol.nombre == "pasajero") & (PasajeroViaje.estado_reserva == "aceptada")),
        )
        .limit(1)
    )
    return participa_activo is not None


def crear_viaje(db: Session, viaje_data: CrearViaje, usuario: Usuario) -> Viaje:
    if usuario_tiene_viaje_activo(db, usuario.id):
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=(
                "Ya tenés un viaje activo como organizador o pasajero. "
                "Tenés que finalizarlo, cancelarlo o bajarte antes de crear otro."
            ),
        )

    vehiculo = db.get(Vehiculo, viaje_data.id_vehiculo)
    if vehiculo is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"El vehículo {viaje_data.id_vehiculo} no existe.",
        )
    if vehiculo.id_usuario != usuario.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="El vehículo no te pertenece.",
        )

    fecha_salida = viaje_data.fecha_salida.replace(tzinfo=None)
    if fecha_salida <= datetime.now():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="La fecha de salida debe ser futura.",
        )

    if viaje_data.id_localidad_origen == viaje_data.id_localidad_destino:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="La localidad de origen y destino no pueden ser la misma.",
        )

    ids_localidades = (
        viaje_data.id_localidad_origen,
        viaje_data.id_localidad_destino,
    )
    for id_localidad in ids_localidades:
        if db.get(Localidad, id_localidad) is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"La localidad {id_localidad} no existe.",
            )

    rol_organizador = obtener_rol_activo(db, "organizador")

    datos = viaje_data.model_dump()
    datos["fecha_salida"] = fecha_salida
    nuevo_viaje = Viaje(**datos, estado="activo", active=True)
    db.add(nuevo_viaje)
    db.flush()

    db.add(
        PasajeroViaje(
            id_usuario=usuario.id,
            id_viaje=nuevo_viaje.id,
            id_rol=rol_organizador.id,
            estado_reserva="aceptada",
        )
    )
    asignar_rol_usuario(db, usuario.id, rol_organizador.id)

    # Si tenía solicitudes pendientes en viajes de otros, se eliminan al crear su propio viaje.
    db.execute(
        delete(PasajeroViaje).where(
            PasajeroViaje.id_usuario == usuario.id,
            PasajeroViaje.id_viaje != nuevo_viaje.id,
            PasajeroViaje.estado_reserva == "pendiente",
        )
    )

    db.commit()
    db.refresh(nuevo_viaje)
    return nuevo_viaje


def _obtener_viaje_del_organizador(
    db: Session, viaje_id: int, usuario: Usuario
) -> Viaje:
    """Devuelve el viaje si existe y el usuario es su organizador."""
    viaje = db.get(Viaje, viaje_id)
    if viaje is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"El viaje con ID {viaje_id} no existe.",
        )

    vehiculo = db.get(Vehiculo, viaje.id_vehiculo)
    if vehiculo is None or vehiculo.id_usuario != usuario.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Solo el organizador puede modificar este viaje.",
        )
    return viaje


def cancelar_viaje(db: Session, viaje_id: int, usuario: Usuario) -> Viaje:
    """Cancela el viaje (estado = 'cancelado', active = False). No lo borra de la base."""
    viaje = _obtener_viaje_del_organizador(db, viaje_id, usuario)

    if viaje.estado == "cancelado":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="El viaje ya está cancelado.",
        )
    if viaje.estado == "finalizado":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No se puede cancelar un viaje que ya finalizó.",
        )

    viaje.estado = "cancelado"
    viaje.active = False
    db.execute(
        delete(PasajeroViaje).where(
            PasajeroViaje.id_viaje == viaje.id,
            PasajeroViaje.estado_reserva == "pendiente",
        )
    )
    db.commit()
    db.refresh(viaje)
    return viaje


def finalizar_viaje(db: Session, viaje_id: int, usuario: Usuario) -> Viaje:
    """Finaliza el viaje manualmente (estado = 'finalizado', active = False)."""
    viaje = _obtener_viaje_del_organizador(db, viaje_id, usuario)

    if viaje.estado == "finalizado":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="El viaje ya está finalizado.",
        )
    if viaje.estado == "cancelado":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No se puede finalizar un viaje cancelado.",
        )

    viaje.estado = "finalizado"
    viaje.active = False
    db.execute(
        delete(PasajeroViaje).where(
            PasajeroViaje.id_viaje == viaje.id,
            PasajeroViaje.estado_reserva == "pendiente",
        )
    )
    db.commit()
    db.refresh(viaje)
    return viaje


def actualizar_viaje(
    db: Session,
    viaje_id: int,
    viaje_data: UpdateViaje,
    usuario: Usuario,
) -> Viaje:
    viaje = _obtener_viaje_del_organizador(db, viaje_id, usuario)
    if viaje.estado != "activo":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No se puede editar un viaje cancelado o finalizado.",
        )
    datos_actualizados = viaje_data.model_dump(exclude_unset=True)

    if "id_vehiculo" in datos_actualizados:
        id_vehiculo = datos_actualizados["id_vehiculo"]
        vehiculo = db.get(Vehiculo, id_vehiculo)
        if vehiculo is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"El vehículo {id_vehiculo} no existe.",
            )
        if vehiculo.id_usuario != usuario.id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="El vehículo no te pertenece.",
            )

    if "fecha_salida" in datos_actualizados:
        fecha_salida = datos_actualizados["fecha_salida"].replace(tzinfo=None)
        if fecha_salida <= datetime.now():
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="La fecha de salida debe ser futura.",
            )
        datos_actualizados["fecha_salida"] = fecha_salida

    origen = datos_actualizados.get("id_localidad_origen", viaje.id_localidad_origen)
    destino = datos_actualizados.get("id_localidad_destino", viaje.id_localidad_destino)
    if origen == destino:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="La localidad de origen y destino no pueden ser la misma.",
        )

    for campo_localidad in ("id_localidad_origen", "id_localidad_destino"):
        if campo_localidad in datos_actualizados:
            id_localidad = datos_actualizados[campo_localidad]
            if db.get(Localidad, id_localidad) is None:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail=f"La localidad {id_localidad} no existe.",
                )

    for campo, valor in datos_actualizados.items():
        setattr(viaje, campo, valor)

    db.commit()
    db.refresh(viaje)
    return viaje


def calcular_lugares_libres(db: Session, viaje: Viaje) -> int:
    """Lugares del vehículo menos los pasajeros con reserva aceptada."""
    vehiculo = db.get(Vehiculo, viaje.id_vehiculo)
    if vehiculo is None:
        return 0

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
    return max(vehiculo.lugares - ocupados, 0)


def listar_viajes(
    db: Session,
    id_localidad_origen: int | None,
    id_localidad_destino: int | None,
    fecha: date | None,
    limit: int,
    offset: int,
) -> dict[str, Any]:
    """Viajes activos, futuros y con lugares libres, con filtros opcionales."""
    ocupados = (
        select(func.count(PasajeroViaje.id))
        .join(Rol, Rol.id == PasajeroViaje.id_rol)
        .where(
            PasajeroViaje.id_viaje == Viaje.id,
            Rol.nombre == "pasajero",
            PasajeroViaje.estado_reserva == "aceptada",
        )
        .correlate(Viaje)
        .scalar_subquery()
    )

    consulta = (
        select(Viaje)
        .join(Vehiculo, Vehiculo.id == Viaje.id_vehiculo)
        .where(
            Viaje.active.is_(True),
            Viaje.estado == "activo",
            Viaje.fecha_salida > datetime.now(),
            Vehiculo.lugares - ocupados > 0,
        )
        .order_by(Viaje.fecha_salida)
    )

    if id_localidad_origen is not None:
        consulta = consulta.where(Viaje.id_localidad_origen == id_localidad_origen)
    if id_localidad_destino is not None:
        consulta = consulta.where(Viaje.id_localidad_destino == id_localidad_destino)
    if fecha is not None:
        desde = datetime.combine(fecha, datetime.min.time())
        consulta = consulta.where(
            Viaje.fecha_salida >= desde,
            Viaje.fecha_salida < desde + timedelta(days=1),
        )

    return paginar(db, consulta, limit=limit, offset=offset)


def listar_todos_los_viajes(
    db: Session,
    estado: str | None,
    limit: int,
    offset: int,
) -> dict[str, Any]:
    """Lista todos los viajes (activos, finalizados y cancelados), con filtro opcional por estado."""
    consulta = select(Viaje).order_by(Viaje.id.desc())
    if estado is not None:
        consulta = consulta.where(Viaje.estado == estado)

    return paginar(db, consulta, limit=limit, offset=offset)


def obtener_detalle_viaje(db: Session, viaje_id: int) -> dict[str, Any]:
    """Busca un viaje con los nombres de sus localidades, vehículo y organizador."""
    viaje = db.get(Viaje, viaje_id)
    if viaje is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"El viaje con ID {viaje_id} no existe.",
        )

    origen = db.get(Localidad, viaje.id_localidad_origen)
    destino = db.get(Localidad, viaje.id_localidad_destino)
    vehiculo = db.get(Vehiculo, viaje.id_vehiculo)
    organizador = db.get(Usuario, vehiculo.id_usuario) if vehiculo else None

    return {
        "viaje": viaje,
        "origen": origen.nombre if origen else "",
        "destino": destino.nombre if destino else "",
        "vehiculo": f"{vehiculo.marca} {vehiculo.modelo}" if vehiculo else "",
        "organizador": (
            f"{organizador.nombre} {organizador.apellido}" if organizador else ""
        ),
        "lugares_libres": calcular_lugares_libres(db, viaje),
    }


def listar_mis_viajes(
    db: Session,
    usuario: Usuario,
    rol: str,
    limit: int,
    offset: int,
) -> dict[str, Any]:
    """RF-08: viajes que el usuario organiza o en los que participa.

    - rol "organizador": viajes hechos con un vehículo del usuario.
    - rol "pasajero": viajes donde el usuario tiene una solicitud aceptada.
    Incluye viajes pasados, finalizados y cancelados, para que el usuario vea su historial.
    """
    if rol == "organizador":
        consulta = (
            select(Viaje)
            .join(Vehiculo, Vehiculo.id == Viaje.id_vehiculo)
            .where(Vehiculo.id_usuario == usuario.id)
        )
    else:
        consulta = (
            select(Viaje)
            .join(PasajeroViaje, PasajeroViaje.id_viaje == Viaje.id)
            .join(Rol, Rol.id == PasajeroViaje.id_rol)
            .where(
                PasajeroViaje.id_usuario == usuario.id,
                Rol.nombre == "pasajero",
                PasajeroViaje.estado_reserva == "aceptada",
            )
        )

    consulta = consulta.order_by(Viaje.fecha_salida.desc())
    return paginar(db, consulta, limit=limit, offset=offset)
