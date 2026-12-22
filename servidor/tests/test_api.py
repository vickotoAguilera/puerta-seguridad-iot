"""Pruebas de la API: sesión, control de acceso, validación TOTP, sincronización y puerta."""
import os
import time
import uuid
from datetime import datetime, timezone

import pyotp
import pytest

os.environ["DATABASE_URL"] = "sqlite:///./prueba_api.db"
os.environ["API_KEY_ADMIN"] = "clave-admin-pruebas"
os.environ["ADMIN_USUARIO"] = "admin"
os.environ["ADMIN_CONTRASENA"] = "Admin-1234"
os.environ["PUERTA_URL"] = ""

from fastapi.testclient import TestClient  # noqa: E402

from app import main  # noqa: E402
from app.seguridad import hash_contrasena, verificar_contrasena  # noqa: E402

CLAVE = {"X-API-Key": "clave-admin-pruebas"}


@pytest.fixture()
def cliente():
    main.Base.metadata.drop_all(main.engine)
    with TestClient(main.app) as c:  # el startup crea tablas y el admin inicial
        yield c


def login(c, usuario="admin", contrasena="Admin-1234"):
    r = c.post("/api/auth/login", json={"usuario": usuario, "contrasena": contrasena})
    assert r.status_code == 200, r.text
    return {"Authorization": f"Bearer {r.json()['token']}"}


def crear_operador(c, usuario="guardia1", rol="operador"):
    r = c.post("/api/operadores", headers=CLAVE,
               json={"usuario": usuario, "nombre": "Guardia", "contrasena": "Guardia-123", "rol": rol})
    assert r.status_code == 200, r.text
    return login(c, usuario, "Guardia-123")


# ---------- Contraseñas ----------

def test_hash_no_guarda_contrasena_en_claro():
    h = hash_contrasena("secreta-123")
    assert "secreta-123" not in h and h.startswith("scrypt$")
    assert verificar_contrasena("secreta-123", h)
    assert not verificar_contrasena("otra-clave", h)


def test_mismo_password_genera_hash_distinto():
    assert hash_contrasena("igual-1234") != hash_contrasena("igual-1234")  # sal aleatoria


# ---------- Login ----------

def test_login_correcto_entrega_token_y_rol(cliente):
    r = cliente.post("/api/auth/login", json={"usuario": "admin", "contrasena": "Admin-1234"})
    assert r.status_code == 200
    assert r.json()["rol"] == "admin" and len(r.json()["token"]) > 30


def test_login_incorrecto_no_revela_si_usuario_existe(cliente):
    a = cliente.post("/api/auth/login", json={"usuario": "admin", "contrasena": "mala-clave"})
    b = cliente.post("/api/auth/login", json={"usuario": "noexiste", "contrasena": "mala-clave"})
    assert a.status_code == b.status_code == 401
    assert a.json() == b.json()


def test_bloqueo_tras_cinco_intentos(cliente):
    for _ in range(5):
        cliente.post("/api/auth/login", json={"usuario": "admin", "contrasena": "mala-clave"})
    r = cliente.post("/api/auth/login", json={"usuario": "admin", "contrasena": "Admin-1234"})
    assert r.status_code == 429


def test_token_solo_se_guarda_como_huella(cliente):
    h = login(cliente)
    token = h["Authorization"][7:]
    with main.Session(main.engine) as db:
        huellas = [s.huella for s in db.query(main.Sesion).all()]
    assert token not in huellas and len(huellas[0]) == 64


def test_logout_invalida_token(cliente):
    h = login(cliente)
    cliente.post("/api/auth/logout", headers=h)
    assert cliente.get("/api/accesos", headers=h).status_code == 401


# ---------- Control de acceso por rol ----------

def test_validar_exige_sesion(cliente):
    assert cliente.post("/api/validar", json={"qr": "x"}).status_code == 401


def test_operador_no_puede_crear_usuarios(cliente):
    h = crear_operador(cliente)
    assert cliente.post("/api/usuarios", headers=h, json={"nombre": "Ana"}).status_code == 403


def test_admin_puede_crear_usuarios(cliente):
    h = login(cliente)
    assert cliente.post("/api/usuarios", headers=h, json={"nombre": "Ana"}).status_code == 200


# ---------- Validación QR TOTP ----------

def test_qr_valido_y_luego_reutilizado(cliente):
    h = crear_operador(cliente)
    u = cliente.post("/api/usuarios", headers=CLAVE, json={"nombre": "Ana"}).json()
    qr = f"ACC1:{u['id']}:{pyotp.TOTP(u['secreto']).now()}"
    primero = cliente.post("/api/validar", headers=h, json={"qr": qr}).json()
    segundo = cliente.post("/api/validar", headers=h, json={"qr": qr}).json()
    assert primero["permitido"] is True
    assert segundo == {"permitido": False, "nombre": "Ana", "motivo": "Código ya utilizado"}


def test_qr_con_codigo_incorrecto(cliente):
    h = crear_operador(cliente)
    u = cliente.post("/api/usuarios", headers=CLAVE, json={"nombre": "Ana"}).json()
    r = cliente.post("/api/validar", headers=h, json={"qr": f"ACC1:{u['id']}:000000"}).json()
    assert r["permitido"] is False


def test_qr_mal_formado(cliente):
    h = crear_operador(cliente)
    r = cliente.post("/api/validar", headers=h, json={"qr": "texto-cualquiera"}).json()
    assert r == {"permitido": False, "nombre": None, "motivo": "QR no válido"}


def test_cada_validacion_queda_en_historial(cliente):
    h = crear_operador(cliente)
    cliente.post("/api/validar", headers=h, json={"qr": "malo"})
    filas = cliente.get("/api/accesos", headers=h).json()
    assert filas[0]["permitido"] is False and filas[0]["motivo"] == "QR no válido"


# ---------- Sincronización offline ----------

def evento(uid=None):
    return {"uuid": uid or str(uuid.uuid4()), "tipo": "intento_sin_conexion", "metodo": "qr",
            "detalle": "QR de usuario 7", "fecha": datetime.now(timezone.utc).isoformat()}


def test_lote_es_idempotente(cliente):
    h = crear_operador(cliente)
    lote = {"eventos": [evento(), evento()]}
    assert cliente.post("/api/eventos/lote", headers=h, json=lote).json() == {"recibidos": 2, "duplicados": 0}
    assert cliente.post("/api/eventos/lote", headers=h, json=lote).json() == {"recibidos": 0, "duplicados": 2}


def test_lote_rechaza_tipo_desconocido(cliente):
    h = crear_operador(cliente)
    malo = evento() | {"tipo": "borrar_todo"}
    assert cliente.post("/api/eventos/lote", headers=h, json={"eventos": [malo]}).status_code == 422


# ---------- Nodo puerta ----------

def test_puerta_reintenta_y_envia_token(cliente, monkeypatch):
    llamadas = []

    class Resp:
        status_code = 200
        def json(self):
            return {"estado": "abierta"}

    def falso_get(url, headers, timeout):
        llamadas.append(headers["X-Puerta-Token"])
        if len(llamadas) < 3:
            raise main.httpx.ConnectError("sin red")
        return Resp()

    monkeypatch.setattr(main, "PUERTA_URL", "http://puerta")
    monkeypatch.setattr(main, "PUERTA_TOKEN", "tok-puerta")
    monkeypatch.setattr(main, "REINTENTOS_PUERTA", (0, 0, 0))
    monkeypatch.setattr(main.httpx, "get", falso_get)
    assert main.llamar_puerta("abrir") == {"estado": "abierta"}
    assert llamadas == ["tok-puerta"] * 3


def test_puerta_offline_devuelve_503(cliente, monkeypatch):
    monkeypatch.setattr(main, "PUERTA_URL", "http://puerta")
    monkeypatch.setattr(main, "REINTENTOS_PUERTA", (0, 0, 0))
    monkeypatch.setattr(main.httpx, "get", lambda *a, **k: (_ for _ in ()).throw(main.httpx.ConnectError("x")))
    h = login(cliente)
    assert cliente.get("/api/puerta/abrir", headers=h).status_code == 503


def test_control_manual_de_puerta_solo_admin(cliente):
    h = crear_operador(cliente)
    assert cliente.get("/api/puerta/abrir", headers=h).status_code == 403


# ---------- Biometría facial (multi-persona y atomicidad) ----------

def _vec(indice: int, ruido: float = 0.0) -> list[float]:
    v = [0.0] * main.DIM_VECTOR
    v[indice] = 1.0
    if ruido:
        v[(indice + 1) % main.DIM_VECTOR] = ruido
    return v


def test_enrolar_y_validar_multiples_personas(cliente):
    admin = login(cliente)
    guardia = crear_operador(cliente)
    u1 = cliente.post("/api/usuarios/con-rostro", headers=admin, json={
        "nombre": "Victor", "consentimiento": True, "vectores": [_vec(0, 0.01), _vec(0, 0.02), _vec(0, 0.03)]
    })
    u2 = cliente.post("/api/usuarios/con-rostro", headers=admin, json={
        "nombre": "Brayan", "consentimiento": True, "vectores": [_vec(10, 0.01), _vec(10, 0.02), _vec(10, 0.03)]
    })
    assert u1.status_code == 200 and u2.status_code == 200
    assert u1.json()["id"] != u2.json()["id"]

    r1 = cliente.post("/api/validar-rostro", headers=guardia, json={"vector": _vec(0)}).json()
    r2 = cliente.post("/api/validar-rostro", headers=guardia, json={"vector": _vec(10)}).json()
    desconocido = cliente.post("/api/validar-rostro", headers=guardia, json={"vector": _vec(50)}).json()
    ambiguo_v = [0.0] * main.DIM_VECTOR
    ambiguo_v[0] = 0.707
    ambiguo_v[10] = 0.707
    ambiguo = cliente.post("/api/validar-rostro", headers=guardia, json={"vector": ambiguo_v}).json()

    assert r1["permitido"] is True and r1["nombre"] == "Victor"
    assert r2["permitido"] is True and r2["nombre"] == "Brayan"
    assert desconocido["permitido"] is False and "no reconocido" in desconocido["motivo"].lower()
    assert ambiguo["permitido"] is False and "ambiguo" in ambiguo["motivo"].lower()


def test_enrolar_atomico_no_crea_usuario_huerfano(cliente):
    admin = login(cliente)
    sin_consent = cliente.post("/api/usuarios/con-rostro", headers=admin, json={
        "nombre": "SinConsent", "consentimiento": False, "vectores": [_vec(0), _vec(0), _vec(0)]
    })
    assert sin_consent.status_code == 422
    mezclados = cliente.post("/api/usuarios/con-rostro", headers=admin, json={
        "nombre": "Mezclados", "consentimiento": True, "vectores": [_vec(0), _vec(0), _vec(10), _vec(10), _vec(10)]
    })
    assert mezclados.status_code == 422
    usuarios = cliente.get("/api/usuarios", headers=admin).json()
    assert usuarios == []


def test_listar_usuarios_y_borrar_rostro(cliente):
    admin = login(cliente)
    guardia = crear_operador(cliente)
    u1 = cliente.post("/api/usuarios/con-rostro", headers=admin, json={
        "nombre": "Ana", "consentimiento": True, "vectores": [_vec(2), _vec(2), _vec(2)]
    }).json()
    cliente.post("/api/usuarios/con-rostro", headers=admin, json={
        "nombre": "Luis", "consentimiento": True, "vectores": [_vec(20), _vec(20), _vec(20)]
    })
    assert cliente.get("/api/usuarios", headers=guardia).status_code == 403
    lista = cliente.get("/api/usuarios", headers=admin).json()
    assert len(lista) == 2 and all("secreto" not in u for u in lista)
    assert lista[0]["rostros"] == 3 and lista[1]["rostros"] == 3

    borrado = cliente.delete(f"/api/rostros/{u1['id']}", headers=admin).json()
    assert borrado == {"ok": True, "eliminados": 3}
    assert cliente.post("/api/validar-rostro", headers=guardia, json={"vector": _vec(2)}).json()["permitido"] is False
    assert cliente.post("/api/validar-rostro", headers=guardia, json={"vector": _vec(20)}).json()["nombre"] == "Luis"


def test_accesos_incluye_nombre_de_persona(cliente):
    admin = login(cliente)
    guardia = crear_operador(cliente)
    cliente.post("/api/usuarios/con-rostro", headers=admin, json={
        "nombre": "Profe", "consentimiento": True, "vectores": [_vec(5), _vec(5), _vec(5)]
    })
    cliente.post("/api/validar-rostro", headers=guardia, json={"vector": _vec(5)})
    cliente.post("/api/validar-rostro", headers=guardia, json={"vector": _vec(99)})
    filas = cliente.get("/api/accesos", headers=guardia).json()
    assert filas[0]["nombre"] is None and filas[0]["permitido"] is False
    assert filas[1]["nombre"] == "Profe" and filas[1]["permitido"] is True


def test_eliminar_usuario_conserva_historial_y_borra_rostro(cliente):
    admin = login(cliente)
    guardia = crear_operador(cliente)
    u = cliente.post("/api/usuarios/con-rostro", headers=admin, json={
        "nombre": "Temporal", "consentimiento": True, "vectores": [_vec(7), _vec(7), _vec(7)]
    }).json()
    assert cliente.post("/api/validar-rostro", headers=guardia, json={"vector": _vec(7)}).json()["permitido"] is True
    assert cliente.delete(f"/api/usuarios/{u['id']}", headers=guardia).status_code == 403

    r = cliente.delete(f"/api/usuarios/{u['id']}", headers=admin)
    assert r.status_code == 200
    assert r.json() == {"ok": True, "id": u["id"], "nombre": "Temporal", "rostros_eliminados": 3}
    assert cliente.get("/api/usuarios", headers=admin).json() == []
    assert cliente.post("/api/validar-rostro", headers=guardia, json={"vector": _vec(7)}).json()["permitido"] is False

    accesos = cliente.get("/api/accesos", headers=guardia).json()
    assert len(accesos) == 2
    assert accesos[1]["permitido"] is True and accesos[1]["usuario_id"] is None and accesos[1]["nombre"] is None
    assert cliente.delete(f"/api/usuarios/{u['id']}", headers=admin).status_code == 404
