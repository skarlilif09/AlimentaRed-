"""Carga datos ficticios para la demostración.  Uso:  python -m app.datos_demo

Primero ejecuta database/alimentared.sql en SQL Server.
"""
from datetime import datetime, time, timedelta

from sqlalchemy import func, select

from app.core.config import CARPETA_BACKEND
from app.core.database import SesionLocal
from app.core.security import cifrar_clave
from app.core.tiempo import hoy
from app.models.tablas import Categoria, Rol, Usuario
from app.schemas.datos import PublicacionEntrada
from app.services import publicaciones

CLAVE_DEMO = "Demo1234"

USUARIOS = [
    ("Administrador demo", "admin@example.com", Rol.ADMINISTRADOR, "900000000", "Huancayo"),
    ("Panadería Demo El Tambo", "panaderia@example.com", Rol.DONANTE, "900000001", "El Tambo"),
    ("Frutería Demo Centro", "fruteria@example.com", Rol.DONANTE, "900000002", "Huancayo"),
    ("Comedor Demo Chilca", "comedor@example.com", Rol.BENEFICIARIO, "900000003", "Chilca"),
    ("Familia Demo", "familia@example.com", Rol.BENEFICIARIO, "900000004", "Huancayo"),
    ("Olla Común Demo", "olla@example.com", Rol.BENEFICIARIO, "900000005", "El Tambo"),
]

# donante, categoría, título, descripción, cantidad, unidad, días, conservación, frío, foto
ALIMENTOS = [
    (1, "Abarrotes", "Café en grano sin tostar", "Café verde seco, guardado en bolsas limpias.",
     5, "paquetes", 20, "Lugar seco", False, "cafe.jpg"),
    (1, "Comida preparada", "Hamburguesas con papas", "Preparadas hoy. Consumir el mismo día.",
     10, "raciones", 1, "Mantener refrigerado", True, "hamburguesas.jpg"),
    (1, "Panadería y pasteles", "Panqueques del día", "Panqueques con azúcar en polvo, hechos en la mañana.",
     12, "unidades", 2, "En bolsa cerrada", False, "panqueques.jpg"),
    (2, "Verduras", "Col fresca", "Coles enteras y frescas de la semana.",
     10, "unidades", 4, "Lugar fresco y ventilado", False, "col.jpg"),
    (2, "Frutas", "Limones", "Limones maduros y sin golpes.",
     6, "kg", 7, "Lugar fresco", False, "limones.jpg"),
    (2, "Frutas", "Fresas frescas", "Fresas en buen estado, para consumir pronto.",
     4, "kg", 2, "Mantener refrigerado", True, "fresas.jpg"),
    (2, "Frutas", "Albaricoques maduros", "Fruta madura, en buen estado, para consumir en los próximos días.",
     8, "kg", 3, "Lugar fresco y ventilado", False, "albaricoques.jpg"),
]


def main() -> None:
    with SesionLocal() as db:
        if db.scalar(select(func.count()).select_from(Usuario)):
            raise SystemExit("La base ya tiene usuarios; no se cargó nada")
        if not db.scalar(select(func.count()).select_from(Categoria)):
            raise SystemExit("Faltan las categorías: ejecuta database/alimentared.sql")

        clave = cifrar_clave(CLAVE_DEMO)
        usuarios = [Usuario(nombre=n, correo=c, rol=r, telefono=t, distrito=d, clave_hash=clave)
                    for n, c, r, t, d in USUARIOS]
        db.add_all(usuarios)
        db.commit()

        categorias = {c.nombre: c.id for c in db.scalars(select(Categoria))}
        for (donante, categoria, titulo, descripcion, cantidad, unidad,
             dias, conservacion, frio, foto) in ALIMENTOS:
            usuario = usuarios[donante]
            vence = hoy() + timedelta(days=dias)
            datos = PublicacionEntrada(
                categoria_id=categorias[categoria], titulo=titulo, descripcion=descripcion,
                cantidad_total=cantidad, unidad=unidad, fecha_vencimiento=vence,
                limite_recojo=datetime.combine(vence, time(19, 0)), conservacion=conservacion,
                requiere_refrigeracion=frio, declara_buen_estado=True,
                distrito=usuario.distrito, direccion_recojo="Jr. de ejemplo 215")
            pub = publicaciones.crear(db, usuario, datos)
            publicaciones.guardar_foto(db, usuario, pub.id,
                                       (CARPETA_BACKEND / "demo_fotos" / foto).read_bytes())
    print(f"Datos de demostración cargados. Contraseña de todas las cuentas: {CLAVE_DEMO}")


if __name__ == "__main__":
    main()
