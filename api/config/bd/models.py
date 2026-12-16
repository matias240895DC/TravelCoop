from datetime import datetime
from decimal import Decimal

from sqlalchemy import (
    Boolean,
    DateTime,
    ForeignKey,
    Integer,
    Numeric,
    String,
    Text,
    UniqueConstraint,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from config.bd.database import Base


class Localidad(Base):
    __tablename__ = "localidad"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    # Código de la localidad en la API Georef del gobierno. Evita duplicados al reimportar.
    id_georef: Mapped[str | None] = mapped_column(String(20), unique=True)
    nombre: Mapped[str] = mapped_column(String(150))
    ciudad: Mapped[str | None] = mapped_column(String(150))
    provincia: Mapped[str | None] = mapped_column(String(100))
    pais: Mapped[str] = mapped_column(
        String(100), default="Argentina", server_default="Argentina"
    )
    latitud: Mapped[Decimal | None] = mapped_column(Numeric(9, 6))
    longitud: Mapped[Decimal | None] = mapped_column(Numeric(9, 6))


class Usuario(Base):
    __tablename__ = "usuario"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    nombre: Mapped[str] = mapped_column(String(100))
    apellido: Mapped[str] = mapped_column(String(100))
    dni: Mapped[str] = mapped_column(String(20), unique=True)
    telefono: Mapped[str | None] = mapped_column(String(30))
    direccion: Mapped[str | None] = mapped_column(String(255))
    imagen: Mapped[str | None] = mapped_column(String(500))
    active: Mapped[bool] = mapped_column(Boolean, default=True)
    password: Mapped[str] = mapped_column(String(255))
    email: Mapped[str] = mapped_column(String(255), unique=True)
    id_localidad: Mapped[int | None] = mapped_column(ForeignKey("localidad.id"))

    vehiculos: Mapped[list["Vehiculo"]] = relationship(back_populates="usuario")


class Rol(Base):
    __tablename__ = "rol"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    nombre: Mapped[str] = mapped_column(String(50), unique=True)
    active: Mapped[bool] = mapped_column(Boolean, default=True)
    descripcion: Mapped[str | None] = mapped_column(Text)


class IntegraRol(Base):
    __tablename__ = "integra_rol"
    __table_args__ = (UniqueConstraint("id_usuario", "id_rol"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    id_usuario: Mapped[int] = mapped_column(ForeignKey("usuario.id"))
    id_rol: Mapped[int] = mapped_column(ForeignKey("rol.id"))


class Vehiculo(Base):
    __tablename__ = "vehiculo"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    patente: Mapped[str] = mapped_column(String(20), unique=True)
    marca: Mapped[str] = mapped_column(String(100))
    modelo: Mapped[str] = mapped_column(String(100))
    lugares: Mapped[int] = mapped_column(Integer)
    descripcion: Mapped[str | None] = mapped_column(Text)
    id_usuario: Mapped[int] = mapped_column(ForeignKey("usuario.id"))

    usuario: Mapped["Usuario"] = relationship(back_populates="vehiculos")
    viajes: Mapped[list["Viaje"]] = relationship(back_populates="vehiculo")


class Viaje(Base):
    __tablename__ = "viaje"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    fecha_salida: Mapped[datetime] = mapped_column(DateTime)
    fecha_creacion: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now()
    )
    descripcion: Mapped[str | None] = mapped_column(Text)
    active: Mapped[bool] = mapped_column(Boolean, default=True)
    estado: Mapped[str] = mapped_column(
        String(20), default="activo", server_default="activo"
    )
    costo_por_persona: Mapped[Decimal] = mapped_column(Numeric(10, 2))
    id_vehiculo: Mapped[int] = mapped_column(ForeignKey("vehiculo.id"))
    id_localidad_origen: Mapped[int] = mapped_column(ForeignKey("localidad.id"))
    id_localidad_destino: Mapped[int] = mapped_column(ForeignKey("localidad.id"))

    vehiculo: Mapped["Vehiculo"] = relationship(back_populates="viajes")
    localidad_origen: Mapped["Localidad"] = relationship(
        foreign_keys=[id_localidad_origen]
    )
    localidad_destino: Mapped["Localidad"] = relationship(
        foreign_keys=[id_localidad_destino]
    )


class ViajeLocalidad(Base):
    __tablename__ = "viaje_localidad"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    id_viaje: Mapped[int] = mapped_column(ForeignKey("viaje.id"))
    id_localidad: Mapped[int] = mapped_column(ForeignKey("localidad.id"))
    tipo_parada: Mapped[str] = mapped_column(String(50))
    orden: Mapped[int] = mapped_column(Integer)


class PasajeroViaje(Base):
    __tablename__ = "pasajero_viaje"
    __table_args__ = (UniqueConstraint("id_usuario", "id_viaje"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    estado_reserva: Mapped[str] = mapped_column(String(30))
    id_rol: Mapped[int] = mapped_column(ForeignKey("rol.id"))
    id_usuario: Mapped[int] = mapped_column(ForeignKey("usuario.id"))
    id_viaje: Mapped[int] = mapped_column(ForeignKey("viaje.id"))

    rol: Mapped["Rol"] = relationship()

    @property
    def rol_participacion(self) -> str:
        """Devuelve el nombre del rol asociado a la FK id_rol."""
        return self.rol.nombre


class Calificacion(Base):
    __tablename__ = "calificacion"
    __table_args__ = (
        UniqueConstraint(
            "id_viaje",
            "id_usuario_calificador",
            "id_usuario_calificado",
            name="uq_calificacion_viaje_calificador_calificado",
        ),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    descripcion: Mapped[str | None] = mapped_column(Text)
    puntuacion: Mapped[int] = mapped_column(Integer)
    id_viaje: Mapped[int] = mapped_column(ForeignKey("viaje.id"))
    id_usuario_calificador: Mapped[int] = mapped_column(ForeignKey("usuario.id"))
    id_usuario_calificado: Mapped[int] = mapped_column(ForeignKey("usuario.id"))

    calificador: Mapped["Usuario"] = relationship(
        foreign_keys=[id_usuario_calificador]
    )
    calificado: Mapped["Usuario"] = relationship(
        foreign_keys=[id_usuario_calificado]
    )


class Chat(Base):
    __tablename__ = "chat"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    create_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
    contenido: Mapped[str] = mapped_column(Text)
    id_usuario_emisor: Mapped[int] = mapped_column(ForeignKey("usuario.id"))
    id_viaje: Mapped[int] = mapped_column(ForeignKey("viaje.id"))


class UsuarioChat(Base):
    __tablename__ = "usuario_chat"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    rol_mensaje: Mapped[str] = mapped_column(String(30))
    id_usuario: Mapped[int] = mapped_column(ForeignKey("usuario.id"))
    id_chat: Mapped[int] = mapped_column(ForeignKey("chat.id"))
