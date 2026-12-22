"""API de validación de acceso (QR dinámico TOTP + rostro). Control de Acceso IoT."""
import json
import math
import os
import secrets
import time
from datetime import datetime, timedelta, timezone

import httpx
import pyotp
from fastapi import BackgroundTasks, Depends, FastAPI, Header, HTTPException
from fastapi.responses import HTMLResponse
from pydantic import BaseModel, Field
from sqlalchemy import DateTime, ForeignKey, Integer, String, Boolean, create_engine, select
from sqlalchemy.orm import DeclarativeBase, Mapped, Session, mapped_column

from .seguridad import hash_contrasena, huella_token, nuevo_token, verificar_contrasena

DATABASE_URL = os.environ["DATABASE_URL"]
API_KEY_ADMIN = os.environ["API_KEY_ADMIN"]          # solo para scripts de administración
PUERTA_URL = os.environ.get("PUERTA_URL", "")        # ej: http://192.168.1.50 (nodo puerta)
PUERTA_TOKEN = os.environ.get("PUERTA_TOKEN", "")    # secreto compartido con el ESP32
ADMIN_USUARIO = os.environ.get("ADMIN_USUARIO", "")  # operador admin inicial (si no hay ninguno)
ADMIN_CONTRASENA = os.environ.get("ADMIN_CONTRASENA", "")

DURACION_SESION = timedelta(hours=8)
MAX_INTENTOS = 5
BLOQUEO = timedelta(minutes=5)
REINTENTOS_PUERTA = (0.5, 1.0, 2.0)  # espera entre intentos al nodo puerta (backoff)

engine = create_engine(DATABASE_URL, pool_pre_ping=True)


def ahora() -> datetime:
    return datetime.now(timezone.utc)


def utc(d: datetime) -> datetime:
    """SQLite devuelve fechas sin zona; se asumen UTC."""
    return d if d.tzinfo else d.replace(tzinfo=timezone.utc)


class Base(DeclarativeBase):
    pass


class Usuario(Base):
    __tablename__ = "usuarios"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    nombre: Mapped[str] = mapped_column(String(120))
    secreto: Mapped[str] = mapped_column(String(64))
    activo: Mapped[bool] = mapped_column(Boolean, default=True)
    ultimo_paso: Mapped[int] = mapped_column(Integer, default=0)  # anti-replay


class Acceso(Base):
    __tablename__ = "accesos"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    usuario_id: Mapped[int | None] = mapped_column(ForeignKey("usuarios.id", ondelete="SET NULL"), nullable=True)
    permitido: Mapped[bool] = mapped_column(Boolean)
    motivo: Mapped[str] = mapped_column(String(80))
    fecha: Mapped[datetime] = mapped_column(DateTime(timezone=True))


class Rostro(Base):
    """Solo vectores (128 números); nunca se guarda la foto."""
    __tablename__ = "rostros"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    usuario_id: Mapped[int] = mapped_column(ForeignKey("usuarios.id", ondelete="CASCADE"))
    vector: Mapped[str] = mapped_column(String)  # JSON normalizado (norma L2 = 1)
    consentimiento: Mapped[datetime] = mapped_column(DateTime(timezone=True))


class Operador(Base):
    """Persona que inicia sesión en la App Escáner (guardia o administrador)."""
    __tablename__ = "operadores"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    usuario: Mapped[str] = mapped_column(String(40), unique=True)
    nombre: Mapped[str] = mapped_column(String(120))
    hash_contrasena: Mapped[str] = mapped_column(String(200))
    rol: Mapped[str] = mapped_column(String(10))  # "operador" | "admin"
    activo: Mapped[bool] = mapped_column(Boolean, default=True)
    intentos_fallidos: Mapped[int] = mapped_column(Integer, default=0)
    bloqueado_hasta: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)


class Sesion(Base):
    __tablename__ = "sesiones"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    operador_id: Mapped[int] = mapped_column(ForeignKey("operadores.id", ondelete="CASCADE"))
    huella: Mapped[str] = mapped_column(String(64), unique=True)  # SHA-256 del token
    expira: Mapped[datetime] = mapped_column(DateTime(timezone=True))


class EventoDispositivo(Base):
    """Eventos que la App Escáner guardó sin conexión y sincroniza al volver la red."""
    __tablename__ = "eventos_dispositivo"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    uuid: Mapped[str] = mapped_column(String(36), unique=True)  # evita duplicados al reintentar
    operador_id: Mapped[int] = mapped_column(ForeignKey("operadores.id"))
    tipo: Mapped[str] = mapped_column(String(30))
    metodo: Mapped[str] = mapped_column(String(10))
    detalle: Mapped[str] = mapped_column(String(120))
    fecha_dispositivo: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    fecha_recepcion: Mapped[datetime] = mapped_column(DateTime(timezone=True))


def get_db():
    with Session(engine) as db:
        yield db


def exigir(clave_esperada: str):
    def _check(x_api_key: str = Header(default="")):
        if not secrets.compare_digest(x_api_key, clave_esperada):
            raise HTTPException(401, "No autorizado")
    return _check


def operador_actual(authorization: str = Header(default=""), db: Session = Depends(get_db)) -> Operador:
    if not authorization.startswith("Bearer "):
        raise HTTPException(401, "Sesión requerida")
    sesion = db.scalar(select(Sesion).where(Sesion.huella == huella_token(authorization[7:])))
    if sesion is None or utc(sesion.expira) <= ahora():
        raise HTTPException(401, "Sesión vencida, inicia sesión de nuevo")
    op = db.get(Operador, sesion.operador_id)
    if op is None or not op.activo:
        raise HTTPException(401, "Operador deshabilitado")
    return op


def solo_admin(op: Operador = Depends(operador_actual)) -> Operador:
    if op.rol != "admin":
        raise HTTPException(403, "Requiere rol administrador")
    return op


def admin_o_clave(authorization: str = Header(default=""), x_api_key: str = Header(default=""),
                  db: Session = Depends(get_db)):
    """Administración: sesión con rol admin o la API key de scripts."""
    if x_api_key and secrets.compare_digest(x_api_key, API_KEY_ADMIN):
        return
    solo_admin(operador_actual(authorization, db))


app = FastAPI(title="Control de Acceso IoT", version="2.0.0")


def crear_admin_inicial():
    if not (ADMIN_USUARIO and ADMIN_CONTRASENA):
        return
    with Session(engine) as db:
        if db.scalar(select(Operador).limit(1)) is None:
            db.add(Operador(usuario=ADMIN_USUARIO, nombre="Administrador",
                            hash_contrasena=hash_contrasena(ADMIN_CONTRASENA), rol="admin"))
            db.commit()


@app.on_event("startup")
def iniciar():
    for _ in range(30):  # espera a que Postgres esté listo
        try:
            Base.metadata.create_all(engine)
            break
        except Exception:
            time.sleep(1)
    else:
        Base.metadata.create_all(engine)
    crear_admin_inicial()


# ---------- Sesión de operadores ----------

class LoginIn(BaseModel):
    usuario: str = Field(min_length=3, max_length=40)
    contrasena: str = Field(min_length=8, max_length=128)


class LoginOut(BaseModel):
    token: str
    expira: datetime
    nombre: str
    rol: str


@app.post("/api/auth/login", response_model=LoginOut)
def login(datos: LoginIn, db: Session = Depends(get_db)):
    op = db.scalar(select(Operador).where(Operador.usuario == datos.usuario))
    if op and op.bloqueado_hasta and utc(op.bloqueado_hasta) > ahora():
        raise HTTPException(429, "Demasiados intentos, espera unos minutos")
    if op is None or not op.activo or not verificar_contrasena(datos.contrasena, op.hash_contrasena):
        if op is not None:
            op.intentos_fallidos += 1
            if op.intentos_fallidos >= MAX_INTENTOS:
                op.bloqueado_hasta = ahora() + BLOQUEO
                op.intentos_fallidos = 0
            db.commit()
        raise HTTPException(401, "Usuario o contraseña incorrectos")  # mismo mensaje: no revela si existe

    op.intentos_fallidos = 0
    op.bloqueado_hasta = None
    token = nuevo_token()
    expira = ahora() + DURACION_SESION
    db.add(Sesion(operador_id=op.id, huella=huella_token(token), expira=expira))
    db.commit()
    return LoginOut(token=token, expira=expira, nombre=op.nombre, rol=op.rol)


@app.post("/api/auth/logout")
def logout(authorization: str = Header(default=""), db: Session = Depends(get_db)):
    if authorization.startswith("Bearer "):
        db.query(Sesion).filter(Sesion.huella == huella_token(authorization[7:])).delete()
        db.commit()
    return {"ok": True}


class OperadorIn(BaseModel):
    usuario: str = Field(min_length=3, max_length=40, pattern=r"^[a-zA-Z0-9._-]+$")
    nombre: str = Field(min_length=2, max_length=120)
    contrasena: str = Field(min_length=8, max_length=128)
    rol: str = Field(pattern=r"^(operador|admin)$")


@app.post("/api/operadores", dependencies=[Depends(admin_o_clave)])
def crear_operador(datos: OperadorIn, db: Session = Depends(get_db)):
    if db.scalar(select(Operador).where(Operador.usuario == datos.usuario)):
        raise HTTPException(409, "El usuario ya existe")
    op = Operador(usuario=datos.usuario, nombre=datos.nombre,
                  hash_contrasena=hash_contrasena(datos.contrasena), rol=datos.rol)
    db.add(op)
    db.commit()
    return {"id": op.id, "usuario": op.usuario, "rol": op.rol}


# ---------- Nodo puerta (ESP32) ----------

def llamar_puerta(ruta: str) -> dict | None:
    """Envía la orden al ESP32 con token y reintentos; None si no responde."""
    if not PUERTA_URL:
        return None
    for espera in (0, *REINTENTOS_PUERTA):
        time.sleep(espera)
        try:
            r = httpx.get(f"{PUERTA_URL}/{ruta}", headers={"X-Puerta-Token": PUERTA_TOKEN}, timeout=3)
            if r.status_code == 200:
                return r.json()
            if r.status_code in (401, 403):
                return None  # token incorrecto: reintentar no sirve
        except (httpx.HTTPError, ValueError):
            pass
    return None


def abrir_puerta(ruta: str):
    llamar_puerta(ruta)  # en segundo plano: el acceso ya quedó registrado


@app.get("/api/puerta/{accion}")
def puerta_manual(accion: str, op: Operador = Depends(solo_admin)):
    """Control manual desde la app (admin): abrir, denegar o consultar estado."""
    if accion not in ("abrir", "denegar", "estado"):
        raise HTTPException(404, "Acción no existe")
    respuesta = llamar_puerta(accion)
    if respuesta is None:
        raise HTTPException(503, "La puerta no responde")
    return respuesta


@app.get("/salud")
def salud():
    return {"ok": True}


@app.get("/panel", response_class=HTMLResponse)
def panel_guardia():
    """Panel web en tiempo real para el guardia: historial de accesos y control de puerta."""
    return """<!doctype html>
<html lang="es">
<head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Panel del Guardia — Control de Acceso IoT</title>
<style>
  :root{--bg:#0B1020;--card:#151C33;--pri:#4F8CFF;--ok:#22C55E;--bad:#EF4444;--mut:#9AA5C4}
  *{box-sizing:border-box} body{margin:0;background:var(--bg);color:#fff;font:15px/1.5 system-ui,Segoe UI,sans-serif}
  .wrap{max-width:960px;margin:24px auto;padding:0 16px}
  .top{display:flex;flex-wrap:wrap;gap:12px;align-items:center;justify-content:space-between;margin-bottom:18px}
  .card{background:var(--card);border:1px solid #243055;border-radius:12px;padding:16px;margin-bottom:16px}
  h1{margin:0;font-size:20px} .mut{color:var(--mut);font-size:13px}
  input,button{font:inherit;border-radius:8px;border:1px solid #2d3b66;padding:9px 12px}
  input{background:#0e152b;color:#fff;width:100%;margin-bottom:10px}
  button{background:var(--pri);color:#fff;border:none;cursor:pointer;font-weight:600}
  button.ok{background:var(--ok)} button.bad{background:var(--bad)} button.sec{background:#253156}
  .row{display:flex;flex-wrap:wrap;gap:10px;align-items:center}
  table{width:100%;border-collapse:collapse;font-size:14px}
  th,td{padding:10px 8px;border-bottom:1px solid #243055;text-align:left}
  th{color:var(--mut);font-weight:600}
  .pill{display:inline-block;padding:3px 10px;border-radius:999px;font-size:12px;font-weight:700}
  .pill.ok{background:rgba(34,197,94,.18);color:var(--ok)} .pill.bad{background:rgba(239,68,68,.18);color:var(--bad)}
  #estadoPuerta{margin-left:auto;font-weight:600}
</style>
</head>
<body>
<div class="wrap">
  <div class="top">
    <div><h1>Panel del Guardia — Control de Acceso IoT</h1><div class="mut" id="salud">Verificando servidor…</div></div>
    <button class="sec" id="btnSalir" style="display:none" onclick="salir()">Cerrar sesión</button>
  </div>

  <div class="card" id="loginCard">
    <h2 style="margin-top:0;font-size:17px">Ingreso de operador</h2>
    <input id="usr" placeholder="Usuario (ej. guardia)" autocomplete="username">
    <input id="pwd" type="password" placeholder="Contraseña" autocomplete="current-password">
    <button onclick="login()">Ingresar al panel</button>
    <div id="errLogin" class="mut" style="color:var(--bad);margin-top:8px"></div>
  </div>

  <div id="panel" style="display:none">
    <div class="card row">
      <button class="ok" onclick="puerta('abrir')">Abrir puerta</button>
      <button class="bad" onclick="puerta('denegar')">Denegar</button>
      <button class="sec" onclick="puerta('estado')">Consultar ESP32</button>
      <span id="estadoPuerta" class="mut">Puerta: sin consultar</span>
    </div>
    <div class="card">
      <div class="row" style="justify-content:space-between;margin-bottom:8px">
        <strong>Últimos intentos de acceso (actualización automática cada 3 s)</strong>
        <button class="sec" onclick="cargarAccesos()">Actualizar</button>
      </div>
      <table>
        <thead><tr><th>Estado</th><th>Persona</th><th>Motivo</th><th>Fecha (UTC)</th></tr></thead>
        <tbody id="tbody"></tbody>
      </table>
    </div>
  </div>
</div>
<script>
const K='guardia_token';
let timer=null;
async function checkSalud(){
  try{const r=await fetch('/salud');const d=await r.json();
    document.getElementById('salud').textContent=d.ok?'Servidor y PostgreSQL en línea':'Servidor con alertas';
  }catch{document.getElementById('salud').textContent='Sin conexión al servidor';}
}
function mostrar(ok){
  document.getElementById('loginCard').style.display=ok?'none':'block';
  document.getElementById('panel').style.display=ok?'block':'none';
  document.getElementById('btnSalir').style.display=ok?'inline-block':'none';
  if(ok){cargarAccesos();if(!timer)timer=setInterval(cargarAccesos,3000);}
  else if(timer){clearInterval(timer);timer=null;}
}
async function login(){
  document.getElementById('errLogin').textContent='';
  const usuario=document.getElementById('usr').value.trim(), contrasena=document.getElementById('pwd').value;
  const r=await fetch('/api/auth/login',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({usuario,contrasena})});
  const d=await r.json().catch(()=>({}));
  if(!r.ok){document.getElementById('errLogin').textContent=d.detail||'Error al ingresar';return;}
  sessionStorage.setItem(K,d.token); mostrar(true);
}
async function salir(){
  const t=sessionStorage.getItem(K); sessionStorage.removeItem(K);
  if(t) fetch('/api/auth/logout',{method:'POST',headers:{Authorization:'Bearer '+t}}).catch(()=>{});
  mostrar(false);
}
function esc(s){return String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));}
async function cargarAccesos(){
  const t=sessionStorage.getItem(K); if(!t)return;
  const r=await fetch('/api/accesos?limite=30',{headers:{Authorization:'Bearer '+t}});
  if(r.status===401){salir();return;}
  const list=await r.json();
  document.getElementById('tbody').innerHTML=list.map(x=>`<tr>
    <td><span class="pill ${x.permitido?'ok':'bad'}">${x.permitido?'APROBADO':'DENEGADO'}</span></td>
    <td>${esc(x.nombre||(x.usuario_id!=null?'Usuario '+x.usuario_id:'-'))}</td><td>${esc(x.motivo)}</td><td>${new Date(x.fecha).toLocaleString()}</td>
  </tr>`).join('')||'<tr><td colspan="4" class="mut">Sin registros todavía</td></tr>';
}
async function puerta(acc){
  const t=sessionStorage.getItem(K); const el=document.getElementById('estadoPuerta');
  el.textContent='Consultando ESP32…';
  const r=await fetch('/api/puerta/'+acc,{headers:{Authorization:'Bearer '+t}});
  const d=await r.json().catch(()=>({}));
  el.textContent=r.ok?('Puerta: '+(d.estado||'ok')+' (WiFi: '+(d.wifi?'sí':'no')+')'):('Aviso: '+(d.detail||'no responde'));
}
checkSalud(); setInterval(checkSalud,10000); mostrar(!!sessionStorage.getItem(K));
</script>
</body>
</html>"""


# ---------- Validación de acceso ----------

class ValidarIn(BaseModel):
    qr: str = Field(max_length=100)


class ValidarOut(BaseModel):
    permitido: bool
    nombre: str | None = None
    motivo: str


class UsuarioIn(BaseModel):
    nombre: str = Field(min_length=2, max_length=120)


@app.post("/api/validar", response_model=ValidarOut, dependencies=[Depends(operador_actual)])
def validar(datos: ValidarIn, fondo: BackgroundTasks, db: Session = Depends(get_db)):
    """Formato del QR: ACC1:<id_usuario>:<codigo_6_digitos>"""
    def registrar(uid, ok, motivo):
        db.add(Acceso(usuario_id=uid, permitido=ok, motivo=motivo, fecha=ahora()))
        db.commit()
        fondo.add_task(abrir_puerta, "abrir" if ok else "denegar")

    partes = datos.qr.split(":")
    if len(partes) != 3 or partes[0] != "ACC1" or not partes[1].isdigit():
        registrar(None, False, "QR no válido")
        return ValidarOut(permitido=False, motivo="QR no válido")

    usuario = db.get(Usuario, int(partes[1]))
    if usuario is None or not usuario.activo:
        registrar(None, False, "Usuario no autorizado")
        return ValidarOut(permitido=False, motivo="Usuario no autorizado")

    totp = pyotp.TOTP(usuario.secreto)
    paso_actual = int(time.time() // 30)
    paso_valido = next((p for p in (paso_actual, paso_actual - 1)
                        if secrets.compare_digest(totp.at(p * 30), partes[2])), None)
    if paso_valido is None:
        registrar(usuario.id, False, "Código vencido o incorrecto")
        return ValidarOut(permitido=False, nombre=usuario.nombre, motivo="Código vencido o incorrecto")
    if paso_valido <= usuario.ultimo_paso:
        registrar(usuario.id, False, "Código ya utilizado")
        return ValidarOut(permitido=False, nombre=usuario.nombre, motivo="Código ya utilizado")

    usuario.ultimo_paso = paso_valido
    registrar(usuario.id, True, "Acceso concedido")
    return ValidarOut(permitido=True, nombre=usuario.nombre, motivo="Acceso concedido")


DIM_VECTOR = 128
UMBRAL_ROSTRO = float(os.environ.get("UMBRAL_ROSTRO", "0.70"))  # similitud coseno mínima
MARGEN_ROSTRO = float(os.environ.get("MARGEN_ROSTRO", "0.05"))  # el mejor debe superar al segundo usuario por este margen
UMBRAL_CONSISTENCIA = 0.50  # similitud mínima de cada muestra respecto al centroide en enrolamiento


def normalizar(v: list[float]) -> list[float]:
    n = math.sqrt(sum(x * x for x in v))
    if n == 0:
        raise HTTPException(422, "Vector inválido")
    return [x / n for x in v]


def preparar_vectores_enrolamiento(vectores: list[list[float]]) -> list[list[float]]:
    """Normaliza los vectores y comprueba por pares que pertenezcan a una misma persona."""
    if any(len(v) != DIM_VECTOR for v in vectores):
        raise HTTPException(422, "Dimensión de vector incorrecta")
    normalizados = [normalizar(v) for v in vectores]
    for i in range(len(normalizados)):
        for j in range(i + 1, len(normalizados)):
            sim = sum(a * b for a, b in zip(normalizados[i], normalizados[j]))
            if sim < UMBRAL_CONSISTENCIA:
                raise HTTPException(422, "Se detectaron rostros distintos durante la captura. Intenta de nuevo con una sola persona")
    return normalizados


class VectorIn(BaseModel):
    vector: list[float] = Field(min_length=DIM_VECTOR, max_length=DIM_VECTOR)


class EnrolarIn(BaseModel):
    usuario_id: int
    consentimiento: bool
    vectores: list[list[float]] = Field(min_length=3, max_length=10)


class UsuarioConRostroIn(BaseModel):
    nombre: str = Field(min_length=2, max_length=120)
    consentimiento: bool
    vectores: list[list[float]] = Field(min_length=3, max_length=10)


@app.post("/api/rostros/enrolar", dependencies=[Depends(admin_o_clave)])
def enrolar_rostro(datos: EnrolarIn, db: Session = Depends(get_db)):
    if not datos.consentimiento:
        raise HTTPException(422, "Falta el consentimiento de la persona")
    if db.get(Usuario, datos.usuario_id) is None:
        raise HTTPException(404, "Usuario no existe")
    normalizados = preparar_vectores_enrolamiento(datos.vectores)
    momento = ahora()
    for v in normalizados:
        db.add(Rostro(usuario_id=datos.usuario_id, vector=json.dumps(v), consentimiento=momento))
    db.commit()
    return {"ok": True, "guardados": len(normalizados)}


@app.post("/api/usuarios/con-rostro", dependencies=[Depends(admin_o_clave)])
def crear_usuario_con_rostro(datos: UsuarioConRostroIn, db: Session = Depends(get_db)):
    """Crea el usuario y guarda sus vectores en una sola transacción (sin usuarios huérfanos)."""
    if not datos.consentimiento:
        raise HTTPException(422, "Falta el consentimiento de la persona")
    normalizados = preparar_vectores_enrolamiento(datos.vectores)
    secreto = pyotp.random_base32()
    u = Usuario(nombre=datos.nombre.strip(), secreto=secreto)
    db.add(u)
    db.flush()  # asigna u.id dentro de la misma transacción
    momento = ahora()
    for v in normalizados:
        db.add(Rostro(usuario_id=u.id, vector=json.dumps(v), consentimiento=momento))
    db.commit()
    return {"id": u.id, "nombre": u.nombre, "secreto": secreto, "guardados": len(normalizados)}


@app.delete("/api/rostros/{usuario_id}", dependencies=[Depends(admin_o_clave)])
def borrar_rostro(usuario_id: int, db: Session = Depends(get_db)):
    """Derecho de supresión: elimina todos los vectores de la persona."""
    n = db.query(Rostro).filter(Rostro.usuario_id == usuario_id).delete()
    db.commit()
    return {"ok": True, "eliminados": n}


@app.post("/api/validar-rostro", response_model=ValidarOut, dependencies=[Depends(operador_actual)])
def validar_rostro(datos: VectorIn, fondo: BackgroundTasks, db: Session = Depends(get_db)):
    def registrar(uid, ok, motivo):
        db.add(Acceso(usuario_id=uid, permitido=ok, motivo=motivo, fecha=ahora()))
        db.commit()
        fondo.add_task(abrir_puerta, "abrir" if ok else "denegar")

    consulta = normalizar(datos.vector)
    mejor_por_usuario: dict[int, float] = {}
    for r in db.scalars(select(Rostro)).all():
        sim = sum(a * b for a, b in zip(consulta, json.loads(r.vector)))
        if sim > mejor_por_usuario.get(r.usuario_id, -1.0):
            mejor_por_usuario[r.usuario_id] = sim

    ranking = sorted(mejor_por_usuario.items(), key=lambda kv: kv[1], reverse=True)
    if not ranking or ranking[0][1] < UMBRAL_ROSTRO:
        registrar(None, False, "Rostro no reconocido")
        return ValidarOut(permitido=False, motivo="Rostro no reconocido")
    if len(ranking) > 1 and ranking[0][1] - ranking[1][1] < MARGEN_ROSTRO:
        registrar(None, False, "Rostro ambiguo")
        return ValidarOut(permitido=False, motivo="Rostro ambiguo, intenta de nuevo")

    usuario = db.get(Usuario, ranking[0][0])
    if usuario is None or not usuario.activo:
        registrar(None, False, "Usuario no autorizado")
        return ValidarOut(permitido=False, motivo="Usuario no autorizado")
    registrar(usuario.id, True, "Acceso concedido (rostro)")
    return ValidarOut(permitido=True, nombre=usuario.nombre, motivo="Acceso concedido")


@app.get("/api/usuarios", dependencies=[Depends(admin_o_clave)])
def listar_usuarios(db: Session = Depends(get_db)):
    """Lista las personas registradas y cuántos vectores faciales tiene cada una (sin secretos)."""
    from sqlalchemy import func
    filas = db.execute(
        select(Usuario.id, Usuario.nombre, Usuario.activo, func.count(Rostro.id))
        .outerjoin(Rostro, Rostro.usuario_id == Usuario.id)
        .group_by(Usuario.id, Usuario.nombre, Usuario.activo)
        .order_by(Usuario.id.asc())
    ).all()
    return [{"id": uid, "nombre": nombre, "activo": activo, "rostros": count} for uid, nombre, activo, count in filas]


@app.post("/api/usuarios", dependencies=[Depends(admin_o_clave)])
def crear_usuario(datos: UsuarioIn, db: Session = Depends(get_db)):
    """Devuelve el secreto UNA vez, para cargarlo en la App Usuario."""
    secreto = pyotp.random_base32()
    u = Usuario(nombre=datos.nombre, secreto=secreto)
    db.add(u)
    db.commit()
    return {"id": u.id, "nombre": u.nombre, "secreto": secreto}


@app.delete("/api/usuarios/{usuario_id}", dependencies=[Depends(admin_o_clave)])
def eliminar_usuario(usuario_id: int, db: Session = Depends(get_db)):
    """Elimina la persona y sus vectores faciales, conservando el historial de accesos."""
    u = db.get(Usuario, usuario_id)
    if u is None:
        raise HTTPException(404, "Usuario no existe")
    nombre = u.nombre
    db.query(Acceso).filter(Acceso.usuario_id == usuario_id).update({Acceso.usuario_id: None})
    rostros_eliminados = db.query(Rostro).filter(Rostro.usuario_id == usuario_id).delete()
    db.delete(u)
    db.commit()
    return {"ok": True, "id": usuario_id, "nombre": nombre, "rostros_eliminados": rostros_eliminados}


# ---------- Historial y sincronización ----------

@app.get("/api/accesos", dependencies=[Depends(operador_actual)])
def listar_accesos(limite: int = 50, db: Session = Depends(get_db)):
    filas = db.execute(
        select(Acceso, Usuario.nombre)
        .outerjoin(Usuario, Usuario.id == Acceso.usuario_id)
        .order_by(Acceso.id.desc())
        .limit(max(1, min(limite, 200)))
    ).all()
    return [{"id": a.id, "usuario_id": a.usuario_id, "nombre": nombre, "permitido": a.permitido,
             "motivo": a.motivo, "fecha": utc(a.fecha).isoformat()} for a, nombre in filas]


class EventoIn(BaseModel):
    uuid: str = Field(pattern=r"^[0-9a-fA-F-]{36}$")
    tipo: str = Field(pattern=r"^(intento_sin_conexion|validacion|error_red)$")
    metodo: str = Field(pattern=r"^(qr|rostro|serial)$")
    detalle: str = Field(max_length=120)
    fecha: datetime


class LoteIn(BaseModel):
    eventos: list[EventoIn] = Field(max_length=200)


@app.post("/api/eventos/lote")
def sincronizar_eventos(datos: LoteIn, op: Operador = Depends(operador_actual), db: Session = Depends(get_db)):
    """Idempotente: si la app reenvía un evento ya recibido (mismo uuid), se ignora."""
    existentes = set(db.scalars(select(EventoDispositivo.uuid).where(
        EventoDispositivo.uuid.in_([e.uuid for e in datos.eventos]))).all())
    nuevos = 0
    for e in datos.eventos:
        if e.uuid in existentes:
            continue
        existentes.add(e.uuid)
        db.add(EventoDispositivo(uuid=e.uuid, operador_id=op.id, tipo=e.tipo, metodo=e.metodo,
                                 detalle=e.detalle, fecha_dispositivo=utc(e.fecha), fecha_recepcion=ahora()))
        nuevos += 1
    db.commit()
    return {"recibidos": nuevos, "duplicados": len(datos.eventos) - nuevos}
