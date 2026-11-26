"""Administración de usuarios."""
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import obtener_db
from app.core.security import requiere
from app.models.tablas import Rol
from app.repositories import usuarios as repo
from app.schemas.datos import EstadoUsuario, UsuarioSalida
from app.services import usuarios as servicio

rutas = APIRouter(prefix="/usuarios", tags=["Administración"],
                  dependencies=[Depends(requiere(Rol.ADMINISTRADOR))])


@rutas.get("", response_model=list[UsuarioSalida])
def listar(db: Session = Depends(obtener_db)):
    return repo.todos(db)


@rutas.patch("/{usuario_id}/estado", response_model=UsuarioSalida)
def cambiar_estado(usuario_id: int, datos: EstadoUsuario, db: Session = Depends(obtener_db)):
    return servicio.cambiar_estado(db, usuario_id, datos.activo)
