import bcrypt


def hashear_password(password: str) -> str:
    """Convierte la contraseña en un hash bcrypt para guardarla en la base."""
    sal = bcrypt.gensalt()
    hash_bytes = bcrypt.hashpw(password.encode("utf-8"), sal)
    return hash_bytes.decode("utf-8")


def verificar_password(password: str, password_hash: str) -> bool:
    """Devuelve True si la contraseña corresponde al hash guardado."""
    return bcrypt.checkpw(password.encode("utf-8"), password_hash.encode("utf-8"))