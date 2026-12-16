"""
Simulador de Hardware ESP32 + Maqueta de Acceso Inteligente
Emula el microcontrolador ESP32 y los actuadores físicos (2 servos SG90 + LEDs)
para pruebas locales con aplicaciones móviles (Android Studio / Emulador / Celular Físico).

Endpoints compatibles con el firmware final del ESP32:
- GET/POST /abrir   -> Abre puertas (90° hacia adentro), enciende LED Verde por 5s.
- GET/POST /denegar -> Enciende LED Rojo por 2s, mantiene puertas cerradas.
- GET      /estado  -> Devuelve estado actual, ángulos de servos y LEDs en JSON.
- GET      /        -> Panel de control visual interactivo (Gemelo Digital en navegador).
"""

import http.server
import socketserver
import threading
import time
import json
import socket
import os
import sys

PUERTO = 8080

class EstadoMaqueta:
    def __init__(self):
        self.lock = threading.Lock()
        self.estado = "cerrada"  # "cerrada", "abierta", "denegado"
        self.angulo_izq = 0      # 0° = cerrado, 90° = abierto hacia adentro
        self.angulo_der = 180    # 180° = cerrado, 90° = abierto hacia adentro
        self.led_verde = False
        self.led_rojo = False
        self.tiempo_restante = 0
        self.logs = []
        self._temporizador = None

    def registrar_log(self, origen, accion, detalle):
        timestamp = time.strftime("%H:%M:%S")
        entrada = {
            "hora": timestamp,
            "origen": origen,
            "accion": accion,
            "detalle": detalle
        }
        with self.lock:
            self.logs.insert(0, entrada)
            if len(self.logs) > 30:
                self.logs.pop()

    def abrir(self, origen="Android App"):
        with self.lock:
            if self._temporizador:
                self._temporizador.cancel()
            self.estado = "abierta"
            self.angulo_izq = 90
            self.angulo_der = 90
            self.led_verde = True
            self.led_rojo = False
            self.tiempo_restante = 5

        self.registrar_log(origen, "ACCESO_APROBADO", "Puertas abiertas 90° hacia adentro (5s)")

        def auto_cerrar():
            for i in range(5, 0, -1):
                time.sleep(1)
                with self.lock:
                    if self.estado != "abierta":
                        return
                    self.tiempo_restante = i - 1
            with self.lock:
                self.estado = "cerrada"
                self.angulo_izq = 0
                self.angulo_der = 180
                self.led_verde = False
                self.tiempo_restante = 0
            self.registrar_log("Sistema", "AUTO_CIERRE", "Tiempo expirado: Barrera cerrada")

        self._temporizador = threading.Thread(target=auto_cerrar, daemon=True)
        self._temporizador.start()

    def denegar(self, origen="Android App"):
        with self.lock:
            if self._temporizador:
                self._temporizador.cancel()
            self.estado = "denegado"
            self.angulo_izq = 0
            self.angulo_der = 180
            self.led_verde = False
            self.led_rojo = True
            self.tiempo_restante = 2

        self.registrar_log(origen, "ACCESO_DENEGADO", "Alerta activada: LED Rojo (2s)")

        def auto_apagar():
            time.sleep(2)
            with self.lock:
                if self.estado == "denegado":
                    self.estado = "cerrada"
                    self.led_rojo = False
                    self.tiempo_restante = 0
            self.registrar_log("Sistema", "RESET_ALERTA", "Alerta finalizada: Estado reposo")

        self._temporizador = threading.Thread(target=auto_apagar, daemon=True)
        self._temporizador.start()

    def obtener_dict(self):
        with self.lock:
            return {
                "estado": self.estado,
                "servo_izq": self.angulo_izq,
                "servo_der": self.angulo_der,
                "led_verde": self.led_verde,
                "led_rojo": self.led_rojo,
                "tiempo_restante": self.tiempo_restante,
                "logs": list(self.logs)
            }

maqueta = EstadoMaqueta()

HTML_DASHBOARD = r"""<!DOCTYPE html>
<html lang="es">
<head>
  <meta charset="UTF-8">
  <title>Gemelo Digital: Maqueta de Acceso Inteligente (ESP32)</title>
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <style>
    :root {
      --bg: #0f172a;
      --card-bg: #1e293b;
      --border: #334155;
      --text: #f8fafc;
      --text-muted: #94a3b8;
      --accent: #38bdf8;
      --green: #22c55e;
      --red: #ef4444;
      --door: rgba(56, 189, 248, 0.45);
      --wood: #78350f;
    }
    * { box-sizing: border-box; margin: 0; padding: 0; }
    body {
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
      background: var(--bg);
      color: var(--text);
      padding: 20px;
      display: flex;
      flex-direction: column;
      align-items: center;
      min-height: 100vh;
    }
    header {
      width: 100%;
      max-width: 1100px;
      margin-bottom: 20px;
      display: flex;
      justify-content: space-between;
      align-items: center;
      flex-wrap: wrap;
      gap: 12px;
      border-bottom: 1px solid var(--border);
      padding-bottom: 16px;
    }
    h1 { font-size: 1.4rem; font-weight: 700; color: #fff; }
    .badge {
      display: inline-flex;
      align-items: center;
      gap: 6px;
      background: rgba(34, 197, 94, 0.15);
      color: var(--green);
      padding: 6px 12px;
      border-radius: 9999px;
      font-size: 0.85rem;
      font-weight: 600;
      border: 1px solid rgba(34, 197, 94, 0.3);
    }
    .badge-dot {
      width: 8px; height: 8px; border-radius: 50%; background: var(--green);
      animation: pulse 1.8s infinite;
    }
    @keyframes pulse { 0%, 100% { opacity: 1; } 50% { opacity: 0.4; } }

    .grid {
      display: grid;
      grid-template-columns: 1.2fr 0.8fr;
      gap: 20px;
      width: 100%;
      max-width: 1100px;
    }
    @media (max-width: 860px) { .grid { grid-template-columns: 1fr; } }

    .card {
      background: var(--card-bg);
      border: 1px solid var(--border);
      border-radius: 12px;
      padding: 20px;
      display: flex;
      flex-direction: column;
      gap: 16px;
      box-shadow: 0 10px 25px -5px rgba(0,0,0,0.3);
    }
    .card-title {
      font-size: 1rem;
      font-weight: 600;
      color: var(--accent);
      display: flex;
      align-items: center;
      gap: 8px;
    }

    /* VISTA SUPERIOR DE LA MAQUETA */
    .tunnel-container {
      width: 100%;
      background: #090d16;
      border: 2px dashed #334155;
      border-radius: 12px;
      position: relative;
      height: 380px;
      display: flex;
      justify-content: center;
      align-items: center;
      overflow: hidden;
      perspective: 700px;
    }
    .tunnel-stage {
      width: 320px;
      height: 320px;
      position: relative;
      background: #1e1b18;
      border: 4px solid var(--wood);
      box-shadow: inset 0 0 40px rgba(0,0,0,0.8);
      border-radius: 4px;
    }
    .label-pos {
      position: absolute;
      font-size: 11px;
      font-weight: 700;
      color: #64748b;
      letter-spacing: 1px;
    }
    .label-top { top: 8px; width: 100%; text-align: center; }
    .label-bottom { bottom: 8px; width: 100%; text-align: center; }

    /* Pilares laterales */
    .pillar {
      position: absolute;
      top: 30px;
      bottom: 30px;
      width: 80px;
      background: linear-gradient(135deg, #451a03, #2e1065);
      border: 2px solid #78350f;
      display: flex;
      flex-direction: column;
      align-items: center;
      justify-content: space-around;
      padding: 10px 4px;
      border-radius: 6px;
      box-shadow: 0 8px 16px rgba(0,0,0,0.5);
    }
    .pillar-left { left: 0; }
    .pillar-right { right: 0; }
    .pillar-label { font-size: 10px; color: #fde68a; font-weight: 600; text-align: center; }

    /* Pedestal escáner celular */
    .pedestal-scanner {
      position: absolute;
      bottom: -10px;
      right: 15px;
      width: 50px;
      height: 65px;
      background: #0284c7;
      border: 2px solid #38bdf8;
      border-radius: 6px;
      display: flex;
      flex-direction: column;
      align-items: center;
      justify-content: center;
      color: #fff;
      font-size: 9px;
      font-weight: bold;
      text-align: center;
      box-shadow: 0 4px 12px rgba(56, 189, 248, 0.4);
      z-index: 10;
    }

    /* Servos y Puertas de Acrílico */
    .servo-base {
      position: absolute;
      top: 150px;
      width: 26px;
      height: 26px;
      background: #1e3a8a;
      border: 2px solid #60a5fa;
      border-radius: 50%;
      z-index: 5;
      display: flex;
      align-items: center;
      justify-content: center;
    }
    .servo-base::after {
      content: '';
      width: 8px;
      height: 8px;
      background: #fff;
      border-radius: 50%;
    }
    .servo-left { left: 80px; }
    .servo-right { right: 80px; }

    /* Hojas de acrílico */
    .door-leaf {
      position: absolute;
      top: 161px;
      width: 78px;
      height: 6px;
      background: linear-gradient(90deg, rgba(56, 189, 248, 0.9), rgba(125, 211, 252, 0.4));
      border: 1px solid #7dd3fc;
      border-radius: 3px;
      box-shadow: 0 0 10px rgba(56, 189, 248, 0.6);
      transition: transform 0.6s cubic-bezier(0.34, 1.56, 0.64, 1);
      z-index: 4;
    }
    /* Puerta izquierda: pivote en el extremo izquierdo */
    .door-left {
      left: 92px;
      transform-origin: 0% 50%;
      transform: rotate(0deg); /* Cerrada: horizontal hacia el centro */
    }
    .door-left.open {
      transform: rotate(-90deg); /* Abierta: gira 90° hacia adentro (hacia el fondo) */
    }

    /* Puerta derecha: pivote en el extremo derecho */
    .door-right {
      right: 92px;
      transform-origin: 100% 50%;
      transform: rotate(0deg); /* Cerrada: horizontal hacia el centro */
    }
    .door-right.open {
      transform: rotate(90deg); /* Abierta: gira 90° hacia adentro (hacia el fondo) */
    }

    /* Pasillo central */
    .hallway-indicator {
      position: absolute;
      top: 30px;
      bottom: 30px;
      left: 82px;
      right: 82px;
      border-left: 1px dashed rgba(255,255,255,0.15);
      border-right: 1px dashed rgba(255,255,255,0.15);
      display: flex;
      align-items: center;
      justify-content: center;
      font-size: 11px;
      color: rgba(255,255,255,0.25);
      pointer-events: none;
    }

    /* LEDs */
    .leds-cluster {
      display: flex;
      gap: 12px;
      align-items: center;
      background: rgba(0,0,0,0.3);
      padding: 10px 16px;
      border-radius: 8px;
      border: 1px solid var(--border);
    }
    .led-unit { display: flex; align-items: center; gap: 8px; font-size: 0.9rem; }
    .led {
      width: 18px;
      height: 18px;
      border-radius: 50%;
      background: #334155;
      border: 2px solid #475569;
      transition: all 0.2s ease;
    }
    .led.green.active {
      background: #22c55e;
      border-color: #86efac;
      box-shadow: 0 0 16px #22c55e, 0 0 30px #22c55e;
    }
    .led.red.active {
      background: #ef4444;
      border-color: #fca5a5;
      box-shadow: 0 0 16px #ef4444, 0 0 30px #ef4444;
    }

    /* Tarjeta de estado y controles */
    .status-banner {
      padding: 14px 18px;
      border-radius: 8px;
      font-size: 1.1rem;
      font-weight: 700;
      text-align: center;
      text-transform: uppercase;
      letter-spacing: 1px;
      border: 1px solid var(--border);
      transition: all 0.3s;
    }
    .status-cerrada { background: rgba(148, 163, 184, 0.1); color: #94a3b8; }
    .status-abierta { background: rgba(34, 197, 94, 0.2); color: #4ade80; border-color: #22c55e; }
    .status-denegado { background: rgba(239, 68, 68, 0.2); color: #f87171; border-color: #ef4444; }

    .btn-group { display: flex; gap: 10px; }
    .btn {
      flex: 1;
      padding: 12px 16px;
      border-radius: 8px;
      border: none;
      font-weight: 700;
      cursor: pointer;
      font-size: 0.95rem;
      transition: all 0.15s ease;
      display: flex;
      align-items: center;
      justify-content: center;
      gap: 8px;
    }
    .btn:active { transform: scale(0.97); }
    .btn-open { background: var(--green); color: #022c22; }
    .btn-open:hover { filter: brightness(1.1); }
    .btn-deny { background: var(--red); color: #450a0a; }
    .btn-deny:hover { filter: brightness(1.1); }

    .network-info {
      background: rgba(0,0,0,0.3);
      padding: 12px 16px;
      border-radius: 8px;
      font-size: 0.85rem;
      line-height: 1.6;
      border: 1px solid var(--border);
    }
    .network-info code {
      background: #0f172a;
      color: #38bdf8;
      padding: 2px 6px;
      border-radius: 4px;
      font-family: monospace;
    }

    /* Logs */
    .logs-box {
      max-height: 240px;
      overflow-y: auto;
      background: #090d16;
      border: 1px solid var(--border);
      border-radius: 8px;
      padding: 10px;
      font-family: monospace;
      font-size: 0.8rem;
    }
    .log-item {
      padding: 4px 6px;
      border-bottom: 1px solid #1e293b;
      display: flex;
      gap: 10px;
    }
    .log-item:last-child { border-bottom: none; }
    .log-time { color: var(--text-muted); }
    .log-acc-open { color: #4ade80; font-weight: bold; }
    .log-acc-deny { color: #f87171; font-weight: bold; }
    .log-acc-sys { color: #38bdf8; }
  </style>
</head>
<body>

  <header>
    <div>
      <h1>🧠 Gemelo Digital ESP32 - Maqueta de Acceso</h1>
      <p style="color: var(--text-muted); font-size: 0.85rem;">Emulador de Hardware en Vivo para pruebas con Android Studio</p>
    </div>
    <div class="badge">
      <span class="badge-dot"></span> Servidor IoT Activo en Puerto 8080
    </div>
  </header>

  <div class="grid">
    <!-- COLUMNA IZQUIERDA: VISTA DE LA MAQUETA -->
    <div class="card">
      <div class="card-title">
        <span>📐 Vista Superior de la Maqueta (Según Guía Brayan)</span>
      </div>

      <div class="tunnel-container">
        <div class="tunnel-stage">
          <span class="label-pos label-top">▲ INTERIOR (DESTINO SEGURO) ▲</span>

          <!-- Pilar Izquierdo con ESP32 dentro -->
          <div class="pillar pillar-left">
            <span class="pillar-label">PILAR IZQUIERDO<br>(ESP32 + PROTO)</span>
          </div>

          <!-- Pasillo Central 18cm -->
          <div class="hallway-indicator">
            PASILLO 18 cm
          </div>

          <!-- Pilar Derecho con pedestal para el celular -->
          <div class="pillar pillar-right">
            <span class="pillar-label">PILAR DERECHO</span>
          </div>

          <!-- Pedestal Móvil Adelantado -->
          <div class="pedestal-scanner">
            📱<br>Celular<br>Escáner
          </div>

          <!-- Servos SG90 -->
          <div class="servo-base servo-left" title="Servo SG90 Izquierdo (GPIO 18)"></div>
          <div class="servo-base servo-right" title="Servo SG90 Derecho (GPIO 19)"></div>

          <!-- Puertas de Acrílico -->
          <div id="doorLeft" class="door-leaf door-left"></div>
          <div id="doorRight" class="door-leaf door-right"></div>

          <span class="label-pos label-bottom">▼ ENTRADA (USUARIO) ▼</span>
        </div>
      </div>

      <!-- LEDs de Estado -->
      <div class="leds-cluster">
        <div class="led-unit">
          <div id="ledVerde" class="led green"></div>
          <span>LED Verde (GPIO 26 - Aprobado)</span>
        </div>
        <div class="led-unit" style="margin-left: auto;">
          <div id="ledRojo" class="led red"></div>
          <span>LED Rojo (GPIO 27 - Denegado)</span>
        </div>
      </div>
    </div>

    <!-- COLUMNA DERECHA: ESTADO, CONTROLES Y CONECTIVIDAD ANDROID -->
    <div class="card">
      <div class="card-title">
        <span>⚡ Estado y Conectividad con Android</span>
      </div>

      <!-- Banner de Estado -->
      <div id="statusBanner" class="status-banner status-cerrada">
        BARRERA CERRADA (REPOSO)
      </div>

      <!-- Botones de Prueba Manual -->
      <div>
        <label style="font-size: 0.8rem; color: var(--text-muted); display: block; margin-bottom: 6px;">Prueba Manual en PC (Simular llamadas):</label>
        <div class="btn-group">
          <button class="btn btn-open" onclick="enviarAccion('/abrir')">🟢 ABRIR (5s)</button>
          <button class="btn btn-deny" onclick="enviarAccion('/denegar')">🔴 DENEGAR (2s)</button>
        </div>
      </div>

      <!-- Guía de Conexión para Android Studio -->
      <div class="network-info">
        <strong>🌐 Direcciones para tu App en Android Studio:</strong><br>
        • Si usas <strong>Emulador de Android Studio</strong>: <code>http://10.0.2.2:8080/abrir</code><br>
        • Si usas <strong>Celular Físico en la misma Wi-Fi</strong>: <code>http://{LOCAL_IP}:8080/abrir</code><br>
        • Consulta de estado: <code>GET /estado</code>
      </div>

      <!-- Historial de peticiones en vivo -->
      <div>
        <div style="display: flex; justify-content: space-between; margin-bottom: 6px;">
          <span style="font-size: 0.8rem; color: var(--text-muted);">Registro de Peticiones IoT:</span>
          <span id="autoRefreshBadge" style="font-size: 0.75rem; color: var(--green);">● En Vivo</span>
        </div>
        <div id="logsBox" class="logs-box">
          <div class="log-item">
            <span class="log-time">--:--:--</span>
            <span class="log-acc-sys">Esperando órdenes desde Android Studio...</span>
          </div>
        </div>
      </div>

    </div>
  </div>

  <script>
    async function actualizar() {
      try {
        const res = await fetch('/estado');
        const data = await res.json();

        const banner = document.getElementById('statusBanner');
        const doorL = document.getElementById('doorLeft');
        const doorR = document.getElementById('doorRight');
        const ledV = document.getElementById('ledVerde');
        const ledR = document.getElementById('ledRojo');

        // Puertas
        if (data.estado === 'abierta') {
          doorL.classList.add('open');
          doorR.classList.add('open');
          banner.className = 'status-banner status-abierta';
          banner.textContent = `BARRERA ABIERTA (${data.tiempo_restante}s)`;
        } else if (data.estado === 'denegado') {
          doorL.classList.remove('open');
          doorR.classList.remove('open');
          banner.className = 'status-banner status-denegado';
          banner.textContent = `ACCESO DENEGADO (${data.tiempo_restante}s)`;
        } else {
          doorL.classList.remove('open');
          doorR.classList.remove('open');
          banner.className = 'status-banner status-cerrada';
          banner.textContent = 'BARRERA CERRADA (REPOSO)';
        }

        // LEDs
        if (data.led_verde) ledV.classList.add('active');
        else ledV.classList.remove('active');

        if (data.led_rojo) ledR.classList.add('active');
        else ledR.classList.remove('active');

        // Logs
        const logsBox = document.getElementById('logsBox');
        if (data.logs && data.logs.length > 0) {
          logsBox.innerHTML = data.logs.map(l => {
            let cls = 'log-acc-sys';
            if (l.accion.includes('APROBADO')) cls = 'log-acc-open';
            if (l.accion.includes('DENEGADO')) cls = 'log-acc-deny';
            return `<div class="log-item">
              <span class="log-time">${l.hora}</span>
              <span class="${cls}">[${l.origen}] ${l.detalle}</span>
            </div>`;
          }).join('');
        }
      } catch (err) {
        console.error("Error sincronizando estado:", err);
      }
    }

    async function enviarAccion(endpoint) {
      await fetch(endpoint + '?origen=Panel_Web');
      actualizar();
    }

    setInterval(actualizar, 400);
    actualizar();
  </script>
</body>
</html>
"""

def obtener_ip_local():
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except Exception:
        return "127.0.0.1"

IP_LOCAL = obtener_ip_local()

class ServidorManejador(http.server.BaseHTTPRequestHandler):
    def end_headers(self):
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        super().end_headers()

    def do_OPTIONS(self):
        self.send_response(200)
        self.end_headers()

    def do_GET(self):
        cliente_ip = self.client_address[0]
        # Identificar si es emulador o dispositivo
        if cliente_ip == "127.0.0.1" or cliente_ip == "::1":
            cliente_desc = "Emulador / PC"
        else:
            cliente_desc = f"Móvil ({cliente_ip})"

        path_puro = self.path.split("?")[0]

        if path_puro == "/" or path_puro == "/index.html":
            html_personalizado = HTML_DASHBOARD.replace("{LOCAL_IP}", IP_LOCAL)
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.end_headers()
            self.wfile.write(html_personalizado.encode("utf-8"))

        elif path_puro == "/abrir":
            maqueta.abrir(origen=cliente_desc)
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            resp = {"status": "ok", "estado": "abierta", "tiempo_ms": 5000, "mensaje": "Puertas abiertas"}
            self.wfile.write(json.dumps(resp).encode("utf-8"))

        elif path_puro == "/denegar":
            maqueta.denegar(origen=cliente_desc)
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            resp = {"status": "denegado", "estado": "denegado", "tiempo_ms": 2000, "mensaje": "Acceso denegado"}
            self.wfile.write(json.dumps(resp).encode("utf-8"))

        elif path_puro == "/estado":
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(json.dumps(maqueta.obtener_dict()).encode("utf-8"))

        else:
            self.send_response(404)
            self.end_headers()

    def do_POST(self):
        # Mapea igual que GET para máxima compatibilidad con apps móviles
        self.do_GET()

    def log_message(self, format, *args):
        # Silenciar logs ruidosos en terminal para mantener salida limpia
        pass

def iniciar_servidor():
    with socketserver.ThreadingTCPServer(("", PUERTO), ServidorManejador) as httpd:
        print("="*65)
        print("🚀 GEMELO DIGITAL / SIMULADOR ESP32 INICIADO")
        print("="*65)
        print(f"👉 Panel Visual (abre en tu navegador): http://localhost:{PUERTO}")
        print(f"👉 Para Emulador de Android Studio:     http://10.0.2.2:{PUERTO}/abrir")
        print(f"👉 Para Celular Físico (misma Wi-Fi):   http://{IP_LOCAL}:{PUERTO}/abrir")
        print("="*65)
        print("Presiona Ctrl+C para detener el simulador.")
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("\nSimulador detenido.")

if __name__ == "__main__":
    iniciar_servidor()
