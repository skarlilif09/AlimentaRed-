"""Consultas de solicitudes."""
from sqlalchemy import func, select, update
from sqlalchemy.orm import Session, joinedload

from app.models.tablas import EstadoSolicitud as E
from app.models.tablas import Publicacion, Solicitud

ACTIVAS = (E.PENDIENTE, E.ACEPTADA)

_CON_RELACIONES = (
    joinedload(Solicitud.publicacion).joinedload(Publicacion.donante),
    joinedload(Solicitud.beneficiario),
)


def _listar(db: Session, *condiciones) -> list[Solicitud]:
    consulta = (select(Solicitud).options(*_CON_RELACIONES).where(*condiciones)
                .order_by(Solicitud.creada_en.desc(), Solicitud.id.desc()))
    return list(db.scalars(consulta))


def _del_donante(donante_id: int):
    return Solicitud.publicacion.has(Publicacion.donante_id == donante_id)


def por_id(db: Session, solicitud_id: int) -> Solicitud | None:
    return db.get(Solicitud, solicitud_id)


def activa(db: Session, publicacion_id: int, beneficiario_id: int) -> Solicitud | None:
    return db.scalar(select(Solicitud).where(
        Solicitud.publicacion_id == publicacion_id,
        Solicitud.beneficiario_id == beneficiario_id,
        Solicitud.estado.in_(ACTIVAS)))


def del_beneficiario(db: Session, beneficiario_id: int) -> list[Solicitud]:
    return _listar(db, Solicitud.beneficiario_id == beneficiario_id)


def recibidas(db: Session, donante_id: int) -> list[Solicitud]:
    return _listar(db, _del_donante(donante_id))


def pendientes(db: Session, donante_id: int) -> list[Solicitud]:
    return _listar(db, _del_donante(donante_id), Solicitud.estado == E.PENDIENTE)


def de_publicacion(db: Session, publicacion_id: int) -> list[Solicitud]:
    return _listar(db, Solicitud.publicacion_id == publicacion_id)


def contar(db: Session, *condiciones) -> int:
    return db.scalar(select(func.count()).select_from(Solicitud).where(*condiciones))


def contar_pendientes(db: Session, donante_id: int) -> int:
    return contar(db, _del_donante(donante_id), Solicitud.estado == E.PENDIENTE)


def contar_sin_ver(db: Session, beneficiario_id: int) -> int:
    return contar(db, Solicitud.beneficiario_id == beneficiario_id,
                  Solicitud.respuesta_vista == False)  # noqa: E712


def marcar_vistas(db: Session, beneficiario_id: int) -> None:
    db.execute(update(Solicitud).where(Solicitud.beneficiario_id == beneficiario_id)
               .values(respuesta_vista=True))
