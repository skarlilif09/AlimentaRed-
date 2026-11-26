"""Pruebas de la API."""
from datetime import timedelta

from app.core.tiempo import hoy


def test_registro_sin_admin_ni_correo_repetido(ayuda):
    assert ayuda.registro("a@example.com", "administrador").status_code == 422
    primera = ayuda.registro("a@example.com", "donante")
    assert primera.status_code == 201
    assert "clave_hash" not in primera.json() and "clave" not in primera.json()
    assert ayuda.registro("A@example.com", "donante").status_code == 409


def test_bloqueo_tras_cinco_intentos(cliente, ayuda):
    ayuda.registro("a@example.com", "donante")
    mala = {"correo": "a@example.com", "clave": "Otra12345"}
    for _ in range(5):
        assert cliente.post("/auth/login", json=mala).status_code == 401
    buena = {"correo": "a@example.com", "clave": "Clave1234"}
    assert cliente.post("/auth/login", json=buena).status_code == 429


def test_crud_de_publicaciones(cliente, ayuda):
    donante = ayuda.cuenta("d@example.com", "donante")
    pid = ayuda.publicar(donante)
    assert cliente.get(f"/publicaciones/{pid}").json()["titulo"] == "Manzanas rojas"
    r = cliente.put(f"/publicaciones/{pid}", json=ayuda.alimento(titulo="Manzanas verdes"), headers=donante)
    assert r.json()["titulo"] == "Manzanas verdes"
    assert cliente.delete(f"/publicaciones/{pid}", headers=donante).status_code == 204
    assert cliente.get(f"/publicaciones/{pid}").status_code == 404


def test_rechaza_vencidos_y_sin_declaracion(cliente, ayuda):
    donante = ayuda.cuenta("d@example.com", "donante")
    ayer = (hoy() - timedelta(days=1)).isoformat()
    for cambios in ({"fecha_vencimiento": ayer}, {"declara_buen_estado": False}):
        r = cliente.post("/publicaciones", json=ayuda.alimento(**cambios), headers=donante)
        assert r.status_code == 400


def test_permisos_por_rol_y_por_dueno(cliente, ayuda):
    donante = ayuda.cuenta("d@example.com", "donante")
    otro = ayuda.cuenta("o@example.com", "donante")
    beneficiario = ayuda.cuenta("b@example.com", "beneficiario")
    pid = ayuda.publicar(donante)
    assert cliente.post("/publicaciones", json=ayuda.alimento(), headers=beneficiario).status_code == 403
    assert cliente.put(f"/publicaciones/{pid}", json=ayuda.alimento(), headers=otro).status_code == 403
    assert cliente.delete(f"/publicaciones/{pid}", headers=otro).status_code == 403
    assert cliente.get("/usuarios", headers=donante).status_code == 403


def test_direccion_oculta_a_visitantes(cliente, ayuda):
    donante = ayuda.cuenta("d@example.com", "donante")
    pid = ayuda.publicar(donante)
    assert cliente.get(f"/publicaciones/{pid}").json()["direccion_recojo"] is None
    assert cliente.get(f"/publicaciones/{pid}", headers=donante).json()["direccion_recojo"]


def test_flujo_completo_de_solicitud(cliente, ayuda):
    donante = ayuda.cuenta("d@example.com", "donante")
    beneficiario = ayuda.cuenta("b@example.com", "beneficiario")
    pid = ayuda.publicar(donante)
    s = cliente.post("/solicitudes", json={"publicacion_id": pid, "cantidad": 8}, headers=beneficiario)
    assert s.status_code == 201 and s.json()["whatsapp"] is None
    sid = s.json()["id"]
    assert cliente.get("/solicitudes/avisos", headers=donante).json()["total"] == 1

    r = cliente.patch(f"/solicitudes/{sid}", json={"estado": "aceptada"}, headers=donante)
    assert r.json()["whatsapp"].startswith("https://wa.me/51")
    assert cliente.get("/solicitudes/avisos", headers=beneficiario).json()["total"] == 1
    assert cliente.get(f"/publicaciones/{pid}", headers=donante).json()["estado"] == "reservada"

    cliente.patch(f"/solicitudes/{sid}", json={"estado": "entregada"}, headers=donante)
    assert cliente.get(f"/publicaciones/{pid}", headers=donante).json()["estado"] == "entregada"
    assert cliente.get("/estadisticas").json()["entregas_completadas"] == 1


def test_no_reparte_mas_de_lo_disponible(cliente, ayuda):
    donante = ayuda.cuenta("d@example.com", "donante")
    b1 = ayuda.cuenta("b1@example.com", "beneficiario")
    b2 = ayuda.cuenta("b2@example.com", "beneficiario")
    pid = ayuda.publicar(donante)
    pedido = {"publicacion_id": pid, "cantidad": 5}
    s1 = cliente.post("/solicitudes", json=pedido, headers=b1).json()["id"]
    assert cliente.post("/solicitudes", json=pedido, headers=b1).status_code == 409  # duplicada
    s2 = cliente.post("/solicitudes", json=pedido, headers=b2).json()["id"]
    assert cliente.patch(f"/solicitudes/{s1}", json={"estado": "aceptada"}, headers=donante).status_code == 200
    assert cliente.patch(f"/solicitudes/{s2}", json={"estado": "aceptada"}, headers=donante).status_code == 409
    cliente.patch(f"/solicitudes/{s1}", json={"estado": "cancelada"}, headers=b1)
    assert cliente.get(f"/publicaciones/{pid}").json()["cantidad_disponible"] == 8


def test_intento_de_inyeccion_sql(cliente, ayuda):
    donante = ayuda.cuenta("d@example.com", "donante")
    ayuda.publicar(donante)
    for texto in ("' OR 1=1 --", "'; DROP TABLE usuarios; --", "%", "_", "[a-z]"):
        r = cliente.get("/publicaciones", params={"buscar": texto})
        assert r.status_code == 200 and r.json()["total"] == 0
    assert cliente.get("/publicaciones", params={"buscar": "manzana"}).json()["total"] == 1


def test_rechaza_etiquetas_html(cliente, ayuda):
    donante = ayuda.cuenta("d@example.com", "donante")
    datos = ayuda.alimento(titulo="<script>alert(1)</script>")
    assert cliente.post("/publicaciones", json=datos, headers=donante).status_code == 422


def test_rechaza_archivos_falsos(cliente, ayuda):
    donante = ayuda.cuenta("d@example.com", "donante")
    pid = ayuda.publicar(donante)
    falso = {"archivo": ("foto.jpg", b"esto no es una imagen", "image/jpeg")}
    assert cliente.post(f"/publicaciones/{pid}/imagen", files=falso, headers=donante).status_code == 400


def test_suspension_de_usuarios(cliente, ayuda):
    donante = ayuda.cuenta("d@example.com", "donante")
    ayuda.publicar(donante)
    admin = ayuda.admin()
    uid = cliente.get("/auth/yo", headers=donante).json()["id"]
    r = cliente.patch(f"/usuarios/{uid}/estado", json={"activo": False}, headers=admin)
    assert r.status_code == 200
    assert cliente.get("/auth/yo", headers=donante).status_code == 403
    assert cliente.get("/publicaciones").json()["total"] == 0
