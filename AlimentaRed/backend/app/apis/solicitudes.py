"""Solicitudes de alimentos y avisos."""
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import obtener_db
from app.core.security import requiere, usuario_actual
from app.models.tablas import Rol, Usuario
from app.repositories import solicitudes as repo
from app.schemas.datos import Avisos, CambioEstado, SolicitudEntrada, SolicitudSalida
from app.services import solicitudes as servicio

rutas = APIRouter(prefix="/solicitudes", tags=["Solicitudes"])
solo_beneficiario = requiere(Rol.BENEFICIARIO)
solo_donante = requiere(Rol.DONANTE)


@rutas.post("", response_model=SolicitudSalida, status_code=201)
def crear(datos: SolicitudEntrada, usuario: Usuario = Depends(solo_beneficiario),
          db: Session = Depends(obtener_db)):
    return servicio.a_salida(servicio.crear(db, usuario, datos), usuario)


@rutas.get("/mias", response_model=list[SolicitudSalida])
def mias(usuario: Usuario = Depends(solo_beneficiario), db: Session = Depends(obtener_db)):
    return [servicio.a_salida(s, usuario) for s in repo.del_beneficiario(db, usuario.id)]


@rutas.post("/mias/vistas", status_code=204)
def marcar_vistas(usuario: Usuario = Depends(solo_beneficiario), db: Session = Depends(obtener_db)):
    repo.marcar_vistas(db, usuario.id)
    db.commit()


@rutas.get("/recibidas", response_model=list[SolicitudSalida])
def recibidas(usuario: Usuario = Depends(solo_donante), db: Session = Depends(obtener_db)):
    return [servicio.a_salida(s, usuario) for s in repo.recibidas(db, usuario.id)]


@rutas.get("/pendientes", response_model=list[SolicitudSalida])
def pendientes(usuario: Usuario = Depends(solo_donante), db: Session = Depends(obtener_db)):
    return [servicio.a_salida(s, usuario) for s in repo.pendientes(db, usuario.id)]


@rutas.get("/avisos", response_model=Avisos)
def avisos(usuario: Usuario = Depends(usuario_actual), db: Session = Depends(obtener_db)):
    return Avisos(total=servicio.contar_avisos(db, usuario))


@rutas.patch("/{solicitud_id}", response_model=SolicitudSalida)
def cambiar(solicitud_id: int, datos: CambioEstado,
            usuario: Usuario = Depends(requiere(Rol.DONANTE, Rol.BENEFICIARIO)),
            db: Session = Depends(obtener_db)):
    """Aceptar, rechazar, cancelar o marcar como entregada."""
    return servicio.a_salida(servicio.cambiar_estado(db, usuario, solicitud_id, datos.estado), usuario)
