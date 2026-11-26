"""Prepara una base de datos aparte para las pruebas.

Por defecto usa un archivo SQLite temporal. Para probar con SQL Server, crea una
base vacía llamada alimentared_test y define TEST_DATABASE_URL con su conexión.
"""
import os
import tempfile
from datetime import datetime, time, timedelta
from pathlib import Path

import pytest

_temporal = Path(tempfile.mkdtemp())
os.environ["DATABASE_URL"] = os.environ.get("TEST_DATABASE_URL") or f"sqlite:///{_temporal / 'pruebas.db'}"
os.environ["SECRET_KEY"] = "clave-solo-para-las-pruebas-0123456789"
os.environ["CARPETA_FOTOS"] = str(_temporal / "fotos")

from fastapi.testclient import TestClient  # noqa: E402

from app.core.database import Base, SesionLocal, motor  # noqa: E402
from app.core.security import cifrar_clave  # noqa: E402
from app.core.tiempo import hoy  # noqa: E402
from app.main import app  # noqa: E402
from app.models.tablas import Categoria, Usuario  # noqa: E402
from app.services.usuarios import intentos  # noqa: E402

# Protección: las pruebas borran las tablas, así que la base debe ser de pruebas.
if motor.dialect.name != "sqlite" and not str(motor.url.database).endswith("_test"):
    raise RuntimeError("La base de pruebas debe terminar en _test")


@pytest.fixture(autouse=True)
def base_limpia():
    Base.metadata.drop_all(motor)
    Base.metadata.create_all(motor)
    with SesionLocal() as db:
        db.add(Categoria(nombre="Frutas"))
        db.commit()
    intentos.clear()
    yield


@pytest.fixture
def cliente():
    return TestClient(app)


class Ayuda:
    def __init__(self, cliente):
        self.cliente = cliente

    def registro(self, correo, rol, **otros):
        datos = {"nombre": "Persona de prueba", "correo": correo, "clave": "Clave1234", "rol": rol,
                 "telefono": "987654321", "distrito": "Huancayo", "acepta_datos": True} | otros
        return self.cliente.post("/auth/registro", json=datos)

    def entrar(self, correo, clave="Clave1234"):
        r = self.cliente.post("/auth/login", json={"correo": correo, "clave": clave})
        return {"Authorization": f"Bearer {r.json()['token']}"}

    def cuenta(self, correo, rol):
        assert self.registro(correo, rol).status_code == 201
        return self.entrar(correo)

    def admin(self):
        with SesionLocal() as db:
            db.add(Usuario(nombre="Admin", correo="admin@example.com", rol="administrador",
                           clave_hash=cifrar_clave("Clave1234"), telefono="900000000",
                           distrito="Huancayo"))
            db.commit()
        return self.entrar("admin@example.com")

    def alimento(self, **otros):
        vence = hoy() + timedelta(days=3)
        return {"categoria_id": 1, "titulo": "Manzanas rojas", "descripcion": "Manzanas en buen estado",
                "cantidad_total": 8, "unidad": "kg", "fecha_vencimiento": vence.isoformat(),
                "limite_recojo": datetime.combine(vence, time(18)).isoformat(),
                "conservacion": "Lugar fresco", "declara_buen_estado": True,
                "distrito": "Huancayo", "direccion_recojo": "Jr. de prueba 100"} | otros

    def publicar(self, donante, **otros):
        r = self.cliente.post("/publicaciones", json=self.alimento(**otros), headers=donante)
        assert r.status_code == 201, r.text
        return r.json()["id"]


@pytest.fixture
def ayuda(cliente):
    return Ayuda(cliente)
