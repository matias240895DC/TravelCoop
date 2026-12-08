from datetime import UTC, datetime, timedelta

import bcrypt
import jwt

from config.settings import settings


def hashear_password(password: str) -> str:
    """Convierte la contraseña en un hash bcrypt para guardarla en la base."""
    sal = bcrypt.gensalt()
    hash_bytes = bcrypt.hashpw(password.encode("utf-8"), sal)
    return hash_bytes.decode("utf-8")


def verificar_password(password: str, password_hash: str) -> bool:
    """Devuelve True si la contraseña corresponde al hash guardado."""
    return bcrypt.checkpw(password.encode("utf-8"), password_hash.encode("utf-8"))


def crear_token_acceso(id_usuario: int) -> str:
    """Crea un token JWT con el id del usuario y una fecha de vencimiento."""
    vence = datetime.now(UTC) + timedelta(minutes=settings.jwt_expire_minutes)
    payload = {"sub": str(id_usuario), "exp": vence}
    return jwt.encode(payload, settings.jwt_secret, algorithm=settings.jwt_algorithm)