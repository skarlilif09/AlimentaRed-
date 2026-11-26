"""Consultas de usuarios."""
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models.tablas import Rol, Usuario


def por_correo(db: Session, correo: str) -> Usuario | None:
    return db.scalar(select(Usuario).where(Usuario.correo == correo.lower()))


def todos(db: Session) -> list[Usuario]:
    return list(db.scalars(select(Usuario).order_by(Usuario.id)))


def contar_donantes(db: Session) -> int:
    return db.scalar(select(func.count()).select_from(Usuario)
                     .where(Usuario.rol == Rol.DONANTE, Usuario.activo == True))  # noqa: E712
