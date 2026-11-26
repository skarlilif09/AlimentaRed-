"""Registro, inicio de sesión y perfil."""
from fastapi import APIRouter, Depends, Request
from sqlalchemy.orm import Session

from app.core.database import obtener_db
from app.core.security import usuario_actual
from app.models.tablas import Usuario
from app.schemas.datos import Login, PerfilEntrada, Registro, Token, UsuarioSalida
from app.services import usuarios as servicio

rutas = APIRouter(prefix="/auth", tags=["Cuentas"])


@rutas.post("/registro", response_model=UsuarioSalida, status_code=201)
def registro(datos: Registro, db: Session = Depends(obtener_db)):
    """Crea una cuenta de donante o beneficiario."""
    return servicio.registrar(db, datos)


@rutas.post("/login", response_model=Token)
def login(datos: Login, peticion: Request, db: Session = Depends(obtener_db)):
    """Devuelve un token válido por 60 minutos."""
    direccion = peticion.client.host if peticion.client else "?"
    token, usuario = servicio.ingresar(db, datos.correo, datos.clave, direccion)
    return {"token": token, "usuario": usuario}


@rutas.get("/yo", response_model=UsuarioSalida)
def ver_perfil(usuario: Usuario = Depends(usuario_actual)):
    return usuario


@rutas.put("/yo", response_model=UsuarioSalida)
def actualizar_perfil(datos: PerfilEntrada, usuario: Usuario = Depends(usuario_actual),
                      db: Session = Depends(obtener_db)):
    return servicio.actualizar_perfil(db, usuario, datos)
