"""Crea la cuenta de administrador.  Uso:  python -m app.crear_admin"""
from getpass import getpass

from app.core.database import SesionLocal
from app.core.security import cifrar_clave
from app.models.tablas import Rol, Usuario
from app.repositories import usuarios as repo


def main() -> None:
    correo = input("Correo del administrador: ").strip().lower()
    clave = getpass("Contraseña (mínimo 8, con letras y números): ")
    if len(clave) < 8 or len(clave.encode()) > 72 or clave.isalpha() or clave.isdigit():
        raise SystemExit("La contraseña no cumple las condiciones")
    with SesionLocal() as db:
        if repo.por_correo(db, correo):
            raise SystemExit("Ese correo ya existe")
        db.add(Usuario(nombre="Administrador", correo=correo, clave_hash=cifrar_clave(clave),
                       rol=Rol.ADMINISTRADOR, telefono="900000000", distrito="Huancayo"))
        db.commit()
    print("Administrador creado")


if __name__ == "__main__":
    main()
