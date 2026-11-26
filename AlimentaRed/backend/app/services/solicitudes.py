"""Reglas de las solicitudes y sus estados."""
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.errores import Conflicto, ErrorNegocio, NoEncontrado, Prohibido
from app.core.tiempo import ahora, hoy
from app.models.tablas import EstadoPublicacion, Rol, Solicitud, Usuario
from app.models.tablas import EstadoSolicitud as E
from app.repositories import publicaciones as repo_publicaciones
from app.repositories import solicitudes as repo
from app.schemas.datos import SolicitudEntrada, SolicitudSalida

# Cambios permitidos: (estado actual, estado nuevo) -> quién puede hacerlo
PERMITIDOS = {
    (E.PENDIENTE, E.ACEPTADA): {Rol.DONANTE},
    (E.PENDIENTE, E.RECHAZADA): {Rol.DONANTE},
    (E.PENDIENTE, E.CANCELADA): {Rol.BENEFICIARIO},
    (E.ACEPTADA, E.CANCELADA): {Rol.DONANTE, Rol.BENEFICIARIO},
    (E.ACEPTADA, E.ENTREGADA): {Rol.DONANTE},
}


def a_salida(s: Solicitud, usuario: Usuario) -> SolicitudSalida:
    pub = s.publicacion
    whatsapp = None
    if s.estado == E.ACEPTADA:  # el celular solo se comparte si se aceptó
        otro = pub.donante if usuario.id == s.beneficiario_id else s.beneficiario
        whatsapp = f"https://wa.me/51{otro.telefono}"
    return SolicitudSalida(
        id=s.id, publicacion_id=pub.id, titulo=pub.titulo, unidad=pub.unidad,
        donante=pub.donante.nombre, beneficiario=s.beneficiario.nombre,
        cantidad=s.cantidad, mensaje=s.mensaje, estado=s.estado,
        respuesta_nueva=not s.respuesta_vista, creada_en=s.creada_en,
        limite_recojo=pub.limite_recojo, direccion_recojo=pub.direccion_recojo,
        whatsapp=whatsapp)


def crear(db: Session, beneficiario: Usuario, datos: SolicitudEntrada) -> Solicitud:
    pub = repo_publicaciones.por_id(db, datos.publicacion_id)
    if (pub is None or pub.estado != EstadoPublicacion.DISPONIBLE or not pub.donante.activo
            or pub.fecha_vencimiento < hoy() or pub.limite_recojo <= ahora()):
        raise NoEncontrado("La publicación ya no está disponible")
    if datos.cantidad > pub.cantidad_disponible:
        raise ErrorNegocio(f"Solo quedan {pub.cantidad_disponible} {pub.unidad}")
    if repo.activa(db, pub.id, beneficiario.id):
        raise Conflicto("Ya tienes una solicitud activa para este alimento")
    solicitud = Solicitud(publicacion_id=pub.id, beneficiario_id=beneficiario.id,
                          cantidad=datos.cantidad, mensaje=datos.mensaje)
    db.add(solicitud)
    try:
        db.commit()
    except IntegrityError:  # el índice único evita el duplicado
        db.rollback()
        raise Conflicto("Ya tienes una solicitud activa para este alimento")
    return solicitud


def cambiar_estado(db: Session, usuario: Usuario, solicitud_id: int, nuevo: str) -> Solicitud:
    solicitud = repo.por_id(db, solicitud_id)
    if solicitud is None:
        raise NoEncontrado("La solicitud no existe")
    es_suya = (usuario.rol == Rol.BENEFICIARIO and solicitud.beneficiario_id == usuario.id) or (
        usuario.rol == Rol.DONANTE and solicitud.publicacion.donante_id == usuario.id)
    if not es_suya:
        raise Prohibido("Esta solicitud no es tuya")

    # Se bloquea la publicación y se vuelve a leer la solicitud ya con el bloqueo.
    pub = repo_publicaciones.por_id(db, solicitud.publicacion_id, bloquear=True)
    if pub is None:
        raise NoEncontrado("La publicación fue eliminada")
    db.refresh(solicitud)

    quienes = PERMITIDOS.get((solicitud.estado, nuevo))
    if quienes is None:
        raise Conflicto(f"Una solicitud {solicitud.estado} no puede pasar a {nuevo}")
    if usuario.rol not in quienes:
        raise Prohibido("Tu tipo de cuenta no permite esta acción")

    if nuevo == E.ACEPTADA:
        if pub.fecha_vencimiento < hoy():
            raise Conflicto("El alimento ya venció")
        if solicitud.cantidad > pub.cantidad_disponible:
            raise Conflicto("Ya no queda cantidad suficiente")
        pub.cantidad_disponible -= solicitud.cantidad
        if pub.cantidad_disponible == 0:
            pub.estado = EstadoPublicacion.RESERVADA
    elif nuevo == E.CANCELADA and solicitud.estado == E.ACEPTADA:
        pub.cantidad_disponible += solicitud.cantidad
        pub.estado = EstadoPublicacion.DISPONIBLE

    solicitud.estado = nuevo
    solicitud.respondida_en = ahora()
    # El beneficiario recibe aviso cuando quien cambia el estado es el donante.
    solicitud.respuesta_vista = usuario.rol == Rol.BENEFICIARIO
    db.flush()

    if nuevo == E.ENTREGADA and pub.cantidad_disponible == 0 and not repo.contar(
            db, Solicitud.publicacion_id == pub.id, Solicitud.estado == E.ACEPTADA):
        pub.estado = EstadoPublicacion.ENTREGADA
    db.commit()
    return solicitud


def contar_avisos(db: Session, usuario: Usuario) -> int:
    if usuario.rol == Rol.DONANTE:
        return repo.contar_pendientes(db, usuario.id)
    if usuario.rol == Rol.BENEFICIARIO:
        return repo.contar_sin_ver(db, usuario.id)
    return 0
