from pydantic import BaseModel, ConfigDict, EmailStr, Field


class UsuarioCreate(BaseModel):
    """Datos para que el admin cree un usuario nuevo."""

    nombre: str = Field(..., min_length=1, max_length=100, description="Nombre")
    apellido: str = Field(..., min_length=1, max_length=100, description="Apellido")
    dni: str = Field(..., min_length=7, max_length=20, description="DNI, único")
    email: EmailStr = Field(..., description="Email, único")
    password: str = Field(
        ..., min_length=8, max_length=72, description="Contraseña (8 a 72 caracteres)"
    )
    telefono: str | None = Field(None, max_length=30, description="Teléfono")
    direccion: str | None = Field(None, max_length=255, description="Dirección")
    rol: str | None = Field(
        default=None,
        max_length=50,
        description='Nombre del rol opcional a asignar, por ejemplo "admin", "organizador" o "pasajero"',
    )


class UsuarioUpdate(BaseModel):
    """Datos que se pueden editar. Todos son opcionales: se cambia solo lo que se envía.

    La contraseña y el estado activo no se editan acá:
    el estado tiene sus propias rutas (activar y desactivar).
    """

    nombre: str | None = Field(None, min_length=1, max_length=100)
    apellido: str | None = Field(None, min_length=1, max_length=100)
    email: EmailStr | None = None
    telefono: str | None = Field(None, max_length=30)
    direccion: str | None = Field(None, max_length=255)


class UsuarioFiltros(BaseModel):
    """Filtros opcionales para buscar usuarios. Los que no se envían no filtran."""

    nombre: str | None = Field(None, description="Parte del nombre")
    apellido: str | None = Field(None, description="Parte del apellido")
    email: str | None = Field(None, description="Parte del email")
    dni: str | None = Field(None, description="DNI exacto")
    active: bool | None = Field(None, description="true = activos, false = bloqueados")


class UsuarioResponse(BaseModel):
    """Lo que la API devuelve de un usuario. Nunca incluye la contraseña."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    nombre: str
    apellido: str
    dni: str
    email: str
    telefono: str | None
    direccion: str | None
    active: bool
    roles: list[str] = []