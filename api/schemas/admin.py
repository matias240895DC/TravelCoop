from pydantic import BaseModel, ConfigDict


class UsuarioAdmin(BaseModel):
    """Datos de un usuario que ve el admin. No incluye la contraseña."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    nombre: str
    apellido: str
    email: str
    active: bool
    roles: list[str] = []
