# -*- coding: utf-8 -*-
"""Genera las figuras de la version Arduino UNO R3 (arquitectura, circuitos, maqueta y monitores serie).
Los monitores serie reproducen la salida real obtenida con wokwi-cli
(simulacion/*/build/serial_serie.log)."""
import math
import os
from PIL import Image, ImageDraw, ImageFont

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "figuras")
FD = r"C:\Windows\Fonts"


def F(name, size):
    return ImageFont.truetype(os.path.join(FD, name), size)


ARIAL, ARIALB, MONO, MONOB = "arial.ttf", "arialbd.ttf", "consola.ttf", "consolab.ttf"
ROJO, OSC, AZUL, VERDE, NAR, MOR = "#e30613", "#141414", "#1e40af", "#166534", "#b45309", "#581c87"


def titulo(d, w, texto):
    d.rectangle([0, 0, w, 44], fill=OSC)
    d.rectangle([0, 44, w, 48], fill=ROJO)
    d.text((22, 11), texto, font=F(ARIALB, 20), fill="white")


def caja(d, x, y, w, h, color, head, lines, hh=34):
    d.rounded_rectangle([x, y, x + w, y + h], 8, fill="white", outline=color, width=3)
    d.rounded_rectangle([x, y, x + w, y + hh], 8, fill=color)
    d.rectangle([x, y + hh - 8, x + w, y + hh], fill=color)
    d.text((x + 12, y + 8), head, font=F(ARIALB, 15), fill="white")
    yy = y + hh + 10
    for t in lines:
        bold = t.startswith("*")
        t = t.lstrip("*")
        d.text((x + 14, yy), t, font=F(ARIALB if bold else ARIAL, 15), fill=color if bold else "#222")
        yy += 25


def flecha(d, p1, p2, color, width=3, dash=False, label=None, off=(0, -18)):
    (x1, y1), (x2, y2) = p1, p2
    if dash:
        n = max(2, int(math.hypot(x2 - x1, y2 - y1) // 14))
        for i in range(0, n, 2):
            a, b = i / n, min((i + 1) / n, 1)
            d.line([x1 + (x2 - x1) * a, y1 + (y2 - y1) * a, x1 + (x2 - x1) * b, y1 + (y2 - y1) * b], fill=color, width=width)
    else:
        d.line([p1, p2], fill=color, width=width)
    ang = math.atan2(y2 - y1, x2 - x1)
    for s in (-0.45, 0.45):
        d.line([x2, y2, x2 - 14 * math.cos(ang + s), y2 - 14 * math.sin(ang + s)], fill=color, width=width)
    if label:
        d.text(((x1 + x2) / 2 + off[0], (y1 + y2) / 2 + off[1]), label, font=F(MONOB, 13), fill=color)


def arquitectura():
    W, H = 1100, 560
    im = Image.new("RGB", (W, H), "#f8fafc")
    d = ImageDraw.Draw(im)
    titulo(d, W, "ARQUITECTURA DEL PROTOTIPO - DOS ARDUINO UNO R3 CON ENLACE BLUETOOTH")
    d.text((40, 62), "CAPA DE DISPOSITIVOS IoT (PROTOTIPO ES1)", font=F(ARIALB, 16), fill=ROJO)
    d.text((690, 62), "ETAPAS POSTERIORES DEL PROYECTO", font=F(ARIALB, 16), fill="#6b7280")
    caja(d, 40, 95, 340, 215, AZUL, "NODO SENSOR (Arduino UNO R3 #1)", [
        "Microcontrolador: ATmega328P 16 MHz", "Sensor: ultrasonico HC-SR04", "  TRIG = D9 | ECHO = D8",
        "Indicador: LED presencia (D13)", "Modulo Bluetooth HC-05 (D10/D11)", "*Umbral: < 60 cm (reporte por cambio)"])
    caja(d, 40, 350, 340, 185, VERDE, "NODO PUERTA (Arduino UNO R3 #2)", [
        "Actuador: servomotor SG90 (D9)", "LED verde D7 | LED rojo D8 (220 ohm)",
        "Modulo Bluetooth HC-05 (D10/D11)", "*Ordenes: 'A' aprobar / 'D' denegar"])
    d.rounded_rectangle([430, 140, 650, 270], 10, fill="#eff6ff", outline=AZUL, width=3)
    d.text((455, 152), "ENLACE BLUETOOTH", font=F(ARIALB, 17), fill=AZUL)
    d.text((445, 182), "HC-05 maestro -> HC-05 esclavo", font=F(ARIAL, 14), fill="#222")
    d.text((445, 205), "Serie transparente 9600 baudios", font=F(ARIAL, 14), fill="#222")
    d.text((445, 228), '{"nodo":"sensor-entrada",...}', font=F(MONO, 13), fill="#444")
    flecha(d, (380, 190), (430, 195), AZUL, 3)
    flecha(d, (540, 270), (380, 395), AZUL, 3, label="JSON de presencia", off=(-20, -34))
    caja(d, 700, 95, 360, 150, MOR, "TELEFONO ESCANER (Kotlin + CameraX)", [
        "Captura rostro; si falla, lee QR", "Se activa al detectar presencia", "*Fase posterior"])
    caja(d, 700, 290, 360, 245, NAR, "SERVIDOR + BD / APP USUARIO", [
        "Valida vector facial o token QR", "App Usuario: QR dinamico TOTP", "Envia 'A' / 'D' al Nodo PUERTA",
        "*En el prototipo ES1 la orden se", "*simula con el monitor serie USB"])
    flecha(d, (700, 400), (380, 440), NAR, 3, dash=True, label="orden A / D (simulada)", off=(-70, 6))
    im.save(os.path.join(OUT, "fig_arquitectura_r3.png"))


def placa_uno(d, x, y):
    """Dibuja un Arduino UNO simplificado. Devuelve (dict pin_digital->coord, coord 5V, coord GND)."""
    d.rounded_rectangle([x, y, x + 320, y + 230], 14, fill="#1d6fa5", outline="#0f4c75", width=3)
    d.rectangle([x - 30, y + 50, x + 30, y + 120], fill="#9ca3af")
    d.text((x + 110, y + 95), "ARDUINO", font=F(ARIALB, 24), fill="white")
    d.text((x + 135, y + 128), "UNO R3", font=F(ARIALB, 18), fill="white")
    pines = {}
    for k, etiqueta in enumerate(("5V", "GND")):  # pines de alimentacion (esquema simplificado en el encabezado superior)
        px = x + 30 + k * 30
        d.rectangle([px, y + 4, px + 18, y + 20], fill="#7f1d1d" if etiqueta == "5V" else "#111")
        d.text((px, y + 24), etiqueta, font=F(MONOB, 11), fill="white")
    p5v, pgnd = (x + 39, y + 4), (x + 69, y + 4)
    for n in range(13, 1, -1):  # D13 ... D2 de izquierda a derecha
        px = x + 110 + (13 - n) * 22
        d.rectangle([px, y + 4, px + 14, y + 20], fill="#111")
        d.text((px, y + 24), str(n), font=F(MONO, 11), fill="white")
        pines[n] = (px + 7, y + 4)
    return pines, p5v, pgnd


def cable(d, a, b, color, carril):
    """Cable en L-escalonado entre a y b usando un carril horizontal para no solaparse."""
    d.line([a, (a[0], carril), (b[0], carril), b], fill=color, width=3, joint="curve")
    d.ellipse([b[0] - 5, b[1] - 5, b[0] + 5, b[1] + 5], fill=color)
    d.ellipse([a[0] - 4, a[1] - 4, a[0] + 4, a[1] + 4], fill=color)


def hc05(d, x, y):
    d.rounded_rectangle([x, y, x + 200, y + 80], 6, fill="#1e3a8a", outline="#172554", width=2)
    d.text((x + 12, y + 8), "HC-05 (Bluetooth)", font=F(ARIALB, 14), fill="white")
    d.text((x + 12, y + 32), "TX   RX   VCC  GND", font=F(MONO, 12), fill="#bfdbfe")
    d.text((x + 12, y + 56), "no simulado en Wokwi", font=F(ARIAL, 11), fill="#93c5fd")


def base_circuito(txt):
    W, H = 1200, 675
    im = Image.new("RGB", (W, H), "#f3f4f6")
    d = ImageDraw.Draw(im)
    for i in range(0, W, 24):
        for j in range(60, H, 24):
            d.point((i, j), fill="#cfd4da")
    titulo(d, W, txt)
    return im, d


def circuito_sensor():
    im, d = base_circuito("NODO SENSOR - ARDUINO UNO R3 + HC-SR04 + HC-05 (esquema de interconexion)")
    pines, p5v, pgnd = placa_uno(d, 90, 380)
    # HC-SR04
    d.rounded_rectangle([640, 110, 900, 230], 8, fill="#3b6fb6", outline="#1e3a8a", width=2)
    for cx in (700, 840):
        d.ellipse([cx - 45, 125, cx + 45, 215], fill="#e5e7eb", outline="#9ca3af", width=3)
        d.ellipse([cx - 25, 145, cx + 25, 195], fill="#6b7280")
    d.text((748, 165), "HC-SR04", font=F(ARIALB, 15), fill="white")
    d.text((640, 82), "Sensor ultrasonico HC-SR04 (distancia simulada: 40,2 cm)", font=F(ARIALB, 15), fill="#111")
    pts = {"VCC": (700, 250), "TRIG": (740, 250), "ECHO": (780, 250), "GND": (820, 250)}
    for t, (px, py) in pts.items():
        d.rectangle([px - 5, 232, px + 5, 252], fill="#d1d5db")
        d.text((px - 14, 256), t, font=F(MONO, 12), fill="#111")
    # LED presencia
    d.ellipse([340, 150, 380, 190], fill="#facc15", outline="#a16207", width=3)
    d.text((300, 196), "LED presencia (D13)", font=F(ARIAL, 13), fill="#111")
    d.rectangle([330, 245, 390, 265], fill="#d6b88a", outline="#7c5a2b")
    d.text((336, 268), "220 ohm", font=F(MONO, 12), fill="#111")
    # HC-05
    d.text((930, 345), "Modulo Bluetooth (D10 / D11)", font=F(ARIALB, 14), fill="#111")
    hc05(d, 930, 370)
    d.text((930, 462), "Divisor 1k/2k en D11 -> RX del HC-05", font=F(ARIAL, 12), fill="#444")
    cable(d, p5v, pts["VCC"], "#dc2626", 330)
    cable(d, pgnd, pts["GND"], "#111827", 340)
    cable(d, pines[9], pts["TRIG"], "#16a34a", 350)
    cable(d, pines[8], pts["ECHO"], "#2563eb", 360)
    cable(d, pines[13], (360, 190), "#ca8a04", 300)
    cable(d, (360, 190), (360, 245), "#ca8a04", 215)
    cable(d, (360, 265), pgnd, "#111827", 560)
    cable(d, pines[10], (960, 408), "#7c3aed", 570)
    cable(d, pines[11], (1000, 408), "#0891b2", 580)
    im.save(os.path.join(OUT, "fig_circuito_sensor_r3.png"))


def circuito_puerta():
    im, d = base_circuito("NODO PUERTA - ARDUINO UNO R3 + SERVO SG90 + LEDs + HC-05 (esquema de interconexion)")
    pines, p5v, pgnd = placa_uno(d, 90, 380)
    # Servo
    d.rounded_rectangle([640, 110, 820, 200], 8, fill="#6b7280", outline="#374151", width=3)
    d.ellipse([740, 130, 800, 190], fill="#e5e7eb", outline="#374151", width=2)
    d.rectangle([820, 142, 1050, 166], fill="white", outline="#dc2626", width=3)
    d.text((640, 82), "Servomotor SG90 (barrera)", font=F(ARIALB, 15), fill="#111")
    pts = {"PWM": (665, 230), "V+": (705, 230), "GND": (745, 230)}
    for t, (px, py) in pts.items():
        d.rectangle([px - 5, 202, px + 5, 232], fill="#d1d5db")
        d.text((px - 12, 236), t, font=F(MONO, 12), fill="#111")
    # LEDs
    d.ellipse([340, 150, 380, 190], fill="#22c55e", outline="#166534", width=3)
    d.text((310, 196), "LED verde (D7)", font=F(ARIAL, 13), fill="#111")
    d.ellipse([480, 150, 520, 190], fill="#ef4444", outline="#7f1d1d", width=3)
    d.text((452, 196), "LED rojo (D8)", font=F(ARIAL, 13), fill="#111")
    for x0 in (330, 470):
        d.rectangle([x0, 245, x0 + 60, 265], fill="#d6b88a", outline="#7c5a2b")
        d.text((x0 + 6, 268), "220 ohm", font=F(MONO, 12), fill="#111")
    d.text((930, 345), "Modulo Bluetooth (D10 / D11)", font=F(ARIALB, 14), fill="#111")
    hc05(d, 930, 370)
    d.text((930, 462), "Divisor 1k/2k en D11 -> RX del HC-05", font=F(ARIAL, 12), fill="#444")
    cable(d, pines[9], pts["PWM"], "#f97316", 330)
    cable(d, p5v, pts["V+"], "#dc2626", 340)
    cable(d, pgnd, pts["GND"], "#111827", 350)
    cable(d, pines[7], (360, 190), "#16a34a", 300)
    cable(d, (360, 190), (360, 245), "#16a34a", 215)
    cable(d, pines[8], (500, 190), "#dc2626", 310)
    cable(d, (500, 190), (500, 245), "#dc2626", 215)
    cable(d, (360, 265), pgnd, "#111827", 560)
    cable(d, (500, 265), pgnd, "#111827", 570)
    cable(d, pines[10], (960, 408), "#7c3aed", 590)
    cable(d, pines[11], (1000, 408), "#0891b2", 600)
    im.save(os.path.join(OUT, "fig_circuito_puerta_r3.png"))


def terminal(nombre, titulo_txt, lineas, w):
    h = 90 + 26 * len(lineas)
    im = Image.new("RGB", (w, h), "#0f172a")
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, w, 52], fill="#1e293b")
    for i, c in enumerate(("#ef4444", "#f59e0b", "#22c55e")):
        d.ellipse([18 + i * 28, 18, 34 + i * 28, 34], fill=c)
    d.text((110, 16), titulo_txt, font=F(MONOB, 15), fill="#e2e8f0")
    y = 72
    for texto, color in lineas:
        d.text((22, y), texto, font=F(MONO, 15), fill=color)
        y += 26
    im.save(os.path.join(OUT, nombre))


GR, BL, RD, YL, WH, GY = "#4ade80", "#38bdf8", "#f87171", "#fbbf24", "#e2e8f0", "#94a3b8"


def monitores():
    terminal("fig_serial_sensor_r3.png", "wokwi-cli - Monitor Serie Nodo SENSOR R3 (9600 baudios)", [
        ("[SENSOR] Listo. Enlace Bluetooth HC-05 a 9600 baudios", WH),
        ("> Distancia del HC-SR04 ajustada a 40 cm", GY),
        ('[SENSOR] BT TX -> {"nodo":"sensor-entrada","presente":true,"distancia_cm":40.2}', GR),
        ("> Distancia del HC-SR04 ajustada a 200 cm", GY),
        ('[SENSOR] BT TX -> {"nodo":"sensor-entrada","presente":false,"distancia_cm":200.6}', YL)], 1000)
    terminal("fig_serial_puerta_r3.png", "wokwi-cli - Monitor Serie Nodo PUERTA R3 (9600 baudios)", [
        ("[PUERTA] Barrera cerrada", WH),
        ("[PUERTA] Listo. Esperando orden (A=aprobar, D=denegar)...", BL),
        ("> Orden recibida: 'A'", GY),
        ("[PUERTA] Acceso aprobado, barrera abierta       (Servo = 90, LED Verde = HIGH)", GR),
        ("[PUERTA] Barrera cerrada                        (cierre automatico)", WH),
        ("> Orden recibida: 'D'", GY),
        ("[PUERTA] Acceso denegado                        (LED Rojo = HIGH, barrera en 0)", RD),
        ("[PUERTA] Barrera cerrada                        (retorno automatico)", WH)], 1000)


def maqueta():
    W, H = 1200, 675
    im = Image.new("RGB", (W, H), "#e5eaf1")
    d = ImageDraw.Draw(im)
    titulo(d, W, "DISENO DE MAQUETA FISICA A ESCALA - DOS ARDUINO UNO R3 EN CARTON ESTRUCTURAL")
    d.rounded_rectangle([120, 90, 420, 570], 6, fill="#d4a574", outline="#8b5e34", width=3)
    d.text((140, 100), "PILAR DE ENTRADA (NODO SENSOR)", font=F(ARIALB, 15), fill="#3b2410")
    for cx in (200, 330):
        d.ellipse([cx - 45, 150, cx + 45, 240], fill="#e5e7eb", outline="#6b7280", width=3)
        d.ellipse([cx - 25, 170, cx + 25, 220], fill="#6b7280")
    d.text((225, 245), "HC-SR04", font=F(ARIALB, 14), fill="#1e3a8a")
    d.rounded_rectangle([160, 300, 380, 440], 10, fill="#1d6fa5", outline="#0f4c75", width=3)
    d.text((200, 360), "ARDUINO UNO R3 #1", font=F(ARIALB, 16), fill="white")
    d.rounded_rectangle([210, 470, 330, 515], 6, fill="#1e3a8a")
    d.text((235, 483), "HC-05", font=F(ARIALB, 15), fill="white")
    d.rounded_rectangle([520, 90, 820, 570], 6, fill="#d4a574", outline="#8b5e34", width=3)
    d.text((540, 100), "PILAR TORNIQUETE (NODO PUERTA)", font=F(ARIALB, 15), fill="#3b2410")
    d.ellipse([570, 145, 610, 185], fill="#22c55e", outline="#166534", width=3)
    d.ellipse([680, 145, 720, 185], fill="#ef4444", outline="#7f1d1d", width=3)
    d.rounded_rectangle([560, 230, 760, 300], 8, fill="#6b7280", outline="#374151", width=3)
    d.text((610, 255), "Servo SG90", font=F(ARIALB, 16), fill="white")
    for i in range(0, 300, 50):
        d.rectangle([760 + i, 255, 790 + i, 280], fill="#dc2626" if (i // 50) % 2 == 0 else "white", outline="#dc2626")
    d.rounded_rectangle([560, 330, 780, 450], 10, fill="#1d6fa5", outline="#0f4c75", width=3)
    d.text((600, 380), "ARDUINO UNO R3 #2", font=F(ARIALB, 16), fill="white")
    d.rounded_rectangle([610, 470, 730, 515], 6, fill="#1e3a8a")
    d.text((635, 483), "HC-05", font=F(ARIALB, 15), fill="white")
    flecha(d, (330, 492), (610, 492), "#7c3aed", 3, dash=True, label="Bluetooth", off=(-30, -26))
    d.rounded_rectangle([70, 580, 1130, 640], 8, fill="#d4a574", outline="#8b5e34", width=3)
    d.text((200, 600), "BASE DE CARTON RIGIDO (40 cm x 25 cm) - CANALIZACION INTERNA DE CABLES DUPONT", font=F(ARIALB, 16), fill="#3b2410")
    d.rounded_rectangle([850, 330, 1180, 470], 8, fill="white", outline="#9ca3af", width=2)
    for i, t in enumerate(("Funcionamiento en maqueta:", "1. HC-SR04 detecta al usuario (< 60 cm).",
                           "2. UNO #1 avisa por Bluetooth.", "3. UNO #2 recibe la orden A / D y",
                           "   gira el servo a 90 grados.", "4. LED verde / rojo indica el estado.")):
        d.text((862, 342 + i * 22), t, font=F(ARIALB if i == 0 else ARIAL, 14), fill="#111")
    im.save(os.path.join(OUT, "fig_maqueta_r3.png"))


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    arquitectura()
    circuito_sensor()
    circuito_puerta()
    monitores()
    maqueta()
    print("[OK] Figuras R3 generadas en", OUT)
