# -*- coding: utf-8 -*-
"""
Genera el entregable "Diagrama de hardware - Actividad Hito" en PDF (estilo INACAP).

Proyecto: Sistema de Control de Acceso Fisico Inteligente Hibrido (TI3V42 - INACAP).
Integrantes: Victor Aguilera - Brayan Castillo.
Salida: Diagrama_Hardware_Control_Acceso_IoT.pdf (A4, 3 paginas, solo Nodo PUERTA).

Uso: python diagrama_hardware/generar_diagrama_hardware.py
"""
import math
import os
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor
from reportlab.lib.utils import ImageReader

BASE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(BASE)
SALIDA = os.path.join(BASE, "Diagrama_Hardware_Control_Acceso_IoT.pdf")
LOGO_INACAP = os.path.join(ROOT, "informe", "assets", "logo_inacap.jpg")
IMG_TINKERCAD_CIRCUITO = os.path.join(BASE, "tinkercad_nodo_puerta.png")
IMG_TINKERCAD_SIM = os.path.join(BASE, "tinkercad_nodo_puerta_simulacion.png")

W, H = A4  # 595.27 x 841.89 pt

RED = HexColor("#E30613")
DARK = HexColor("#141414")
GRAY = HexColor("#5A6270")
LIGHT = HexColor("#F4F6F9")
LINE = HexColor("#CBD5E1")
WHITE = HexColor("#FFFFFF")
BLUE = HexColor("#1565C0")
GREEN = HexColor("#2E7D32")
ORANGE = HexColor("#EF6C00")
REDW = HexColor("#C62828")
BOARDC = HexColor("#0E4C8A")

PROYECTO = "Sistema de Control de Acceso Fisico Inteligente Hibrido"
ASIGNATURA = "Aplicaciones Moviles para IoT (TI3V42)"
DOCENTE = "Emilio Gonzalo Soto Rojas"
INTEGRANTES = "Victor Aguilera - Brayan Castillo"
SECCION = "2026/P TI3V42/V-FB50-N4-P14-C1/V Santiago Sur FB5"
CARRERA = "Analista Programador - INACAP Sede Santiago Sur"


def header(c, titulo, subtitulo):
    c.setFillColor(RED)
    c.rect(0, H - 72, W, 72, stroke=0, fill=1)
    c.setFillColor(WHITE)
    c.setFont("Helvetica-Bold", 17)
    c.drawString(40, H - 33, titulo)
    c.setFont("Helvetica", 9.5)
    c.drawString(40, H - 51, subtitulo)

    # Logo INACAP en recuadro blanco arriba a la derecha
    if os.path.exists(LOGO_INACAP):
        c.setFillColor(WHITE)
        c.roundRect(W - 140, H - 58, 100, 40, 4, stroke=0, fill=1)
        c.drawImage(LOGO_INACAP, W - 135, H - 54, width=90, height=32, preserveAspectRatio=True, mask="auto")
    else:
        c.setFont("Helvetica-Bold", 8.5)
        c.drawRightString(W - 40, H - 33, "INACAP - TI3V42")
        c.setFont("Helvetica", 8.5)
        c.drawRightString(W - 40, H - 51, "Actividad Hito")


def footer(c, pagina):
    c.setStrokeColor(LINE)
    c.setLineWidth(0.7)
    c.line(40, 42, W - 40, 42)
    c.setFillColor(GRAY)
    c.setFont("Helvetica", 7.5)
    c.drawString(40, 29, f"INACAP TI3V42  |  {PROYECTO}  |  {INTEGRANTES}")
    c.drawRightString(W - 40, 29, f"Pagina {pagina} de 3")


def box(c, x, y, w, h, titulo, lineas=None, fill=LIGHT, border=LINE, tcolor=DARK, fs=8.8):
    c.setFillColor(fill)
    c.setStrokeColor(border)
    c.setLineWidth(1.0)
    c.roundRect(x, y, w, h, 6, stroke=1, fill=1)
    c.setFillColor(tcolor)
    c.setFont("Helvetica-Bold", fs)
    c.drawCentredString(x + w / 2, y + h - 16, titulo)
    if lineas:
        c.setFont("Helvetica", fs - 1.2)
        c.setFillColor(DARK)
        yy = y + h - 30
        for ln in lineas:
            c.drawCentredString(x + w / 2, yy, ln)
            yy -= 11.5


def wire(c, x1, y1, x2, y2, color, ancho=1.8):
    c.setStrokeColor(color)
    c.setLineWidth(ancho)
    c.line(x1, y1, x2, y2)


def etiqueta(c, x, y, txt, color=GRAY, fs=7.5, bg=WHITE):
    c.setFont("Helvetica-Bold", fs)
    w = c.stringWidth(txt, "Helvetica-Bold", fs) + 8
    c.setFillColor(bg)
    c.rect(x - w / 2, y - 3.5, w, fs + 5, stroke=0, fill=1)
    c.setFillColor(color)
    c.drawCentredString(x, y, txt)


def arrow(c, x1, y1, x2, y2, color=DARK):
    c.setStrokeColor(color)
    c.setFillColor(color)
    c.setLineWidth(1.6)
    c.line(x1, y1, x2, y2)
    ang = math.atan2(y2 - y1, x2 - x1)
    L = 8
    a1 = ang + math.radians(150)
    a2 = ang - math.radians(150)
    p = c.beginPath()
    p.moveTo(x2, y2)
    p.lineTo(x2 + L * math.cos(a1), y2 + L * math.sin(a1))
    p.lineTo(x2 + L * math.cos(a2), y2 + L * math.sin(a2))
    p.close()
    c.drawPath(p, stroke=0, fill=1)


def tabla(c, x, y_top, widths, filas, header_fill=RED, fs=8.2, rh=19):
    total_w = sum(widths)
    y = y_top
    for i, fila in enumerate(filas):
        y -= rh
        if i == 0:
            c.setFillColor(header_fill)
            c.rect(x, y, total_w, rh, stroke=0, fill=1)
            c.setFillColor(WHITE)
            c.setFont("Helvetica-Bold", fs)
        else:
            if i % 2 == 0:
                c.setFillColor(HexColor("#F8FAFC"))
                c.rect(x, y, total_w, rh, stroke=0, fill=1)
            c.setFillColor(DARK)
            c.setFont("Helvetica", fs)
        c.setStrokeColor(LINE)
        c.setLineWidth(0.5)
        c.rect(x, y, total_w, rh, stroke=1, fill=0)
        cx = x
        for j, celda in enumerate(fila):
            c.drawString(cx + 6, y + 6, str(celda))
            cx += widths[j]
    return y


def chip(c, x, y, w, h, titulo, pins, pin_color=DARK):
    box(c, x, y, w, h, titulo, fill=HexColor("#EEF4FB"), border=BOARDC)
    coords = {}
    n = len(pins)
    step = h / (n + 1)
    for i, p in enumerate(pins):
        py = y + h - step * (i + 1)
        c.setFillColor(pin_color)
        c.circle(x, py, 2.5, stroke=0, fill=1)
        c.setFont("Helvetica-Bold", 7.2)
        c.setFillColor(GRAY)
        c.drawRightString(x - 5, py - 2.5, p)
        coords[p] = (x, py)
    return coords


def stat_block(c, x, y, w, h, pin_names, pin_color=DARK):
    c.setFillColor(BOARDC)
    c.setStrokeColor(HexColor("#08305A"))
    c.setLineWidth(1.2)
    c.roundRect(x, y, w, h, 6, stroke=1, fill=1)
    c.setFillColor(WHITE)
    c.setFont("Helvetica-Bold", 11)
    c.drawCentredString(x + w / 2, y + h / 2 + 6, "Arduino")
    c.drawCentredString(x + w / 2, y + h / 2 - 9, "UNO R3")

    coords = {}
    n = len(pin_names)
    step = h / (n + 1)
    for i, (name, sub) in enumerate(pin_names):
        py = y + h - step * (i + 1)
        c.setStrokeColor(pin_color)
        c.setLineWidth(1.2)
        c.line(x + w, py, x + w + 18, py)
        c.setFillColor(pin_color)
        c.circle(x + w + 18, py, 2.6, stroke=0, fill=1)
        c.setFont("Helvetica-Bold", 8.5)
        c.setFillColor(DARK)
        c.drawString(x + w + 24, py - 3, name)
        if sub:
            c.setFont("Helvetica", 7.0)
            c.setFillColor(GRAY)
            c.drawString(x + w + 24 + c.stringWidth(name, "Helvetica-Bold", 8.5) + 4, py - 3, sub)
        coords[name] = (x + w + 66, py)
    return coords


def conectar(c, p_from, p_to, color, txt=""):
    wire(c, p_from[0], p_from[1], p_to[0], p_to[1], color)
    if txt:
        mx = (p_from[0] + p_to[0]) / 2
        my = (p_from[1] + p_to[1]) / 2
        etiqueta(c, mx, my, txt, color=color, fs=7.5)


def draw_image_fit(c, img_path, x, y, max_w, max_h):
    if not os.path.exists(img_path):
        return
    ir = ImageReader(img_path)
    iw, ih = ir.getSize()
    scale = min(max_w / iw, max_h / ih)
    dw, dh = iw * scale, ih * scale
    dx = x + (max_w - dw) / 2
    dy = y + (max_h - dh) / 2
    c.drawImage(ir, dx, dy, width=dw, height=dh, preserveAspectRatio=True, mask="auto")


# ---------------------------------------------------------------- PAGINA 1
def pagina_1(c):
    header(c, "DIAGRAMA DE HARDWARE", "Actividad Hito  |  Arquitectura general y componentes del sistema")

    # 1. Datos del proyecto (740 -> 638)
    c.setFillColor(DARK)
    c.setFont("Helvetica-Bold", 11.5)
    c.drawString(40, 744, "1. Datos del proyecto")

    c.setFillColor(LIGHT)
    c.setStrokeColor(LINE)
    c.setLineWidth(0.9)
    c.roundRect(40, 642, W - 80, 96, 5, stroke=1, fill=1)
    # Borde izquierdo rojo INACAP
    c.setFillColor(RED)
    c.rect(40, 642, 4, 96, stroke=0, fill=1)

    filas_meta = [
        ("Proyecto: ", PROYECTO),
        ("Asignatura: ", ASIGNATURA + "   |   Docente: " + DOCENTE),
        ("Integrantes: ", INTEGRANTES),
        ("Carrera: ", CARRERA),
        ("Seccion: ", SECCION),
    ]
    yy = 720
    c.setFillColor(DARK)
    for et, val in filas_meta:
        c.setFont("Helvetica-Bold", 8.8)
        c.drawString(54, yy, et)
        c.setFont("Helvetica", 8.8)
        c.drawString(54 + c.stringWidth(et, "Helvetica-Bold", 8.8), yy, val)
        yy -= 16

    # 2. Arquitectura general del sistema (628 -> 340)
    c.setFillColor(DARK)
    c.setFont("Helvetica-Bold", 11.5)
    c.drawString(40, 618, "2. Arquitectura general del sistema (solo Nodo PUERTA)")

    # Cuadro contenedor limpio para arquitectura
    c.setFillColor(HexColor("#FAFBFC"))
    c.setStrokeColor(LINE)
    c.roundRect(40, 345, W - 80, 262, 6, stroke=1, fill=1)

    # Fila superior: App USUARIO -> App ESCANER
    box(c, 70, 520, 185, 68, "App USUARIO",
        ["Kotlin + Android Keystore", "Genera QR dinamico TOTP (30 s)"],
        fill=WHITE, border=BLUE, tcolor=BLUE, fs=9.2)

    box(c, 340, 520, 185, 68, "App ESCANER",
        ["Kotlin + CameraX + ML Kit", "Lectura QR y reconocimiento facial"],
        fill=WHITE, border=BLUE, tcolor=BLUE, fs=9.2)

    arrow(c, 255, 554, 338, 554, ORANGE)
    etiqueta(c, 296, 566, "QR dinamico", ORANGE, fs=7.3, bg=HexColor("#FAFBFC"))

    # Fila inferior: SERVIDOR CENTRAL -> Nodo PUERTA
    box(c, 340, 372, 185, 72, "SERVIDOR CENTRAL",
        ["FastAPI + PostgreSQL (Docker)", "Valida TOTP, rostro y registra log"],
        fill=HexColor("#FEF2F2"), border=RED, tcolor=RED, fs=9.2)

    box(c, 70, 372, 185, 72, "Nodo PUERTA (Actuador)",
        ["Arduino UNO R3 (prototipo)", "Micro Servo SG90 + LEDs verde/rojo"],
        fill=HexColor("#EEF6EE"), border=GREEN, tcolor=GREEN, fs=9.2)

    # App ESCANER -> SERVIDOR CENTRAL
    arrow(c, 432, 520, 432, 446, BLUE)
    etiqueta(c, 432, 483, "HTTP POST /validar y /validar-rostro", BLUE, fs=7.3, bg=HexColor("#FAFBFC"))

    # SERVIDOR CENTRAL -> Nodo PUERTA
    arrow(c, 340, 408, 257, 408, GREEN)
    etiqueta(c, 298, 420, "HTTP /abrir o /denegar", GREEN, fs=7.3, bg=HexColor("#FAFBFC"))

    # 3. Componentes del sistema (322 -> 90)
    c.setFillColor(DARK)
    c.setFont("Helvetica-Bold", 11.5)
    c.drawString(40, 318, "3. Componentes de hardware del sistema")

    filas_comp = [
        ["Componente", "Cant.", "Especificacion tecnica", "Funcion en el proyecto"],
        ["Arduino UNO R3", "1", "ATmega328P, 5 V, 16 MHz", "Controlador del Nodo PUERTA (reemplazo Tinkercad)"],
        ["Micro servo SG90", "1", "0 a 180 grados, 5 V (PWM)", "Acciona la barrera fisica de acceso (0 / 90 grados)"],
        ["LED Verde + LED Rojo", "2", "5 mm, 2 V (D7 y D8)", "Indican acceso aprobado (verde) o denegado (rojo)"],
        ["Resistencias", "2", "220 ohm, 1/4 W", "Limitan la corriente de ambos LEDs hacia GND"],
        ["Protoboard + jumpers", "1", "400 puntos, cables M-M", "Montaje ordenado de pines y riel comun GND"],
    ]
    tabla(c, 40, 306, [120, 38, 152, 205], filas_comp, fs=8.0, rh=20)

    footer(c, 1)


# ---------------------------------------------------------------- PAGINA 2
def pagina_2(c):
    header(c, "NODO PUERTA (ACTUADOR)", "Diagrama esquematico y tabla de conexiones  |  Arduino UNO R3 + SG90 + LEDs")

    c.setFillColor(DARK)
    c.setFont("Helvetica-Bold", 11.5)
    c.drawString(40, 742, "4. Esquema electrico de conexiones (Nodo PUERTA)")

    bx, by, bw, bh = 55, 420, 118, 290
    pins = stat_block(c, bx, by, bw, bh, [
        ("5V", ""), ("GND", ""), ("D9", "(PWM)"), ("D7", ""), ("D8", ""),
    ])

    s = chip(c, 395, 590, 160, 118, "Micro Servo SG90", ["VCC", "GND", "PWM"], pin_color=ORANGE)
    conectar(c, pins["5V"], s["VCC"], REDW, "5V")
    conectar(c, pins["GND"], s["GND"], DARK, "GND")
    conectar(c, pins["D9"], s["PWM"], ORANGE, "PWM D9")

    lv = chip(c, 395, 495, 160, 68, "LED VERDE + R 220 ohm", ["ANODO", "GND"], pin_color=GREEN)
    conectar(c, pins["D7"], lv["ANODO"], GREEN, "D7")

    lr = chip(c, 395, 412, 160, 68, "LED ROJO + R 220 ohm", ["ANODO", "GND"], pin_color=REDW)
    conectar(c, pins["D8"], lr["ANODO"], REDW, "D8")

    # Lectura del circuito con 2 lineas limpias (sin salirse del margen)
    c.setFillColor(LIGHT)
    c.setStrokeColor(LINE)
    c.roundRect(40, 344, W - 80, 48, 5, stroke=1, fill=1)
    c.setFillColor(DARK)
    c.setFont("Helvetica-Bold", 8.5)
    c.drawString(52, 376, "Lectura del circuito:")
    c.setFont("Helvetica", 8.5)
    c.drawString(52, 362, "El pin D9 (PWM) mueve la barrera del servo (0 grados = cerrada, 90 grados = abierta).")
    c.drawString(52, 350, "D7 enciende el LED verde (acceso aprobado) y D8 enciende el LED rojo (acceso denegado).")

    # Tabla de conexiones
    c.setFillColor(DARK)
    c.setFont("Helvetica-Bold", 11.5)
    c.drawString(40, 320, "5. Tabla de conexiones - Nodo PUERTA")
    filas = [
        ["Componente", "Pin componente", "Pin Arduino", "Funcion"],
        ["Servo SG90", "VCC (cable rojo)", "5V", "Alimentacion 5 V"],
        ["Servo SG90", "GND (cable negro)", "GND", "Tierra comun"],
        ["Servo SG90", "PWM (cable verde)", "D9 (PWM)", "Senal de giro 0 / 90 grados"],
        ["LED verde", "Anodo (+)", "D7", "Indicador de acceso aprobado"],
        ["LED verde", "Catodo (-) -> R 220 ohm", "GND (riel -)", "Retorno protegido a tierra"],
        ["LED rojo", "Anodo (+)", "D8", "Indicador de acceso denegado"],
        ["LED rojo", "Catodo (-) -> R 220 ohm", "GND (riel -)", "Retorno protegido a tierra"],
    ]
    y_after = tabla(c, 40, 308, [105, 150, 90, 170], filas, fs=8.0, rh=19)

    # Nota sobre Tinkercad debajo de la tabla sin solaparse
    c.setFillColor(HexColor("#FFF8E1"))
    c.setStrokeColor(HexColor("#D9B100"))
    c.roundRect(40, 62, W - 80, 74, 5, stroke=1, fill=1)
    c.setFillColor(DARK)
    c.setFont("Helvetica-Bold", 9)
    c.drawString(52, 121, "Nota tecnica sobre la simulacion en Tinkercad")
    c.setFont("Helvetica", 8.3)
    c.drawString(52, 106, "Tinkercad Circuits no dispone de modulo ESP32 con WiFi integrado; por ello el prototipo de hardware")
    c.drawString(52, 93, "se implementa y valida con Arduino UNO R3 como reemplazo logico del controlador de puerta.")
    c.drawString(52, 80, "El sistema completo opera mediante la App Escáner (QR + rostro) y el servidor central FastAPI.")

    footer(c, 2)


# ---------------------------------------------------------------- PAGINA 3
def pagina_3(c):
    header(c, "EVIDENCIA EN TINKERCAD", "Montaje real, cableado en protoboard y simulacion verificada (Nodo PUERTA)")

    # Captura 1: circuito limpio
    c.setFillColor(DARK)
    c.setFont("Helvetica-Bold", 11)
    c.drawString(40, 744, "6. Montaje completo del Nodo PUERTA en Tinkercad Circuits")

    c.setFillColor(WHITE)
    c.setStrokeColor(LINE)
    c.setLineWidth(1.0)
    c.roundRect(40, 440, W - 80, 294, 6, stroke=1, fill=1)
    draw_image_fit(c, IMG_TINKERCAD_CIRCUITO, 48, 462, W - 96, 266)
    c.setFillColor(GRAY)
    c.setFont("Helvetica-Oblique", 8.0)
    c.drawCentredString(W / 2, 447, "Figura 1. Cableado completo del Nodo PUERTA en protoboard (SG90 en D9, LED rojo en D8, LED verde en D7 y resistencias 220 ohm).")

    # Captura 2: simulacion + codigo
    c.setFillColor(DARK)
    c.setFont("Helvetica-Bold", 11)
    c.drawString(40, 416, "7. Validacion de codigo C++ y simulacion activa sin errores")

    c.setFillColor(WHITE)
    c.setStrokeColor(LINE)
    c.setLineWidth(1.0)
    c.roundRect(40, 112, W - 80, 294, 6, stroke=1, fill=1)
    draw_image_fit(c, IMG_TINKERCAD_SIM, 48, 134, W - 96, 266)
    c.setFillColor(GRAY)
    c.setFont("Helvetica-Oblique", 8.0)
    c.drawCentredString(W / 2, 119, "Figura 2. Simulacion activa en Tinkercad con codigo C++ de control serial ('A' aprobar / 'D' denegar).")

    # Resumen pie de validacion
    c.setFillColor(HexColor("#ECFDF5"))
    c.setStrokeColor(GREEN)
    c.roundRect(40, 56, W - 80, 42, 5, stroke=1, fill=1)
    c.setFillColor(GREEN)
    c.setFont("Helvetica-Bold", 8.8)
    c.drawString(52, 83, "Validacion completada:")
    c.setFillColor(DARK)
    c.setFont("Helvetica", 8.3)
    c.drawString(52, 68, "Circuito 'Nodo PUERTA - Control de Acceso IoT' compilado y simulado en Tinkercad sin errores electricos ni de codigo.")

    footer(c, 3)


def main():
    c = canvas.Canvas(SALIDA, pagesize=A4)
    c.setTitle("Diagrama de hardware - Control de Acceso IoT (INACAP)")
    c.setAuthor(INTEGRANTES)
    c.setSubject("Actividad Hito - Aplicaciones Moviles para IoT (TI3V42)")
    pagina_1(c)
    c.showPage()
    pagina_2(c)
    c.showPage()
    pagina_3(c)
    c.showPage()
    c.save()
    print("PDF generado:", SALIDA, "bytes:", os.path.getsize(SALIDA))


if __name__ == "__main__":
    main()
