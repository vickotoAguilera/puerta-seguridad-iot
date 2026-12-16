# -*- coding: utf-8 -*-
"""Figuras técnicas del informe ES2 renderizadas con Chrome headless (HTML/CSS -> PNG).

Uso: python informe_es2/generar_figuras_es2.py
"""
import html
import os
import subprocess

BASE = os.path.dirname(os.path.abspath(__file__))
FIG = os.path.join(BASE, "figuras")
CHROME = r"C:\Program Files\Google\Chrome\Application\chrome.exe"

ESTILO = """
html,body{margin:0;overflow:hidden;font-family:Segoe UI,Arial,sans-serif;color:#111}
.bar{position:absolute;left:0;top:0;right:0;height:50px;background:#141414;border-bottom:4px solid #e30613;color:#fff;
 font:700 20px Segoe UI,Arial,sans-serif;display:flex;align-items:center;padding-left:22px}
"""


def render(nombre, cuerpo, ancho=1200, alto=675):
    ruta = os.path.join(BASE, f"_tmp_{nombre}.html")
    with open(ruta, "w", encoding="utf-8") as f:
        f.write(f"<!DOCTYPE html><html><head><meta charset='utf-8'><style>{ESTILO}"
                f"html,body{{width:{ancho}px;height:{alto}px}}</style></head><body>{cuerpo}</body></html>")
    salida = os.path.join(FIG, nombre)
    subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars", f"--window-size={ancho},{alto}",
                    "--force-device-scale-factor=1", f"--screenshot={salida}", "file:///" + ruta.replace("\\", "/")],
                   capture_output=True, text=True)
    os.remove(ruta)
    print("[OK]" if os.path.exists(salida) else "[FALLO]", salida)


def tarjeta(x, y, w, h, color, titulo, items):
    lis = "".join(f"<li>{i}</li>" for i in items)
    return (f"<div style='position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{h}px;background:#fff;"
            f"border:2px solid {color};border-radius:12px;box-shadow:0 3px 12px #0002;overflow:hidden'>"
            f"<div style='background:{color};color:#fff;font:700 15px Segoe UI;padding:8px 12px'>{titulo}</div>"
            f"<ul style='margin:0;padding:8px 12px 8px 26px;font-size:13.5px;line-height:1.5'>{lis}</ul></div>")


def flecha(x, y, w, texto, color="#1e40af", abajo=""):
    return (f"<div style='position:absolute;left:{x}px;top:{y}px;width:{w}px;text-align:center;font:600 12.5px Segoe UI;"
            f"color:{color}'>{texto}<div style='height:3px;background:{color};margin:4px 0;position:relative'>"
            f"<div style='position:absolute;right:-2px;top:-6px;border:7.5px solid transparent;border-left:12px solid {color}'></div>"
            f"</div><span style='color:#475569;font-weight:400'>{abajo}</span></div>")


def arquitectura():
    c = "<div class='bar'>Arquitectura del sistema ES2: apps Android, servidor y nodo IoT ESP32-C3</div>"
    c += "<div style='position:absolute;inset:54px 0 0 0;background:#f4f6fa'></div>"
    c += tarjeta(20, 80, 250, 200, "#7c3aed", "App Usuario (Android)", [
        "QR dinámico TOTP (30 s)", "Secreto cifrado en Android Keystore (AES-GCM)",
        "FLAG_SECURE: sin capturas", "Funciona sin red"])
    c += tarjeta(20, 360, 250, 270, "#e30613", "App Escáner (Android)", [
        "Login usuario + contraseña", "Lee QR (ML Kit) o rostro (TFLite)", "SQLite: historial + cola offline",
        "WorkManager: sincroniza al volver la red", "Control de puerta por serial USB OTG"])
    c += tarjeta(470, 200, 290, 330, "#0f766e", "Servidor (FastAPI + PostgreSQL en Docker)", [
        "Sesiones con token (SHA-256 en BD)", "Contraseñas con hash scrypt", "Roles operador / admin",
        "Bloqueo tras 5 intentos fallidos", "Valida TOTP anti-replay y rostro", "Historial de accesos y eventos",
        "Llama a la puerta con token y 3 reintentos"])
    c += tarjeta(950, 200, 230, 330, "#b45309", "Nodo PUERTA ESP32-C3", [
        "2 servos SG90: puertas de saloon", "Rutas /abrir /denegar /estado /eventos",
        "Exige X-Puerta-Token", "Memoria temporal de 50 eventos", "WiFi con reconexión automática",
        "Serial 115200: A, D, C, E"])
    c += ("<div style='position:absolute;left:20px;top:284px;width:250px;text-align:center;font:600 12.5px Segoe UI;"
          "color:#7c3aed'>&#8595; muestra el QR a la cámara del escáner (sin red)</div>")
    c += flecha(275, 430, 190, "HTTP JSON + Bearer", "#e30613", "login, validar, lote, historial")
    c += flecha(765, 330, 180, "HTTP + X-Puerta-Token", "#0f766e", "WiFi 2.4 GHz")
    c += ("<div style='position:absolute;left:275px;top:600px;width:670px;border-top:3px dashed #b45309;"
          "text-align:center;font:600 12.5px Segoe UI;color:#b45309;padding-top:5px'>"
          "Contingencia: cable USB OTG (serial 115200) desde la App Escáner directo al ESP32-C3</div>")
    render("fig_arquitectura_es2.png", c)


def consola(nombre, titulo, lineas, alto=420):
    cuerpo = "".join(f"<div>{html.escape(l)}</div>" for l in lineas)
    c = (f"<div class='bar'>{html.escape(titulo)}</div><div style='position:absolute;inset:54px 0 0 0;background:#0d1117;"
         f"color:#d1fae5;font:14px/1.55 Consolas,monospace;padding:14px 20px;white-space:pre'>{cuerpo}</div>")
    render(nombre, c, 1200, alto)


def montaje(nombre, titulo, capturas):
    """Tres capturas reales del emulador lado a lado, con su rótulo."""
    celdas = "".join(
        f"<div style='text-align:center'><img src='file:///{os.path.join(FIG, a).replace(os.sep, '/')}' "
        f"style='height:520px;border-radius:18px;border:3px solid #1f2937;box-shadow:0 4px 14px #0003'>"
        f"<div style='font:600 15px Segoe UI;margin-top:8px;color:#1f2937'>{r}</div></div>" for a, r in capturas)
    c = (f"<div class='bar'>{titulo}</div><div style='position:absolute;inset:54px 0 0 0;background:#f4f6fa;"
         f"display:flex;justify-content:space-evenly;align-items:center'>{celdas}</div>")
    render(nombre, c, 1200, 680)


if __name__ == "__main__":
    os.makedirs(FIG, exist_ok=True)
    montaje("fig_app_escaner_1.png", "App Escáner en emulador Android (capturas reales)", [
        ("cap_login.png", "1. Login usuario y contraseña"), ("cap_escaner.png", "2. Escáner (rol admin)"),
        ("cap_historial.png", "3. Historial desde el servidor")])
    montaje("fig_app_escaner_2.png", "Conectividad, control de la puerta y protección de pantalla (capturas reales)", [
        ("cap_sin_conexion.png", "4. Red cortada: Sin conexión"), ("cap_control_puerta.png", "5. Control WiFi y serial USB"),
        ("cap_flag_secure.png", "6. App Usuario: FLAG_SECURE")])
    arquitectura()
    consola("fig_serial_esp32_real.png", "Monitor serie real del ESP32-C3 (COM3, 115200) recibiendo órdenes", [
        "[PUERTA] Listo. Ordenes: A = aprobar, D = denegar, C = cerrar, E = estado",
        "> A", "[PUERTA] Acceso aprobado, puertas abiertas", "[PUERTA] Cerrando con vaiven",
        "> D", "[PUERTA] Acceso denegado", "[PUERTA] Puertas cerradas",
        "> C", "[PUERTA] Puertas cerradas",
    ], 360)
    consola("fig_pruebas_automatizadas.png", "Pruebas automatizadas ejecutadas (resultado real)", [
        "$ python -m pytest -q servidor/tests          # API FastAPI",
        "...................                                                      [100%]",
        "19 passed in 4.88s",
        "",
        "$ gradlew testDebugUnitTest                    # App Escáner (JUnit)",
        "cl.inacap.accesoiot.data.PoliticasTest     tests=8  failures=0",
        "",
        "$ gradlew testDebugUnitTest                    # App Usuario (JUnit, vectores RFC 6238)",
        "cl.inacap.accesoiot.usuario.TotpTest       tests=5  failures=0",
        "",
        "$ arduino-cli compile --fqbn esp32:esp32:esp32c3 nodo_puerta_c3",
        "El Sketch usa 1021243 bytes (77%)  |  RAM global 38760 bytes (11%)",
    ], 470)
    consola("fig_prueba_contacto.png", "Diagnóstico: prueba de contacto de pines (falla detectada en hardware)", [
        "[CONTACTO] GPIO0=libre GPIO1=libre GPIO2=libre GPIO3=libre GPIO4=libre",
        "  (GPIO3 unido al riel GND con un cable: deberia marcar GND)",
        "Lecturas: 43   Con GND en GPIO3: 0",
        "=> Los pines del ESP32-C3 no hacen contacto con la protoboard (tiras de pines sin soldar).",
    ], 260)
