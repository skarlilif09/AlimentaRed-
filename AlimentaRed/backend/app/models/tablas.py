"""Tablas de la base de datos. Deben coincidir con database/alimentared.sql."""
from datetime import date, datetime
from enum import StrEnum

from sqlalchemy import CheckConstraint, ForeignKey, Index, Unicode, text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.core.tiempo import ahora


class Rol(StrEnum):
    DONANTE = "donante"
    BENEFICIARIO = "beneficiario"
    ADMINISTRADOR = "administrador"


class EstadoPublicacion(StrEnum):
    DISPONIBLE = "disponible"
    RESERVADA = "reservada"
    ENTREGADA = "entregada"


class EstadoSolicitud(StrEnum):
    PENDIENTE = "pendiente"
    ACEPTADA = "aceptada"
    RECHAZADA = "rechazada"
    CANCELADA = "cancelada"
    ENTREGADA = "entregada"


class Usuario(Base):
    __tablename__ = "usuarios"

    id: Mapped[int] = mapped_column(primary_key=True)
    nombre: Mapped[str] = mapped_column(Unicode(100))
    correo: Mapped[str] = mapped_column(Unicode(120), unique=True)
    clave_hash: Mapped[str] = mapped_column(Unicode(100))
    rol: Mapped[str] = mapped_column(Unicode(20))
    telefono: Mapped[str] = mapped_column(Unicode(9))
    distrito: Mapped[str] = mapped_column(Unicode(30), index=True)
    activo: Mapped[bool] = mapped_column(default=True)
    creado_en: Mapped[datetime] = mapped_column(default=ahora)


class Categoria(Base):
    __tablename__ = "categorias"

    id: Mapped[int] = mapped_column(primary_key=True)
    nombre: Mapped[str] = mapped_column(Unicode(50), unique=True)


class Publicacion(Base):
    __tablename__ = "publicaciones"
    __table_args__ = (
        CheckConstraint("cantidad_total > 0", name="ck_cantidad_total"),
        CheckConstraint("cantidad_disponible >= 0 AND cantidad_disponible <= cantidad_total",
                        name="ck_cantidad_disponible"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    donante_id: Mapped[int] = mapped_column(ForeignKey("usuarios.id"), index=True)
    categoria_id: Mapped[int] = mapped_column(ForeignKey("categorias.id"), index=True)
    titulo: Mapped[str] = mapped_column(Unicode(80))
    descripcion: Mapped[str] = mapped_column(Unicode(500))
    cantidad_total: Mapped[int]
    cantidad_disponible: Mapped[int]
    unidad: Mapped[str] = mapped_column(Unicode(20))
    fecha_vencimiento: Mapped[date]
    limite_recojo: Mapped[datetime]
    conservacion: Mapped[str] = mapped_column(Unicode(150))
    requiere_refrigeracion: Mapped[bool] = mapped_column(default=False)
    declara_buen_estado: Mapped[bool]
    distrito: Mapped[str] = mapped_column(Unicode(30), index=True)
    direccion_recojo: Mapped[str] = mapped_column(Unicode(150))
    estado: Mapped[str] = mapped_column(Unicode(20), default=EstadoPublicacion.DISPONIBLE, index=True)
    imagen: Mapped[str | None] = mapped_column(Unicode(60))
    eliminada: Mapped[bool] = mapped_column(default=False)
    creada_en: Mapped[datetime] = mapped_column(default=ahora)

    donante: Mapped[Usuario] = relationship()
    categoria: Mapped[Categoria] = relationship()


# Un beneficiario no puede tener dos solicitudes activas para la misma publicación.
_ACTIVAS = text("estado IN ('pendiente', 'aceptada')")


class Solicitud(Base):
    __tablename__ = "solicitudes"
    __table_args__ = (
        CheckConstraint("cantidad > 0", name="ck_solicitud_cantidad"),
        Index("ux_solicitud_activa", "publicacion_id", "beneficiario_id", unique=True,
              mssql_where=_ACTIVAS, sqlite_where=_ACTIVAS),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    publicacion_id: Mapped[int] = mapped_column(ForeignKey("publicaciones.id"), index=True)
    beneficiario_id: Mapped[int] = mapped_column(ForeignKey("usuarios.id"), index=True)
    cantidad: Mapped[int]
    mensaje: Mapped[str] = mapped_column(Unicode(300), default="")
    estado: Mapped[str] = mapped_column(Unicode(20), default=EstadoSolicitud.PENDIENTE)
    respuesta_vista: Mapped[bool] = mapped_column(default=True)
    creada_en: Mapped[datetime] = mapped_column(default=ahora)
    respondida_en: Mapped[datetime | None]

    publicacion: Mapped[Publicacion] = relationship()
    beneficiario: Mapped[Usuario] = relationship()
