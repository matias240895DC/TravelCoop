from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from config.bd.models import IntegraRol, Rol, Usuario, Vehiculo, Viaje
from schemas.vehiculos import VehiculoCreate, VehiculoUpdate


def _normalizar_descripcion(descripcion: str | None) -> str | None:
    if descripcion is None:
        return None
    texto = descripcion.strip()
    return texto or None


def _usuario_es_admin(db: Session, id_usuario: int) -> bool:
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


def _obtener_vehiculo_o_404(db: Session, id_vehiculo: int) -> Vehiculo:
    vehiculo = db.get(Vehiculo, id_vehiculo)
    if vehiculo is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Vehículo no encontrado",
        )
    return vehiculo


def _validar_propietario_o_admin(
    db: Session,
    vehiculo: Vehiculo,
    usuario: Usuario,
) -> None:
    if vehiculo.id_usuario != usuario.id and not _usuario_es_admin(db, usuario.id):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="No tenés permiso para operar sobre este vehículo",
        )


def _validar_patente_unica(
    db: Session,
    patente: str,
    excluir_id_vehiculo: int | None = None,
) -> None:
    consulta = select(Vehiculo.id).where(Vehiculo.patente == patente)
    if excluir_id_vehiculo is not None:
        consulta = consulta.where(Vehiculo.id != excluir_id_vehiculo)

    existente = db.scalar(consulta)
    if existente is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Ya existe un vehículo registrado con esa patente",
        )


def crear_vehiculo(
    db: Session,
    datos: VehiculoCreate,
    usuario: Usuario,
) -> Vehiculo:
    if not usuario.active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Usuario bloqueado",
        )

    patente_normalizada = datos.patente.strip().upper()
    _validar_patente_unica(db, patente_normalizada)

    nuevo_vehiculo = Vehiculo(
        patente=patente_normalizada,
        marca=datos.marca.strip(),
        modelo=datos.modelo.strip(),
        lugares=datos.lugares,
        descripcion=_normalizar_descripcion(datos.descripcion),
        id_usuario=usuario.id,
    )
    db.add(nuevo_vehiculo)
    db.commit()
    db.refresh(nuevo_vehiculo)
    return nuevo_vehiculo


def listar_vehiculos(db: Session, usuario: Usuario) -> list[Vehiculo]:
    if not usuario.active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Usuario bloqueado",
        )

    if _usuario_es_admin(db, usuario.id):
        return list(db.scalars(select(Vehiculo)).all())

    return list(
        db.scalars(select(Vehiculo).where(Vehiculo.id_usuario == usuario.id)).all()
    )


def editar_vehiculo(
    db: Session,
    id_vehiculo: int,
    datos: VehiculoUpdate,
    usuario: Usuario,
) -> Vehiculo:
    if not usuario.active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Usuario bloqueado",
        )

    vehiculo = _obtener_vehiculo_o_404(db, id_vehiculo)
    _validar_propietario_o_admin(db, vehiculo, usuario)

    cambios = datos.model_dump(exclude_unset=True)
    if "patente" in cambios and cambios["patente"] is not None:
        patente_normalizada = cambios["patente"].strip().upper()
        _validar_patente_unica(db, patente_normalizada, excluir_id_vehiculo=vehiculo.id)
        vehiculo.patente = patente_normalizada
    if "marca" in cambios and cambios["marca"] is not None:
        vehiculo.marca = cambios["marca"].strip()
    if "modelo" in cambios and cambios["modelo"] is not None:
        vehiculo.modelo = cambios["modelo"].strip()
    if "lugares" in cambios and cambios["lugares"] is not None:
        vehiculo.lugares = cambios["lugares"]
    if "descripcion" in cambios:
        vehiculo.descripcion = _normalizar_descripcion(cambios["descripcion"])

    db.commit()
    db.refresh(vehiculo)
    return vehiculo


def eliminar_vehiculo(
    db: Session,
    id_vehiculo: int,
    usuario: Usuario,
) -> None:
    if not usuario.active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Usuario bloqueado",
        )

    vehiculo = _obtener_vehiculo_o_404(db, id_vehiculo)
    _validar_propietario_o_admin(db, vehiculo, usuario)

    viaje_asociado = db.scalar(select(Viaje.id).where(Viaje.id_vehiculo == vehiculo.id))
    if viaje_asociado is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="No se puede eliminar un vehículo que tiene viajes asociados",
        )

    db.delete(vehiculo)
    db.commit()
