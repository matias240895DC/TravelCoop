from pydantic import BaseModel, ConfigDict, Field


class RolCreate(BaseModel):
    """Datos para crear un rol nuevo. Solo lo hace el admin."""

    nombre: str = Field(
        ...,
        min_length=1,
        max_length=50,
        description='Nombre único, por ejemplo "admin"',
    )
    descripcion: str | None = Field(None, description="Qué puede hacer este rol")


class RolUpdate(BaseModel):
    """Datos que se pueden editar. Todos son opcionales: se cambia solo lo que se envía.

    El estado activo no se edita acá: tiene sus propias rutas (activar y desactivar).
    """

    nombre: str | None = Field(None, min_length=1, max_length=50)
    descripcion: str | None = None


class RolFiltros(BaseModel):
    """Filtros opcionales para buscar roles. Los que no se envían no filtran."""

    nombre: str | None = Field(None, description="Parte del nombre")
    active: bool | None = Field(
        None, description="true = activos, false = desactivados"
    )


class RolResponse(BaseModel):
    """Lo que la API devuelve de un rol."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    nombre: str
    active: bool
    descripcion: str | None