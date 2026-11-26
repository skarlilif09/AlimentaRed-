"""Reglas de las publicaciones de alimentos."""
import io
import uuid
from math import ceil

from PIL import Image, ImageOps, UnidentifiedImageError
from sqlalchemy.orm import Session

from app.core.config import ajustes
from app.core.errores import ErrorNegocio, NoEncontrado, Prohibido
from app.core.tiempo import ahora, hoy
from app.models.tablas import EstadoPublicacion, EstadoSolicitud, Publicacion, Rol, Usuario
from app.repositories import publicaciones as repo
from app.repositories import solicitudes as repo_solicitudes
from app.schemas.datos import Pagina, PublicacionEntrada, PublicacionSalida

MAX_BYTES_FOTO = 3 * 1024 * 1024
FORMATOS = {"JPEG": "jpg", "PNG": "png", "WEBP": "webp"}


def a_salida(pub: Publicacion, usuario: Usuario | None) -> PublicacionSalida:
    return PublicacionSalida(
        id=pub.id, donante_id=pub.donante_id, donante=pub.donante.nombre,
        categoria_id=pub.categoria_id, categoria=pub.categoria.nombre,
        titulo=pub.titulo, descripcion=pub.descripcion,
        cantidad_total=pub.cantidad_total, cantidad_disponible=pub.cantidad_disponible,
        unidad=pub.unidad, fecha_vencimiento=pub.fecha_vencimiento,
        limite_recojo=pub.limite_recojo, conservacion=pub.conservacion,
        requiere_refrigeracion=pub.requiere_refrigeracion, distrito=pub.distrito,
        direccion_recojo=pub.direccion_recojo if usuario else None,
        estado=pub.estado, imagen=pub.imagen)


def _validar(db: Session, datos: PublicacionEntrada) -> None:
    if not datos.declara_buen_estado:
        raise ErrorNegocio("Debes declarar que el alimento está en buen estado")
    if datos.fecha_vencimiento < hoy():
        raise ErrorNegocio("No se aceptan alimentos vencidos")
    if datos.limite_recojo <= ahora():
        raise ErrorNegocio("El límite de recojo debe ser una fecha futura")
    if datos.limite_recojo.date() > datos.fecha_vencimiento:
        raise ErrorNegocio("El recojo no puede ser después del vencimiento")
    if datos.categoria_id not in {c.id for c in repo.categorias(db)}:
        raise ErrorNegocio("La categoría no existe")


def listar_catalogo(db: Session, usuario: Usuario | None, buscar: str, categoria_id: int | None,
                    distrito: str | None, pagina: int, por_pagina: int) -> Pagina:
    items, total = repo.buscar_vigentes(db, buscar.strip(), categoria_id, distrito, pagina, por_pagina)
    return Pagina(items=[a_salida(p, usuario) for p in items], total=total,
                  pagina=pagina, paginas=max(1, ceil(total / por_pagina)))


def detalle(db: Session, publicacion_id: int, usuario: Usuario | None) -> Publicacion:
    pub = repo.por_id(db, publicacion_id)
    if pub is None:
        raise NoEncontrado("La publicación no existe")
    vigente = (pub.estado == EstadoPublicacion.DISPONIBLE and pub.fecha_vencimiento >= hoy()
               and pub.limite_recojo > ahora() and pub.donante.activo)
    involucrado = usuario is not None and (
        usuario.rol == Rol.ADMINISTRADOR or usuario.id == pub.donante_id
        or repo_solicitudes.activa(db, pub.id, usuario.id) is not None)
    if not vigente and not involucrado:
        raise NoEncontrado("La publicación ya no está disponible")
    return pub


def propia(db: Session, publicacion_id: int, donante: Usuario, bloquear: bool = False) -> Publicacion:
    pub = repo.por_id(db, publicacion_id, bloquear=bloquear)
    if pub is None:
        raise NoEncontrado("La publicación no existe")
    if pub.donante_id != donante.id:
        raise Prohibido("Esta publicación no es tuya")
    return pub


def crear(db: Session, donante: Usuario, datos: PublicacionEntrada) -> Publicacion:
    _validar(db, datos)
    pub = Publicacion(**datos.model_dump(), donante_id=donante.id,
                      cantidad_disponible=datos.cantidad_total)
    db.add(pub)
    db.commit()
    return pub


def actualizar(db: Session, donante: Usuario, publicacion_id: int, datos: PublicacionEntrada) -> Publicacion:
    pub = propia(db, publicacion_id, donante, bloquear=True)
    _validar(db, datos)
    comprometida = pub.cantidad_total - pub.cantidad_disponible
    if datos.cantidad_total < comprometida:
        raise ErrorNegocio(f"Ya comprometiste {comprometida}; la cantidad no puede ser menor")
    for campo, valor in datos.model_dump().items():
        setattr(pub, campo, valor)
    pub.cantidad_disponible = datos.cantidad_total - comprometida
    if pub.cantidad_disponible > 0:
        pub.estado = EstadoPublicacion.DISPONIBLE
    elif pub.estado == EstadoPublicacion.DISPONIBLE:
        pub.estado = EstadoPublicacion.RESERVADA
    db.commit()
    return pub


def eliminar(db: Session, usuario: Usuario, publicacion_id: int) -> None:
    """No borra la fila: la marca como eliminada para conservar el historial."""
    pub = repo.por_id(db, publicacion_id, bloquear=True)
    if pub is None:
        raise NoEncontrado("La publicación no existe")
    if usuario.rol != Rol.ADMINISTRADOR and pub.donante_id != usuario.id:
        raise Prohibido("Esta publicación no es tuya")
    pub.eliminada = True
    for solicitud in repo_solicitudes.de_publicacion(db, pub.id):
        if solicitud.estado in repo_solicitudes.ACTIVAS:
            solicitud.estado = EstadoSolicitud.CANCELADA
            solicitud.respuesta_vista = False
            solicitud.respondida_en = ahora()
    db.commit()


def guardar_foto(db: Session, donante: Usuario, publicacion_id: int, contenido: bytes) -> Publicacion:
    pub = propia(db, publicacion_id, donante)
    if len(contenido) > MAX_BYTES_FOTO:
        raise ErrorNegocio("La foto no puede pesar más de 3 MB")
    try:
        original = Image.open(io.BytesIO(contenido))
        formato = original.format
        if formato not in FORMATOS:
            raise ErrorNegocio("Solo se aceptan fotos JPG, PNG o WEBP")
        # Al volver a guardar la imagen se pierden los metadatos (por ejemplo, el GPS).
        imagen = ImageOps.exif_transpose(original).convert("RGB")
    except (UnidentifiedImageError, OSError, Image.DecompressionBombError):
        raise ErrorNegocio("El archivo no es una imagen válida")

    imagen.thumbnail((1200, 1200))
    limpia = Image.new("RGB", imagen.size)
    limpia.paste(imagen)
    nombre = f"{uuid.uuid4().hex}.{FORMATOS[formato]}"
    ajustes.carpeta_fotos.mkdir(parents=True, exist_ok=True)
    limpia.save(ajustes.carpeta_fotos / nombre, format=formato)

    anterior = pub.imagen
    pub.imagen = nombre
    db.commit()
    if anterior:
        (ajustes.carpeta_fotos / anterior).unlink(missing_ok=True)
    return pub
