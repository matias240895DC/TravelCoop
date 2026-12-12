from sqlalchemy import select
from sqlalchemy.orm import Session

from config.bd.models import IntegraRol, Rol, Usuario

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
