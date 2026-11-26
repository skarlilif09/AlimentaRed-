"""Consultas de publicaciones y categorías."""
from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session, joinedload

from app.core.tiempo import ahora, hoy
from app.models.tablas import Categoria, EstadoPublicacion, Publicacion, Usuario

_CON_RELACIONES = (joinedload(Publicacion.donante), joinedload(Publicacion.categoria))


def categorias(db: Session) -> list[Categoria]:
    return list(db.scalars(select(Categoria).order_by(Categoria.id)))


def por_id(db: Session, publicacion_id: int, bloquear: bool = False) -> Publicacion | None:
    consulta = select(Publicacion).where(Publicacion.id == publicacion_id,
                                         Publicacion.eliminada == False)  # noqa: E712
    if bloquear:
        # En SQL Server, UPDLOCK deja la fila bloqueada hasta que termina la transacción.
        consulta = consulta.with_hint(Publicacion, "WITH (UPDLOCK, ROWLOCK)", "mssql")
        consulta = consulta.execution_options(populate_existing=True)
    return db.scalar(consulta)


def _vigentes():
    """Condiciones para que una publicación aparezca en el catálogo."""
    return [
        Publicacion.eliminada == False,  # noqa: E712
        Publicacion.estado == EstadoPublicacion.DISPONIBLE,
        Publicacion.fecha_vencimiento >= hoy(),
        Publicacion.limite_recojo > ahora(),
        Publicacion.donante.has(Usuario.activo == True),  # noqa: E712
    ]


def _escapar(texto: str) -> str:
    # En SQL Server %, _ y [ son comodines de LIKE.
    for caracter in ("\\", "%", "_", "["):
        texto = texto.replace(caracter, "\\" + caracter)
    return texto


def buscar_vigentes(db: Session, buscar: str, categoria_id: int | None, distrito: str | None,
                    pagina: int, por_pagina: int) -> tuple[list[Publicacion], int]:
    condiciones = _vigentes()
    if buscar:
        patron = f"%{_escapar(buscar)}%"
        condiciones.append(or_(
            Publicacion.titulo.ilike(patron, escape="\\"),
            Publicacion.descripcion.ilike(patron, escape="\\"),
        ))
    if categoria_id:
        condiciones.append(Publicacion.categoria_id == categoria_id)
    if distrito:
        condiciones.append(Publicacion.distrito == distrito)

    total = db.scalar(select(func.count()).select_from(Publicacion).where(*condiciones))
    consulta = (select(Publicacion).options(*_CON_RELACIONES).where(*condiciones)
                .order_by(Publicacion.creada_en.desc(), Publicacion.id.desc())
                .offset((pagina - 1) * por_pagina).limit(por_pagina))
    return list(db.scalars(consulta)), total


def contar_vigentes(db: Session) -> int:
    return db.scalar(select(func.count()).select_from(Publicacion).where(*_vigentes()))


def listar(db: Session, donante_id: int | None = None) -> list[Publicacion]:
    consulta = (select(Publicacion).options(*_CON_RELACIONES)
                .where(Publicacion.eliminada == False)  # noqa: E712
                .order_by(Publicacion.creada_en.desc(), Publicacion.id.desc()))
    if donante_id is not None:
        consulta = consulta.where(Publicacion.donante_id == donante_id)
    return list(db.scalars(consulta))
