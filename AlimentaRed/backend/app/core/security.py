"""Contraseñas, tokens y control de acceso por rol."""
from collections.abc import Callable
from datetime import datetime, timedelta, timezone

import bcrypt
import jwt
from fastapi import Depends
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from app.core.config import ajustes
from app.core.database import obtener_db
from app.core.errores import NoAutenticado, Prohibido
from app.models.tablas import Rol, Usuario

esquema_token = HTTPBearer(auto_error=False)


def cifrar_clave(clave: str) -> str:
    return bcrypt.hashpw(clave.encode(), bcrypt.gensalt()).decode()


def clave_correcta(clave: str, clave_hash: str) -> bool:
    datos = clave.encode()
    if len(datos) > 72:  # bcrypt solo admite 72 bytes
        return False
    return bcrypt.checkpw(datos, clave_hash.encode())


def crear_token(usuario_id: int) -> str:
    vence = datetime.now(timezone.utc) + timedelta(minutes=ajustes.minutos_token)
    return jwt.encode({"sub": str(usuario_id), "exp": vence}, ajustes.secret_key, algorithm="HS256")


def usuario_opcional(
    credenciales: HTTPAuthorizationCredentials | None = Depends(esquema_token),
    db: Session = Depends(obtener_db),
) -> Usuario | None:
    """Devuelve el usuario de la sesión, o None si es un visitante."""
    if credenciales is None:
        return None
    try:
        datos = jwt.decode(credenciales.credentials, ajustes.secret_key, algorithms=["HS256"])
        usuario = db.get(Usuario, int(datos["sub"]))
    except (jwt.InvalidTokenError, KeyError, ValueError):
        raise NoAutenticado("Tu sesión expiró. Vuelve a ingresar")
    if usuario is None:
        raise NoAutenticado("Tu sesión expiró. Vuelve a ingresar")
    # Se revisa en cada petición, así la suspensión se aplica de inmediato.
    if not usuario.activo:
        raise Prohibido("Tu cuenta está suspendida")
    return usuario


def usuario_actual(usuario: Usuario | None = Depends(usuario_opcional)) -> Usuario:
    if usuario is None:
        raise NoAutenticado("Debes iniciar sesión")
    return usuario


def requiere(*roles: Rol) -> Callable[..., Usuario]:
    """Restringe una ruta a los roles indicados."""
    def verificar(usuario: Usuario = Depends(usuario_actual)) -> Usuario:
        if usuario.rol not in roles:
            raise Prohibido("Tu tipo de cuenta no permite esta acción")
        return usuario
    return verificar
