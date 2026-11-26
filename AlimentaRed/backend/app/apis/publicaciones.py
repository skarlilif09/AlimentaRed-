"""Catálogo, CRUD de publicaciones, categorías y cifras."""
from fastapi import APIRouter, Depends, File, Query, UploadFile
from sqlalchemy.orm import Session

from app.core.database import obtener_db
from app.core.security import requiere, usuario_opcional
from app.models.tablas import EstadoSolicitud, Rol, Solicitud, Usuario
from app.repositories import publicaciones as repo
from app.repositories import solicitudes as repo_solicitudes
from app.repositories import usuarios as repo_usuarios
from app.schemas.datos import (CategoriaSalida, Estadisticas, Pagina, PublicacionEntrada,
                               PublicacionSalida, SolicitudSalida)
from app.services import publicaciones as servicio
from app.services import solicitudes as servicio_solicitudes

rutas = APIRouter(tags=["Publicaciones"])
solo_donante = requiere(Rol.DONANTE)


@rutas.get("/categorias", response_model=list[CategoriaSalida])
def categorias(db: Session = Depends(obtener_db)):
    return repo.categorias(db)


@rutas.get("/estadisticas", response_model=Estadisticas)
def estadisticas(db: Session = Depends(obtener_db)):
    """Cifras calculadas desde la base de datos."""
    return Estadisticas(
        alimentos_disponibles=repo.contar_vigentes(db),
        entregas_completadas=repo_solicitudes.contar(db, Solicitud.estado == EstadoSolicitud.ENTREGADA),
        donantes=repo_usuarios.contar_donantes(db))


@rutas.get("/publicaciones", response_model=Pagina)
def catalogo(buscar: str = Query("", max_length=60), categoria_id: int | None = None,
             distrito: str | None = Query(None, max_length=30), pagina: int = Query(1, ge=1, le=10000),
             por_pagina: int = Query(6, ge=1, le=24),
             usuario: Usuario | None = Depends(usuario_opcional), db: Session = Depends(obtener_db)):
    """Publicaciones disponibles y vigentes, con filtros y paginación."""
    return servicio.listar_catalogo(db, usuario, buscar, categoria_id, distrito, pagina, por_pagina)


# /mias y /todas van antes de /{publicacion_id}
@rutas.get("/publicaciones/mias", response_model=list[PublicacionSalida])
def mias(usuario: Usuario = Depends(solo_donante), db: Session = Depends(obtener_db)):
    return [servicio.a_salida(p, usuario) for p in repo.listar(db, donante_id=usuario.id)]


@rutas.get("/publicaciones/todas", response_model=list[PublicacionSalida])
def todas(usuario: Usuario = Depends(requiere(Rol.ADMINISTRADOR)), db: Session = Depends(obtener_db)):
    return [servicio.a_salida(p, usuario) for p in repo.listar(db)]


@rutas.get("/publicaciones/{publicacion_id}", response_model=PublicacionSalida)
def detalle(publicacion_id: int, usuario: Usuario | None = Depends(usuario_opcional),
            db: Session = Depends(obtener_db)):
    return servicio.a_salida(servicio.detalle(db, publicacion_id, usuario), usuario)


@rutas.post("/publicaciones", response_model=PublicacionSalida, status_code=201)
def crear(datos: PublicacionEntrada, usuario: Usuario = Depends(solo_donante),
          db: Session = Depends(obtener_db)):
    return servicio.a_salida(servicio.crear(db, usuario, datos), usuario)


@rutas.put("/publicaciones/{publicacion_id}", response_model=PublicacionSalida)
def actualizar(publicacion_id: int, datos: PublicacionEntrada,
               usuario: Usuario = Depends(solo_donante), db: Session = Depends(obtener_db)):
    return servicio.a_salida(servicio.actualizar(db, usuario, publicacion_id, datos), usuario)


@rutas.delete("/publicaciones/{publicacion_id}", status_code=204)
def eliminar(publicacion_id: int, usuario: Usuario = Depends(requiere(Rol.DONANTE, Rol.ADMINISTRADOR)),
             db: Session = Depends(obtener_db)):
    servicio.eliminar(db, usuario, publicacion_id)


@rutas.post("/publicaciones/{publicacion_id}/imagen", response_model=PublicacionSalida)
def subir_imagen(publicacion_id: int, archivo: UploadFile = File(...),
                 usuario: Usuario = Depends(solo_donante), db: Session = Depends(obtener_db)):
    contenido = archivo.file.read(servicio.MAX_BYTES_FOTO + 1)
    return servicio.a_salida(servicio.guardar_foto(db, usuario, publicacion_id, contenido), usuario)


@rutas.get("/publicaciones/{publicacion_id}/solicitudes", response_model=list[SolicitudSalida])
def solicitudes_de(publicacion_id: int, usuario: Usuario = Depends(solo_donante),
                   db: Session = Depends(obtener_db)):
    servicio.propia(db, publicacion_id, usuario)
    return [servicio_solicitudes.a_salida(s, usuario)
            for s in repo_solicitudes.de_publicacion(db, publicacion_id)]
