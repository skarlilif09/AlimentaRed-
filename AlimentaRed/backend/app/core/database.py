"""Conexión con la base de datos (SQL Server)."""
from collections.abc import Iterator

from sqlalchemy import create_engine, event
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

from app.core.config import ajustes

motor = create_engine(ajustes.database_url, pool_pre_ping=True)
SesionLocal = sessionmaker(bind=motor, autoflush=False)

# SQLite solo se usa en las pruebas; hay que activar las llaves foráneas.
if motor.dialect.name == "sqlite":
    @event.listens_for(motor, "connect")
    def _activar_llaves(conexion, _):
        conexion.execute("PRAGMA foreign_keys=ON")


class Base(DeclarativeBase):
    pass


def obtener_db() -> Iterator[Session]:
    db = SesionLocal()
    try:
        yield db
    finally:
        db.close()
