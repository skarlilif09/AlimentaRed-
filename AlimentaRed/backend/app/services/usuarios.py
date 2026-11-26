"""Reglas de cuentas: registro, ingreso, perfil y suspensión."""
from time import monotonic

from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core import security
from app.core.errores import Conflicto, DemasiadosIntentos, NoAutenticado, NoEncontrado, Prohibido
from app.models.tablas import Rol, Usuario
from app.repositories import usuarios as repo
from app.schemas.datos import PerfilEntrada, Registro

MAX_INTENTOS = 5
SEGUNDOS_BLOQUEO = 5 * 60

# (dirección, correo) -> (intentos fallidos, momento del último)
intentos: dict[tuple[str, str], tuple[int, float]] = {}


def registrar(db: Session, datos: Registro) -> Usuario:
    correo = datos.correo.lower()
    if repo.por_correo(db, correo):
        raise Conflicto("Ese correo ya está registrado")
    usuario = Usuario(nombre=datos.nombre, correo=correo, rol=datos.rol,
                      clave_hash=security.cifrar_clave(datos.clave),
                      telefono=datos.telefono, distrito=datos.distrito)
    db.add(usuario)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise Conflicto("Ese correo ya está registrado")
    return usuario


def ingresar(db: Session, correo: str, clave: str, direccion: str) -> tuple[str, Usuario]:
    llave = (direccion, correo.lower())
    fallos, ultimo = intentos.get(llave, (0, 0.0))
    if fallos >= MAX_INTENTOS:
        if monotonic() - ultimo < SEGUNDOS_BLOQUEO:
            raise DemasiadosIntentos("Demasiados intentos. Espera 5 minutos")
        fallos = 0

    usuario = repo.por_correo(db, correo)
    if usuario is None or not security.clave_correcta(clave, usuario.clave_hash):
        intentos[llave] = (fallos + 1, monotonic())
        raise NoAutenticado("Correo o contraseña incorrectos")
    if not usuario.activo:
        raise Prohibido("Tu cuenta está suspendida")

    intentos.pop(llave, None)
    return security.crear_token(usuario.id), usuario


def actualizar_perfil(db: Session, usuario: Usuario, datos: PerfilEntrada) -> Usuario:
    usuario.nombre = datos.nombre
    usuario.telefono = datos.telefono
    usuario.distrito = datos.distrito
    db.commit()
    return usuario


def cambiar_estado(db: Session, usuario_id: int, activo: bool) -> Usuario:
    usuario = db.get(Usuario, usuario_id)
    if usuario is None:
        raise NoEncontrado("El usuario no existe")
    if usuario.rol == Rol.ADMINISTRADOR:
        raise Prohibido("No se puede suspender a un administrador")
    usuario.activo = activo
    db.commit()
    return usuario
