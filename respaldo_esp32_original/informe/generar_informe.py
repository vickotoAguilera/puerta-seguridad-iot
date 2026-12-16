# -*- coding: utf-8 -*-
"""Genera el informe ES1 (Aplicaciones Móviles para IoT - TI3V42) en estilo institucional INACAP.

Produce tres salidas sincronizadas en la carpeta informe/:
1. Informe_ES1_Control_Acceso_IoT.html (editor interactivo estilo SARMAT/INACAP con barra de herramientas)
2. Informe_ES1_Control_Acceso_IoT.pdf  (exportación directa lista para lectura/entrega)
3. Informe_ES1_Control_Acceso_IoT.docx (documento Word con el mismo diseño, colores y figuras)

Uso: python informe/generar_informe.py
"""
import base64
import os
import subprocess
import docx
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import parse_xml
from docx.oxml.ns import nsdecls, qn

BASE = os.path.dirname(os.path.abspath(__file__))
LOGO_PATH = os.path.join(BASE, "assets", "logo_inacap.jpg")
FIGURAS = os.path.join(BASE, "figuras")
SALIDA_DOCX = os.path.join(BASE, "Informe_ES1_Control_Acceso_IoT.docx")
SALIDA_HTML = os.path.join(BASE, "Informe_ES1_Control_Acceso_IoT.html")
SALIDA_PDF = os.path.join(BASE, "Informe_ES1_Control_Acceso_IoT.pdf")

# Si existe el informe de referencia en proyecto integrado, reutiliza su logo base64 exacto
REF_HTML = r"c:\Users\Vickoto\Desktop\proyecto integrado\informe\Informe_E1_nuam.html"
LOGO_B64 = ""
if os.path.exists(REF_HTML):
    with open(REF_HTML, "r", encoding="utf-8") as f:
        txt = f.read()
    marker = "data:image/jpeg;base64,"
    idx = txt.find(marker)
    if idx != -1:
        end = txt.find(")", idx)
        LOGO_B64 = txt[idx + len(marker):end]

if not LOGO_B64 and os.path.exists(LOGO_PATH):
    with open(LOGO_PATH, "rb") as f:
        LOGO_B64 = base64.b64encode(f.read()).decode("ascii")

# Colores institucionales estilo SARMAT / INACAP (idénticos a proyecto integrado)
ROJO = RGBColor(0xE3, 0x06, 0x13)      # #e30613
OSCURO = RGBColor(0x14, 0x14, 0x14)    # #141414
TEXTO = RGBColor(0x3C, 0x3C, 0x3C)     # #3c3c3c
GRIS = RGBColor(0x64, 0x64, 0x64)      # #646464
BLANCO = RGBColor(0xFF, 0xFF, 0xFF)
FUENTE = "Arial"

AUTORES = ["Víctor Aguilera", "Brayan Castillo"]
DOCENTE = "Emilio Gonzalo Soto Rojas"
CARRERA = "Analista Programador"
ASIGNATURA = "Aplicaciones Móviles para IoT (TI3V42)"
SECCION = "2026/P TI3V42/V-FB50-N4-P14-C1/V Santiago Sur FB5"
INSTITUCION = "INACAP – Sede Santiago Sur (Escuela de Informática y Telecomunicaciones)"
PROYECTO = "Sistema de Control de Acceso Físico Inteligente Híbrido"
FECHA_ENTREGA = "Octubre de 2026"
PIE_PAGINA = "INACAP - Aplicaciones Móviles para IoT (TI3V42) – Evaluación Sumativa 1"


# ==============================================================================
# 1. GENERACIÓN DEL INFORME INTERACTIVO HTML (ESTILO PROYECTO INTEGRADO / INACAP)
# ==============================================================================
HTML_CONTENT = f"""<!DOCTYPE html>
<html lang="es" data-rev="1">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Informe Evaluación Sumativa 1 - {PROYECTO}</title>
<style>
:root{{--red:#e30613;--dark:#141414;--ink:#3c3c3c;--bar:#1f2937;--bg:#e9ebee;--sup:#fff3bf;--supink:#7a5b00}}
*{{box-sizing:border-box}}
html,body,*{{-webkit-print-color-adjust:exact;print-color-adjust:exact;}}
body{{margin:0;background:var(--bg);color:var(--ink);font:11pt/1.55 Helvetica,Arial,sans-serif}}
/* ---------- barra de herramientas (solo pantalla) ---------- */
#bar{{position:sticky;top:0;z-index:20;background:var(--bar);color:#fff;display:flex;flex-wrap:wrap;gap:6px;align-items:center;padding:8px 12px;font:13px system-ui,Segoe UI,sans-serif}}
#bar button,#bar label.btn{{background:#374151;color:#fff;border:1px solid #4b5563;border-radius:6px;padding:6px 10px;cursor:pointer;font:inherit}}
#bar button:hover,#bar label.btn:hover{{background:#4b5563}}
#bar button.primary{{background:var(--red);border-color:var(--red)}}
#bar .sep{{width:1px;height:22px;background:#4b5563;margin:0 4px}}
#bar label.chk{{display:flex;gap:4px;align-items:center;cursor:pointer}}
#status{{margin-left:auto;opacity:.85}}
#status.dirty{{color:#fcd34d;font-weight:600}}
/* ---------- hoja (estilo informe SARMAT / INACAP) ---------- */
.sheet{{width:210mm;max-width:100%;margin:18px auto;background:#fff;padding:0 20mm 20mm;box-shadow:0 2px 12px rgba(0,0,0,.18)}}
.pg h1{{font:700 14pt/1.15 Helvetica,Arial,sans-serif;color:var(--red);margin:16px 0 8px;break-after:avoid}}
.pg h2{{font:700 11pt/1.35 Helvetica,Arial,sans-serif;color:var(--dark);margin:12px 0 4px;padding-left:2.2em;break-after:avoid}}
.pg p{{margin:5px 0;text-indent:2.2em;text-align:justify}}
.pg li{{margin:2.5px 0;text-align:justify}}
.pg ul,.pg ol{{margin:5px 0 5px 22px;padding:0}}
.pg table{{border-collapse:collapse;width:100%;margin:6px 0;font:8.6pt/1.28 Helvetica,Arial,sans-serif}}
.pg th,.pg td{{border:.1mm solid #cfcfcf;padding:4px 6px;vertical-align:top;text-align:left}}
.pg th{{background:var(--dark);color:#fff;font-weight:700}}
.pg tr:nth-child(even) td{{background:#f0f0f0}}
.pg table.ids td:first-child,.pg table.ids th:first-child{{white-space:nowrap;font-weight:700}}
.pg tr{{break-inside:avoid}}
.pg .small{{font-size:9pt;color:#555;text-indent:0}}
.pg figure{{margin:8px 0 10px;text-align:center;break-inside:avoid}}
.pg figure img{{max-width:100%;max-height:66mm;border:.2mm solid #cfcfcf;border-radius:4px;display:block;margin:3px auto}}
.pg figcaption{{font:8.6pt/1.3 Helvetica,Arial,sans-serif;color:#444;text-align:left;margin-top:3px;text-indent:0}}
.pg pre.code{{background:#f6f7f9;border:.2mm solid #cfcfcf;border-left:1mm solid var(--red);border-radius:3px;padding:6px 9px;font:8.3pt/1.3 Consolas,monospace;white-space:pre-wrap;margin:5px 0;break-inside:avoid;text-indent:0}}
.cover{{position:relative;width:210mm;height:296mm;margin:0 -20mm;padding:20mm;break-after:page;overflow:hidden}}
.cover::before{{content:"";position:absolute;left:0;top:0;width:100%;height:3mm;background:var(--red)}}
.cover .logo-big{{position:absolute;top:15mm;right:20mm;width:40mm;height:13.65mm;background:url(data:image/jpeg;base64,{LOGO_B64}) no-repeat center/contain}}
.cover .block{{position:absolute;left:20mm;right:20mm;top:92mm}}
.cover .tit{{font:700 24pt/1.15 Helvetica,Arial,sans-serif;color:var(--dark);margin:0 0 16px}}
.cover .sub{{font:13.5pt/1.28 Helvetica,Arial,sans-serif;color:#282828;margin:0;text-indent:0;text-align:left}}
.cover .rule{{width:60mm;height:.8mm;background:var(--red);margin:14px 0 20px}}
.cover .meta p{{font:10pt/1.5 Helvetica,Arial,sans-serif;color:#282828;margin:0 0 9px;text-indent:0;text-align:left}}
#tocwrap{{break-after:page}}
#tocwrap h1{{font:700 16pt Helvetica,Arial,sans-serif;color:var(--red);margin:0 0 10px;padding-bottom:6px;border-bottom:.5mm solid var(--red)}}
#toc{{list-style:none;margin:16px 0;padding:0}}
#toc li{{display:flex;align-items:baseline;gap:4px;font:700 10.5pt/1.6 Helvetica,Arial,sans-serif;color:var(--dark);padding:5px 0}}
#toc .d{{flex:1;border-bottom:1px dotted #bbb;transform:translateY(-3px)}}
#toc .n{{min-width:14mm;text-align:right}}
.sec{{position:relative;margin-top:6px}}
.sec::before{{content:attr(data-meta);display:block;font:11px system-ui,Segoe UI,sans-serif;color:#6b7280;text-align:right}}
.body:focus{{outline:2px solid #fecaca;outline-offset:6px}}
.sup{{background:var(--sup);color:var(--supink);padding:0 3px;border-radius:3px;font-weight:600}}
#anexo{{display:none}}
body.show-hist #anexo{{display:block}}
#measure{{position:absolute;left:-99999px;top:0;width:170mm;visibility:hidden}}
/* ---------- panel historial y modal ---------- */
#drawer{{position:fixed;top:0;right:0;width:min(520px,100%);height:100%;background:#fff;z-index:30;box-shadow:-4px 0 18px rgba(0,0,0,.3);transform:translateX(105%);transition:transform .2s;overflow:auto;padding:16px;font:13px system-ui,Segoe UI,sans-serif}}
#drawer.open{{transform:none}}
#drawer h2{{font:700 16px system-ui;color:#1d1d1f;margin:0 0 8px}}
#drawer table{{font-size:12px;width:100%;border-collapse:collapse}}
#drawer th,#drawer td{{border:1px solid #d1d5db;padding:3px 6px;text-align:left}}
#modal{{position:fixed;inset:0;background:rgba(0,0,0,.5);z-index:40;display:none;align-items:center;justify-content:center;font:13px system-ui,Segoe UI,sans-serif}}
#modal.open{{display:flex}}
#modal .box{{background:#fff;border-radius:10px;width:min(900px,95%);max-height:90vh;overflow:auto;padding:18px;color:#1d1d1f}}
#modal .cmp{{display:grid;grid-template-columns:1fr 1fr;gap:8px;margin:6px 0 14px}}
#modal pre{{white-space:pre-wrap;background:#f6f7f9;border:1px solid #e1e4e8;border-radius:6px;padding:8px;margin:0;max-height:160px;overflow:auto;font:12px/1.4 system-ui}}
#modal button{{padding:6px 12px;border-radius:6px;border:1px solid #9ca3af;background:#f3f4f6;cursor:pointer}}
#modal button.primary{{background:var(--red);color:#fff;border-color:var(--red)}}
/* ---------- impresión / PDF ---------- */
@page{{size:A4;margin:22mm 20mm 16mm 20mm;
  @top-right{{-webkit-print-color-adjust:exact;print-color-adjust:exact;content:"";background:url(data:image/jpeg;base64,{LOGO_B64}) no-repeat right 5mm/auto 7mm}}
  @bottom-left{{-webkit-print-color-adjust:exact;print-color-adjust:exact;content:"INACAP - Aplicaciones Móviles para IoT (TI3V42) \\2013  Evaluación Sumativa 1";width:75%;border-top:.5mm solid #e30613;padding-top:3mm;vertical-align:top;font:8pt Helvetica,Arial,sans-serif;color:#646464}}
  @bottom-right{{-webkit-print-color-adjust:exact;print-color-adjust:exact;content:"Página " counter(page);width:25%;border-top:.5mm solid #e30613;padding-top:3mm;vertical-align:top;text-align:right;font:8pt Helvetica,Arial,sans-serif;color:#646464}}}}
@page :first{{
  margin-top:40mm;
  @top-left-corner{{-webkit-print-color-adjust:exact;print-color-adjust:exact;content:"";background:linear-gradient(#e30613 0 3mm,transparent 3mm)}}
  @top-left{{-webkit-print-color-adjust:exact;print-color-adjust:exact;content:"";background:linear-gradient(#e30613 0 3mm,transparent 3mm)}}
  @top-center{{-webkit-print-color-adjust:exact;print-color-adjust:exact;content:"";background:linear-gradient(#e30613 0 3mm,transparent 3mm)}}
  @top-right{{-webkit-print-color-adjust:exact;print-color-adjust:exact;content:"";background:url(data:image/jpeg;base64,{LOGO_B64}) no-repeat right 15mm/auto 13.65mm,linear-gradient(#e30613 0 3mm,transparent 3mm)}}
  @top-right-corner{{-webkit-print-color-adjust:exact;print-color-adjust:exact;content:"";background:linear-gradient(#e30613 0 3mm,transparent 3mm)}}
  @bottom-left-corner{{-webkit-print-color-adjust:exact;print-color-adjust:exact;content:"";background:linear-gradient(transparent 6mm,#e30613 6mm)}}
  @bottom-left{{-webkit-print-color-adjust:exact;print-color-adjust:exact;content:"";width:auto;border:0;padding:0;background:linear-gradient(transparent 6mm,#e30613 6mm)}}
  @bottom-center{{-webkit-print-color-adjust:exact;print-color-adjust:exact;content:"INACAP - Aplicaciones Móviles para IoT (TI3V42) \\2014  Evaluación Sumativa 1";width:100%;border:0;padding:0 0 3.5mm;vertical-align:bottom;text-align:center;font:8pt Helvetica,Arial,sans-serif;color:#fff;background:linear-gradient(transparent 6mm,#e30613 6mm)}}
  @bottom-right{{-webkit-print-color-adjust:exact;print-color-adjust:exact;content:"";width:auto;border:0;padding:0;background:linear-gradient(transparent 6mm,#e30613 6mm)}}
  @bottom-right-corner{{-webkit-print-color-adjust:exact;print-color-adjust:exact;content:"";background:linear-gradient(transparent 6mm,#e30613 6mm)}}
}}
@media print{{
  body{{background:#fff}}
  #bar,#drawer,#modal,.sec::before{{display:none!important}}
  .sheet{{box-shadow:none;margin:0;padding:0;width:auto}}
  .cover{{width:auto;height:235mm;margin:0;padding:0}}
  .cover::before{{display:none}}
  .cover .logo-big{{display:none}}
  .cover .block{{left:0;right:0;top:52mm}}
  .sec.np,#anexo.np{{break-before:page}}
  .body:focus{{outline:none}}
  .sup{{background:none;color:inherit;font-weight:inherit;padding:0}}
  body.hide-sup .sup{{display:none}}
}}
.sec.np{{margin-top:0}}
</style>
</head>
<body>
<div id="bar">
  <button class="primary" id="b-save" title="Descarga una copia nueva de este HTML con tus cambios">💾 Guardar</button>
  <button id="b-pdf" title="Abre la impresión: elige 'Guardar como PDF'">📄 Exportar PDF</button>
  <label class="btn" title="Une los cambios de otra copia del informe">⤵ Importar cambios<input id="f-import" type="file" accept=".html,text/html" hidden></label>
  <button id="b-hist">🕘 Historial</button>
  <span class="sep"></span>
  <button data-cmd="bold"><b>N</b></button>
  <button data-cmd="italic"><i>K</i></button>
  <button id="b-sup" title="Inserta una marca [Supuesto]">＋ [Supuesto]</button>
  <span class="sep"></span>
  <label class="chk"><input type="checkbox" id="c-hide"> Ocultar [Supuesto] en el PDF</label>
  <label class="chk"><input type="checkbox" id="c-hist"> Control de versiones en el PDF</label>
  <span class="tip" style="font-size:12px;opacity:.8" title="Si faltan el logo o las franjas en el PDF, en el cuadro de impresión abre Más ajustes y marca Gráficos de fondo">PDF: marca «Gráficos de fondo» si falta el logo</span>
  <span id="status">Sin cambios</span>
</div>

<aside id="drawer"><button id="b-close" style="float:right">✕</button><h2>Historial de cambios</h2><p class="small">Se registra al presionar Guardar. Cada sección lleva versión, autor y fecha.</p><div id="hist-list"></div></aside>
<div id="modal"></div>

<main class="sheet pg">

<!-- ================= PORTADA ================= -->
<section class="sec" id="sec-s0" data-id="s0" data-t="Portada" data-v="1" data-by="Víctor Aguilera y Brayan Castillo" data-at="2026-10-30T17:00:00.000Z"><div class="body">
<div class="cover">
  <div class="logo-big"></div>
  <div class="block">
    <h1 class="tit">INFORME EVALUACIÓN SUMATIVA 1<br>SISTEMA DE CONTROL DE ACCESO FÍSICO INTELIGENTE HÍBRIDO</h1>
    <p class="sub">Unidad 1: Introducción a IoT y Smart Devices. Prototipo IoT con dos microcontroladores ESP32, sensores, actuadores y comunicación inalámbrica WiFi.</p>
    <div class="rule"></div>
    <div class="meta">
      <p><b>Docente:</b> {DOCENTE}</p>
      <p><b>Carrera:</b> {CARRERA}</p>
      <p><b>Asignatura:</b> {ASIGNATURA}</p>
      <p><b>Sección:</b> {SECCION}</p>
      <p><b>Equipo de Desarrollo:</b> {" | ".join(AUTORES)}</p>
      <p><b>Institución:</b> {INSTITUCION}</p>
      <p><b>Fecha de entrega:</b> {FECHA_ENTREGA}</p>
    </div>
  </div>
</div>
</div></section>

<div id="tocwrap"><h1>Índice de Contenidos</h1><ul id="toc"></ul></div>

<!-- ================= 1 ================= -->
<section class="sec np" id="sec-s1" data-id="s1" data-t="1. Introducción y problemática" data-v="1" data-by="Víctor Aguilera y Brayan Castillo" data-at="2026-10-30T17:00:00.000Z"><div class="body">
<h1>1. Introducción y problemática</h1>
<p>El control de acceso físico en instalaciones corporativas, laboratorios y salas de servidores enfrenta dos problemáticas operacionales y de seguridad recurrentes: la <b>suplantación de identidad</b> mediante tarjetas o credenciales estáticas que pueden extraviarse, fotografiarse o prestarse entre terceros, y la <b>indisponibilidad del acceso</b> cuando falla el lector biométrico principal, el trabajador no porta su credencial física o se degrada la iluminación ambiental.</p>
<p>El presente informe documenta el diseño, construcción, programación y validación experimental del prototipo del <b>{PROYECTO}</b>, desarrollado en el marco de la asignatura <b>{ASIGNATURA}</b>. La solución implementa una arquitectura distribuida compuesta por <b>dos microcontroladores ESP32</b> interconectados por red inalámbrica WiFi con un servidor central y aplicaciones móviles nativas en Kotlin.</p>
<p>En la capa física IoT, el primer microcontrolador (<b>Nodo SENSOR</b>) detecta de manera autónoma la presencia de una persona frente al acceso mediante un transductor ultrasónico HC-SR04 y transmite el evento por WiFi mediante peticiones HTTP POST en formato JSON. El segundo microcontrolador (<b>Nodo PUERTA</b>) recibe las órdenes de autorización o rechazo desde el servidor por WiFi (rutas HTTP <code>/abrir</code>, <code>/denegar</code> y <code>/estado</code>) o por comunicación serial (<code>A</code> / <code>D</code>), accionando un servomotor SG90 que gobierna la barrera física y los indicadores luminosos LED de estado.</p>
<p><b>Nota de arquitectura:</b> los dos ESP32 son nodos de campo (uno <i>sensa</i> y el otro <i>actúa</i>); ninguno captura rostros ni códigos QR. La verificación de identidad se realiza en el teléfono Escáner (Kotlin + CameraX), que captura el rostro del trabajador y, si no logra reconocerlo, habilita el modo de lectura de QR dinámico. Ambos datos se envían por WiFi al servidor central, que los contrasta con la base de datos y ordena al Nodo PUERTA abrir o denegar el acceso.</p>
</div></section>

<!-- ================= 2 ================= -->
<section class="sec np" id="sec-s2" data-id="s2" data-t="2. Propuestas evaluadas y justificación" data-v="1" data-by="Víctor Aguilera y Brayan Castillo" data-at="2026-10-30T17:00:00.000Z"><div class="body">
<h1>2. Propuestas evaluadas y justificación</h1>
<p>Durante la etapa inicial de definición de la problemática, el equipo planteó tres ideas de proyecto IoT con comunicación inalámbrica WiFi, y las contrastó según su alcance funcional, la interacción entre sensores y actuadores y los criterios de la rúbrica de la evaluación.</p>
<table>
<tr><th>Idea evaluada</th><th>Descripción</th><th>Componentes proyectados</th><th>Limitación identificada</th></tr>
<tr><td><b>1. Estación de monitoreo ambiental para servidores</b></td><td>Lectura continua de temperatura y humedad en salas de servidores, con envío de los datos a un panel.</td><td>ESP32, sensor DHT22, Firebase y panel web en Next.js.</td><td>Sin actuadores ni interacción directa con el usuario; su lógica es lineal (lectura periódica y envío pasivo de telemetría).</td></tr>
<tr><td><b>2. Sistema de alerta temprana e intrusión perimetral</b></td><td>Red de seguridad que detecta movimientos no autorizados en horarios restringidos y notifica al celular.</td><td>ESP32, sensores PIR, sensores magnéticos de puerta y notificaciones Push.</td><td>Sistema reactivo estándar; solo notifica, no controla un actuador electromecánico ni valida la identidad de las personas.</td></tr>
<tr><td><b>3. Control de acceso físico inteligente con visor facial (Seleccionada)</b></td><td>Puerta o torniquete automatizado que valida la identidad de la persona mediante su rostro (visto por un celular) o, como alternativa, con un QR dinámico desde su propio teléfono.</td><td>Dos microcontroladores ESP32 con WiFi (sensor HC-SR04, y servo SG90 con LEDs), API Python en Docker, base de datos y apps móviles en Kotlin.</td><td>Mayor complejidad de integración; por eso se acota la primera fase a la capa IoT y a la maqueta funcional.</td></tr>
</table>
<h2>2.1 Comparación frente a los criterios de la rúbrica</h2>
<p>La siguiente matriz resume la valoración del equipo sobre qué tan bien permite cada idea demostrar los criterios evaluados (Bajo = apenas se puede demostrar; Medio = se demuestra de forma parcial; Alto = se demuestra de forma completa).</p>
<table>
<tr><th>Criterio de la rúbrica</th><th>Idea 1: Monitoreo ambiental</th><th>Idea 2: Alerta de intrusión</th><th>Idea 3: Acceso con visor facial</th></tr>
<tr><td><b>1.1.1.1 Descripción de componentes</b></td><td>Medio: pocos componentes distintos.</td><td>Medio: sensores y notificación.</td><td>Alto: sensor, actuador, módulos inalámbricos, apps y servidor.</td></tr>
<tr><td><b>1.1.2.2 Brechas de seguridad</b></td><td>Bajo: solo exposición de telemetría.</td><td>Medio: red y notificaciones.</td><td>Alto: biometría, QR, red WiFi, firmware y acceso físico.</td></tr>
<tr><td><b>1.1.3.3 Integración de sensores y actuadores</b></td><td>Bajo: solo sensores, sin actuadores.</td><td>Medio: sensores y alerta, sin actuador electromecánico.</td><td>Alto: sensor ultrasónico, servomotor y LEDs trabajando en conjunto.</td></tr>
<tr><td><b>1.1.3.4 Programación de tareas autónomas</b></td><td>Bajo: lectura y envío periódico.</td><td>Medio: detección y aviso.</td><td>Alto: detección por cambio de estado y máquina de estados de la puerta.</td></tr>
<tr><td><b>1.1.4.5 Lectura inalámbrica de sensores</b></td><td>Alto: es su función principal.</td><td>Alto: eventos de los sensores.</td><td>Alto: el nodo sensor informa la presencia por el enlace inalámbrico.</td></tr>
<tr><td><b>1.1.4.6 Escritura inalámbrica a actuadores</b></td><td>Bajo: no tiene actuadores.</td><td>Bajo: solo notificaciones.</td><td>Alto: la orden de abrir o denegar llega por el enlace y mueve el servo y los LEDs.</td></tr>
</table>
<h2>2.2 Por qué se eligió el control de acceso con visor facial</h2>
<ul>
<li><b>Cubre los seis criterios de la rúbrica:</b> es la única idea que combina sensores, actuadores electromecánicos y comunicación inalámbrica en ambos sentidos (lectura del sensor y escritura al actuador), lo que permite demostrar cada criterio con evidencia real.</li>
<li><b>Mayor superficie de análisis de seguridad:</b> al involucrar rostros, códigos QR, red WiFi, firmware y acceso físico, permite identificar y mitigar brechas concretas con lenguaje técnico, en lugar de riesgos genéricos.</li>
<li><b>Arquitectura distribuida:</b> Desacopla las responsabilidades del sistema. Los dos microcontroladores ESP32 operan exclusivamente como nodos de campo para sensado y actuación física (no capturan ni procesan rostros ni QR), mientras que el procesamiento biométrico, la validación criptográfica y la persistencia residirán protegidos en un servidor central contenedorizado (Docker) en las etapas posteriores.</li>
<li><b>Aplicación práctica de la Tríada CID:</b> Garantiza la <i>Confidencialidad</i> al almacenar únicamente vectores matemáticos (embeddings faciales) en lugar de fotografías crudas (en cumplimiento de la Ley N° 21.719 sobre protección de datos personales); asegura la <i>Integridad</i> mediante tokens dinámicos TOTP de 30 segundos generados con <code>Android Keystore</code> que impiden la reutilización de capturas de pantalla; y preserva la <i>Disponibilidad</i> mediante el mecanismo híbrido rostro + QR dinámico.</li>
<li><b>Mitigación del factor humano:</b> Reduce la fricción operativa y la ansiedad tecnológica del trabajador cuando falla la lectura facial por condiciones de luz, ofreciendo una vía de contingencia inmediata desde su teléfono móvil.</li>
<li><b>Continuidad con el proyecto final:</b> es una base que crece con las unidades siguientes (apps Kotlin, servidor y base de datos) sin tener que cambiar de idea.</li>
</ul>
</div></section>

<!-- ================= 3 ================= -->
<section class="sec np" id="sec-s3" data-id="s3" data-t="3. Componentes utilizados" data-v="1" data-by="Víctor Aguilera y Brayan Castillo" data-at="2026-10-30T17:00:00.000Z"><div class="body">
<h1>3. Componentes utilizados</h1>
<p>La siguiente tabla identifica con precisión cada uno de los componentes de hardware, red y software que integran la solución, detallando su rol dentro del sistema y sus especificaciones técnicas de hoja de datos (datasheet).</p>
<table>
<tr><th>Componente</th><th>Función en el sistema</th><th>Características y especificaciones técnicas</th></tr>
<tr><td><b>Microcontrolador ESP32 DevKit C V4 (x2 unidades)</b></td><td>Cerebro de cada nodo IoT: el Nodo #1 procesa el sensor de entrada y el Nodo #2 gobierna la barrera y los LEDs de estado. No participan en la captura ni validación de rostro o QR.</td><td>SoC Xtensa Dual-Core LX6 de 32 bits a 240 MHz; 520 KB SRAM; 4 MB Flash; Wi-Fi 802.11 b/g/n (2,4 GHz) y Bluetooth 4.2/BLE integrados; tensión lógica de 3,3 V; alimentación 5 V por USB/VIN; periféricos PWM por hardware, ADC, UART, SPI e I2C.</td></tr>
<tr><td><b>Sensor ultrasónico HC-SR04</b></td><td>Detecta de forma no invasiva la presencia y distancia de un usuario frente al tótem de acceso (Nodo SENSOR).</td><td>Tensión de operación: 5 V DC; corriente de trabajo: 15 mA; frecuencia acústica: 40 kHz; rango de medición: 2 cm a 400 cm; resolución: ±0,3 cm; ángulo efectivo: &lt; 15°; disparo por pulso TTL de 10 µs en pin TRIG y lectura de ancho de pulso en pin ECHO.</td></tr>
<tr><td><b>Micro servomotor SG90</b></td><td>Actuador electromecánico encargado de levantar (90°) y bajar (0°) el brazo de la barrera del torniquete (Nodo PUERTA).</td><td>Voltaje de operación: 4,8 V – 6,0 V DC; torque de retención: 1,8 kg·cm (a 4,8 V); velocidad de giro: 0,1 s / 60°; rango angular: 0° a 180°; control por modulación de ancho de pulso (PWM) a 50 Hz (periodo de 20 ms, pulso útil de 500 µs a 2400 µs).</td></tr>
<tr><td><b>Diodos LED (verde y rojo) + LED testigo</b></td><td>Actuadores ópticos de retroalimentación visual: verde indica acceso autorizado, rojo indica acceso denegado y el LED del nodo sensor indica presencia activa.</td><td>Encapsulado difuso de 5 mm; tensión directa (Vf): ~2,0 V (rojo) y ~2,2 V (verde); corriente nominal de operación: 10–15 mA; respuesta instantánea controlada por salida digital GPIO a 3,3 V.</td></tr>
<tr><td><b>Resistencias axiales de 220 Ω (x2)</b></td><td>Limitan la corriente que circula desde los pines GPIO26 y GPIO27 del ESP32 hacia los diodos LED para proteger el microcontrolador.</td><td>Resistencia de película de carbón de 220 Ω, potencia nominal de 1/4 W (0,25 W), tolerancia ±5 %. Según la Ley de Ohm: <i>I = (3,3 V − 2,0 V) / 220 Ω ≈ 5,9 mA</i> (dentro del margen seguro de 12 mA por pin GPIO del ESP32).</td></tr>
<tr><td><b>Router Wi-Fi LAN</b></td><td>Provee la red inalámbrica local que interconecta ambos ESP32 con el servidor central y los teléfonos móviles.</td><td>Estándar IEEE 802.11n/ac en banda de 2,4 GHz compatible con la radio del ESP32; direccionamiento IPv4 por DHCP; cifrado WPA2-PSK; operación íntegra en LAN sin requerir salida a Internet.</td></tr>
<tr><td><b>Servidor Central (PC / Laptop con Docker)</b></td><td>Orquesta la validación de identidad, consulta la base de datos y envía las órdenes HTTP al Nodo PUERTA.</td><td>Entorno <code>docker-compose</code> con contenedor API REST en Python (FastAPI/Django) y motor relacional PostgreSQL/MySQL; procesamiento de vectores biométricos y verificación de códigos TOTP.</td></tr>
<tr><td><b>Dispositivo Móvil 1: Escáner / Tótem</b></td><td>Terminal fijo ubicado en la entrada de la maqueta. Captura primero el rostro del trabajador y, si no es reconocido, cambia al modo lector de código QR; en ambos casos envía el dato al servidor.</td><td>Smartphone/Tablet Android ejecutando aplicación nativa en Kotlin con API <code>CameraX</code>. La cámara permanece en reposo y se activa únicamente cuando el Nodo SENSOR informa presencia, lo que reduce el consumo de batería y evita captar imágenes de forma permanente (Ley N° 21.719). Incluye cliente HTTP hacia el servidor central.</td></tr>
<tr><td><b>Dispositivo Móvil 2: App Usuario</b></td><td>Dispositivo personal del trabajador que genera la credencial temporal en caso de contingencia biométrica.</td><td>Smartphone Android con aplicación nativa en Kotlin; almacenamiento criptográfico respaldado por hardware mediante <code>Android Keystore</code> para generar códigos QR dinámicos TOTP cada 30 segundos.</td></tr>
<tr><td><b>Protoboard, cables Dupont y cartón rígido</b></td><td>Interconexión eléctrica sin soldadura y estructura física de la maqueta del torniquete a escala.</td><td>Placa de pruebas de 400/830 puntos con buses de alimentación laterales; conductores jumper Macho-Macho y Macho-Hembra AWG 22; cartón estructural de alta densidad.</td></tr>
</table>
<figure>
  <img src="figuras/fig_arquitectura.png" alt="Arquitectura distribuida del sistema">
  <figcaption><b>Figura 1.</b> Arquitectura general distribuida del Sistema de Control de Acceso Físico Inteligente Híbrido. El Nodo SENSOR y el Nodo PUERTA se comunican por WiFi con el servidor central dockerizado.</figcaption>
</figure>
</div></section>

<!-- ================= 4 ================= -->
<section class="sec np" id="sec-s4" data-id="s4" data-t="4. Análisis de brechas de seguridad" data-v="1" data-by="Víctor Aguilera y Brayan Castillo" data-at="2026-10-30T17:00:00.000Z"><div class="body">
<h1>4. Análisis de brechas de seguridad</h1>
<p>Se efectuó un levantamiento técnico de las vulnerabilidades y brechas de seguridad presentes en el prototipo IoT a través de sus cuatro capas (hardware de campo, red inalámbrica, servidor central y aplicaciones móviles), utilizando la taxonomía <b>OWASP Top 10 Internet of Things (IoT)</b>, la norma <b>ISO/IEC 27001</b> y la <b>Ley N° 21.719</b>.</p>
<table>
<tr><th>ID / Brecha identificada</th><th>Descripción técnica de la vulnerabilidad</th><th>Impacto CID</th><th>Mitigación técnica propuesta (Estándar OT / IoT)</th></tr>
<tr><td><b>BS-01. Endpoints HTTP sin autenticación en el ESP32</b><br><span class="small">(OWASP IoT I1 / I2)</span></td><td>El servidor web embebido en el Nodo PUERTA expone las rutas <code>/abrir</code> y <code>/denegar</code> en el puerto TCP 80 sin exigir credenciales, permitiendo que cualquier host dentro del segmento LAN invoque la apertura no autorizada de la barrera.</td><td>Integridad y Disponibilidad</td><td>Incluir cabecera <code>Authorization: Bearer &lt;HMAC-SHA256&gt;</code> firmada con secreto compartido y validación estricta de la IP de origen del servidor central; migrar a TLS mutuo (mTLS) en producción.</td></tr>
<tr><td><b>BS-02. Transmisión inalámbrica en texto plano (HTTP)</b><br><span class="small">(OWASP IoT I7)</span></td><td>El tráfico entre ambos nodos ESP32 y el servidor viaja sobre HTTP sin cifrado de capa de transporte, quedando expuesto a captura de paquetes (sniffing con Wireshark) y ataques de repetición (replay attack).</td><td>Confidencialidad e Integridad</td><td>Implementar HTTPS mediante <code>WiFiClientSecure</code> (TLS 1.2/1.3) e incorporar un <code>nonce</code> incremental junto a una marca de tiempo (timestamp) con ventana de expiración de 5 segundos por orden.</td></tr>
<tr><td><b>BS-03. Suplantación de identidad en red local (ARP Spoofing / MITM)</b><br><span class="small">(OWASP IoT I7)</span></td><td>Un atacante conectado al mismo WiFi podría envenenar las tablas ARP para interceptar el evento JSON del Nodo SENSOR o suplantar la respuesta del servidor central hacia el Nodo PUERTA.</td><td>Integridad</td><td>Aislar los microcontroladores en una VLAN exclusiva para dispositivos IoT/OT con reglas de firewall que solo permitan tráfico hacia la IP del servidor, habilitando Dynamic ARP Inspection (DAI) y fijación de certificados (Certificate Pinning).</td></tr>
<tr><td><b>BS-04. Credenciales WiFi almacenadas en código fuente</b><br><span class="small">(OWASP IoT I1 / I6)</span></td><td>Las constantes <code>WIFI_SSID</code> y <code>WIFI_PASS</code> se encuentran compiladas de forma estática en el binario del firmware, pudiendo extraerse mediante lectura directa de la memoria flash SPI con <code>esptool.py</code>.</td><td>Confidencialidad</td><td>Habilitar <i>ESP32 Flash Encryption</i> en modo Release y almacenar las credenciales de red y llaves simétricas dentro de una partición NVS (Non-Volatile Storage) cifrada.</td></tr>
<tr><td><b>BS-05. Exposición física de puertos UART / USB y pines GPIO</b><br><span class="small">(OWASP IoT I2 / I8)</span></td><td>El acceso físico al conector micro-USB o a los pines del ESP32 permite inyectar el carácter <code>'A'</code> por comunicación serial, flashear firmware alterado o puentear directamente los 5 V hacia el servomotor.</td><td>Integridad y Disponibilidad</td><td>Alojar ambos ESP32 en gabinetes sellados con interruptor anti-tamper, activar <i>ESP32 Secure Boot V2</i> (exigiendo firma criptográfica del firmware) y deshabilitar la consola de órdenes por UART en el entorno productivo.</td></tr>
<tr><td><b>BS-06. Clonación o captura de credenciales visuales QR</b><br><span class="small">(OWASP Mobile M1)</span></td><td>Si el código QR de respaldo fuese estático, un tercero podría fotografiarlo o tomar una captura de pantalla para ingresar de manera fraudulenta en otro horario.</td><td>Integridad</td><td>Reemplazar códigos estáticos por tokens dinámicos <b>TOTP (RFC 6238)</b> con vigencia de 30 segundos y semilla resguardada en el enclave de hardware <code>Android Keystore</code>, bloqueando capturas con <code>FLAG_SECURE</code>.</td></tr>
<tr><td><b>BS-07. Exposición de datos biométricos sensibles</b><br><span class="small">(Ley N° 21.719 / OWASP I6)</span></td><td>Almacenar fotografías reales de los rostros en la base de datos constituye un riesgo crítico de privacidad y un incumplimiento normativo ante una eventual filtración.</td><td>Confidencialidad</td><td>Aplicar privacidad desde el diseño: transformar el rostro en un vector numérico unidireccional (embedding de 128/512 dimensiones), descartar la imagen en memoria RAM y cifrar la base de datos en reposo (AES-256).</td></tr>
<tr><td><b>BS-08. Denegación de servicio (DoS) al microcontrolador</b><br><span class="small">(OWASP IoT I3)</span></td><td>La pila TCP/IP del ESP32 posee recursos de memoria RAM acotados (320 KB); una ráfaga masiva de peticiones HTTP concurrentes puede agotar el heap y bloquear el accionamiento de la puerta.</td><td>Disponibilidad</td><td>Configurar limitación de tasa (rate limiting) en el router/firewall, implementar <i>Task Watchdog Timer (TWDT)</i> en el firmware para reinicio seguro en milisegundos y mantener un protocolo de apertura manual de emergencia.</td></tr>
</table>
</div></section>

<!-- ================= 5 ================= -->
<section class="sec np" id="sec-s5" data-id="s5" data-t="5. Integración de sensores y actuadores" data-v="1" data-by="Víctor Aguilera y Brayan Castillo" data-at="2026-10-30T17:00:00.000Z"><div class="body">
<h1>5. Integración de sensores y actuadores</h1>
<p>El diseño electrónico distribuye los transductores en dos nodos independientes basados en ESP32 DevKit C V4. Esto permite separar físicamente el punto de detección temprana en el pasillo de entrada (<b>Nodo SENSOR</b>) respecto del mecanismo electromecánico de bloqueo (<b>Nodo PUERTA</b>), asegurando tiempos de respuesta inmediatos y cableado estructurado.</p>
<table>
<tr><th>Nodo IoT</th><th>Componente conectado</th><th>Pin en ESP32 / Alimentación</th><th>Tipo de señal y nivel eléctrico</th></tr>
<tr><td><b>Nodo SENSOR</b><br>(ESP32 #1)</td><td>Sensor ultrasónico HC-SR04 (Pin TRIG)</td><td><code>GPIO 5</code></td><td>Salida digital TTL (pulso de disparo de 10 µs).</td></tr>
<tr><td><b>Nodo SENSOR</b><br>(ESP32 #1)</td><td>Sensor ultrasónico HC-SR04 (Pin ECHO)</td><td><code>GPIO 18</code></td><td>Entrada digital (medición de ancho de pulso proporcional a la distancia).</td></tr>
<tr><td><b>Nodo SENSOR</b><br>(ESP32 #1)</td><td>LED testigo de presencia</td><td><code>GPIO 2</code> / <code>GND</code></td><td>Salida digital de 3,3 V (HIGH cuando distancia &lt; 60 cm).</td></tr>
<tr><td><b>Nodo SENSOR</b><br>(ESP32 #1)</td><td>Alimentación del módulo HC-SR04</td><td><code>Pin 5V</code> y <code>GND.2</code></td><td>Alimentación continua regulada de 5 V DC y referencia común de tierra.</td></tr>
<tr><td><b>Nodo PUERTA</b><br>(ESP32 #2)</td><td>Servomotor SG90 (Cable naranja - Señal)</td><td><code>GPIO 18</code></td><td>Salida PWM por hardware a 50 Hz (0° = barrera cerrada; 90° = barrera abierta).</td></tr>
<tr><td><b>Nodo PUERTA</b><br>(ESP32 #2)</td><td>Servomotor SG90 (Rojo VCC / Negro GND)</td><td><code>Pin 5V</code> y <code>GND.2</code></td><td>Alimentación de potencia de 5 V DC para el motor y tierra común.</td></tr>
<tr><td><b>Nodo PUERTA</b><br>(ESP32 #2)</td><td>LED Verde + Resistencia R1 (220 Ω)</td><td><code>GPIO 26</code> → Ánodo / Cátodo → <code>R1</code> → <code>GND.1</code></td><td>Salida digital de 3,3 V limitada en corriente (~6 mA) para indicar acceso aprobado.</td></tr>
<tr><td><b>Nodo PUERTA</b><br>(ESP32 #2)</td><td>LED Rojo + Resistencia R2 (220 Ω)</td><td><code>GPIO 27</code> → Ánodo / Cátodo → <code>R2</code> → <code>GND.1</code></td><td>Salida digital de 3,3 V limitada en corriente (~6 mA) para indicar acceso denegado.</td></tr>
</table>
<figure>
  <img src="figuras/fig_circuito_puerta.png" alt="Circuito del Nodo PUERTA en Wokwi">
  <figcaption><b>Figura 2.</b> Diagrama de interconexión del Nodo PUERTA en el simulador Wokwi (ESP32 DevKit C V4, servomotor SG90 en GPIO18 y diodos LED verde y rojo en GPIO26 y GPIO27 con resistencias de 220 Ω).</figcaption>
</figure>
<figure>
  <img src="figuras/fig_circuito_sensor.png" alt="Circuito del Nodo SENSOR en Wokwi">
  <figcaption><b>Figura 3.</b> Diagrama de interconexión del Nodo SENSOR en el simulador Wokwi (ESP32 DevKit C V4 y sensor ultrasónico HC-SR04 conectado en TRIG=GPIO5 y ECHO=GPIO18).</figcaption>
</figure>
<h2>5.1 Prototipado lógico electromecánico de respaldo en Tinkercad Circuits</h2>
<p>Dado que la plataforma Tinkercad Circuits no dispone de simulación nativa del SoC ESP32 con pila WiFi, se implementó adicionalmente un circuito equivalente utilizando una placa <b>Arduino Uno R3</b> sobre protoboard como reemplazo lógico para verificar el comportamiento electromecánico (alimentación 5 V/GND, servomotor SG90 en el pin digital PWM 9, LED verde en el pin 7 y LED rojo en el pin 8 con resistencias de 220 Ω).</p>
<figure>
  <img src="figuras/fig_tinkercad.png" alt="Circuito de referencia en Tinkercad">
  <figcaption><b>Figura 4.</b> Prototipo lógico electromecánico en Tinkercad Circuits con Arduino Uno R3 y protoboard validando el accionamiento de la barrera y la señalización luminosa mediante órdenes por monitor serie.</figcaption>
</figure>
</div></section>

<!-- ================= 6 ================= -->
<section class="sec np" id="sec-s6" data-id="s6" data-t="6. Programación de tareas de sensores y actuadores" data-v="1" data-by="Víctor Aguilera y Brayan Castillo" data-at="2026-10-30T17:00:00.000Z"><div class="body">
<h1>6. Programación de tareas de sensores y actuadores</h1>
<p>Ambos microcontroladores fueron programados en C++ (Arduino Core para ESP32 versión <code>3.3.12</code>) siguiendo un diseño <b>autónomo y no bloqueante</b> basado en el temporizador interno <code>millis()</code>. Esto evita el uso de llamadas <code>delay()</code> extensas que congelarían la atención del servidor web HTTP o la lectura del puerto serie.</p>
<h2>6.1 Lógica autónoma del Nodo SENSOR (<code>nodo_sensor.ino</code>)</h2>
<ul>
<li><b>Muestreo periódico no bloqueante:</b> Cada <code>INTERVALO_MS = 500 ms</code>, el microcontrolador emite un pulso ultrasónico de 10 µs por <code>PIN_TRIG (GPIO5)</code> y mide el tiempo de retorno en microsegundos por <code>PIN_ECHO (GPIO18)</code> mediante <code>pulseIn(PIN_ECHO, HIGH, 30000)</code> (con timeout de 30 ms para evitar bloqueos si no hay obstáculo).</li>
<li><b>Conversión física precisa:</b> Calcula la distancia en centímetros aplicando la velocidad del sonido en el aire (0,0343 cm/µs dividida por el trayecto de ida y vuelta): <code>distancia = duracion * 0.0343 / 2.0</code>.</li>
<li><b>Detección por cambio de estado (histéresis lógica):</b> Compara la medición con el umbral <code>DISTANCIA_UMBRAL_CM = 60.0 cm</code>, actualiza instantáneamente el LED testigo en <code>GPIO2</code> y ejecuta la función <code>reportarPresencia(presente, distancia)</code> <b>únicamente cuando el estado booleano cambia</b> (de ausente a presente o viceversa), eliminando tráfico inalámbrico redundante.</li>
</ul>
<pre class="code">float medirDistanciaCm() {{
  digitalWrite(PIN_TRIG, LOW);  delayMicroseconds(2);
  digitalWrite(PIN_TRIG, HIGH); delayMicroseconds(10);
  digitalWrite(PIN_TRIG, LOW);
  long duracion = pulseIn(PIN_ECHO, HIGH, 30000);
  if (duracion == 0) return 999.0;
  return duracion * 0.0343 / 2.0;
}}</pre>
<h2>6.2 Máquina de estados finitos del Nodo PUERTA (<code>nodo_puerta.ino</code>)</h2>
<ul>
<li><b>Estados definidos:</b> Implementa el enumerado <code>enum Estado {{ CERRADA, ABIERTA, DENEGADO }}</code> administrado por la transición centralizada <code>cambiarEstado(Estado nuevo)</code>, que registra la marca temporal <code>inicioEstado = millis()</code>.</li>
<li><b>Tarea de apertura autorizada (<code>ABIERTA</code>):</b> Enciende el LED verde (<code>GPIO26 = HIGH</code>), apaga el LED rojo (<code>GPIO27 = LOW</code>) y posiciona el servomotor SG90 en <code>90°</code>. Transcurridos exactamente <code>TIEMPO_ABIERTO_MS = 5000 ms</code> medidos con <code>millis()</code>, retorna de forma autónoma al estado <code>CERRADA</code> (servo a <code>0°</code> y LEDs apagados).</li>
<li><b>Tarea de rechazo y alerta (<code>DENEGADO</code>):</b> Mantiene el servomotor bloqueado en <code>0°</code>, activa el LED rojo (<code>GPIO27 = HIGH</code>) durante <code>TIEMPO_ALERTA_MS = 2000 ms</code> y restablece automáticamente el estado de reposo.</li>
</ul>
<pre class="code">void cambiarEstado(Estado nuevo) {{
  estado = nuevo;
  inicioEstado = millis();
  digitalWrite(PIN_VERDE, nuevo == ABIERTA ? HIGH : LOW);
  digitalWrite(PIN_ROJO,  nuevo == DENEGADO ? HIGH : LOW);
  barrera.write(nuevo == ABIERTA ? ANGULO_ABIERTO : ANGULO_CERRADO);
}}</pre>
<h2>6.3 Verificación de compilación con <code>arduino-cli</code></h2>
<table>
<tr><th>Nodo / Sketch</th><th>Plataforma (FQBN)</th><th>Uso de memoria Flash (Programa)</th><th>Uso de memoria SRAM (Dinámica)</th><th>Estado</th></tr>
<tr><td><code>simulacion/nodo_puerta/nodo_puerta.ino</code></td><td><code>esp32:esp32:esp32</code> (v3.3.12)</td><td>933.935 bytes / 1.310.720 bytes (71 %)</td><td>47.732 bytes / 327.680 bytes (14 %)</td><td>Compilado OK (0 errores)</td></tr>
<tr><td><code>simulacion/nodo_sensor/nodo_sensor.ino</code></td><td><code>esp32:esp32:esp32</code> (v3.3.12)</td><td>1.020.900 bytes / 1.310.720 bytes (77 %)</td><td>48.800 bytes / 327.680 bytes (14 %)</td><td>Compilado OK (0 errores)</td></tr>
</table>
<figure>
  <img src="figuras/fig_serial_puerta.png" alt="Monitor serie real del Nodo PUERTA">
  <figcaption><b>Figura 5.</b> Salida real del Monitor Serie del Nodo PUERTA en Wokwi CLI mostrando la conexión WiFi (IP 10.13.37.2) y la ejecución autónoma de las tareas de apertura (5 s) y denegación (2 s).</figcaption>
</figure>
</div></section>

<!-- ================= 7 ================= -->
<section class="sec np" id="sec-s7" data-id="s7" data-t="7. Lectura de señales de sensores por conexión inalámbrica" data-v="1" data-by="Víctor Aguilera y Brayan Castillo" data-at="2026-10-30T17:00:00.000Z"><div class="body">
<h1>7. Lectura de señales de sensores por conexión inalámbrica</h1>
<p>El Nodo SENSOR se asocia como estación WiFi (<code>WiFi.begin("Wokwi-GUEST", "")</code>) y utiliza la biblioteca <code>HTTPClient.h</code> para transmitir de manera inalámbrica las lecturas del sensor ultrasónico hacia el servidor central mediante peticiones <b>HTTP POST</b> con cuerpo estructurado en formato <b>JSON</b>:</p>
<pre class="code">{{"nodo":"sensor-entrada","presente":true,"distancia_cm":40.6}}</pre>
<p>Cada transmisión inalámbrica espera el código de estado HTTP devuelto por el servidor (<code>200 OK</code>) y lo imprime en el monitor serie junto con la carga útil enviada, permitiendo auditar la precisión de la lectura y confirmar que no exista pérdida de paquetes en la red.</p>
<figure>
  <img src="figuras/fig_serial_sensor.png" alt="Monitor serie del Nodo SENSOR enviando lecturas por WiFi">
  <figcaption><b>Figura 6.</b> Registro real del Monitor Serie del Nodo SENSOR ejecutado en Wokwi CLI enviando eventos JSON por WiFi al detectar presencia a 40,6 cm y retiro de la persona a 201,8 cm.</figcaption>
</figure>
<h2>7.1 Resultados experimentales obtenidos en la simulación</h2>
<table>
<tr><th>Escenario de prueba en Wokwi CLI</th><th>Distancia configurada</th><th>Payload JSON transmitido por WiFi</th><th>Respuesta HTTP</th><th>Resultado obtenido</th></tr>
<tr><td><b>Prueba 1:</b> Persona se acerca al tótem (&lt; 60 cm)</td><td>40,0 cm</td><td><code>{{"nodo":"sensor-entrada","presente":true,"distancia_cm":40.6}}</code></td><td><code>HTTP 200 OK</code></td><td>Detección precisa (error acústico simulado de +0,6 cm), LED encendido y evento entregado sin pérdida.</td></tr>
<tr><td><b>Prueba 2:</b> Persona permanece frente al tótem</td><td>40,0 cm</td><td><i>Sin envío redundante (retención de estado)</i></td><td>—</td><td>Optimización de canal inalámbrico correcta; no satura el servidor mientras el estado no cambia.</td></tr>
<tr><td><b>Prueba 3:</b> Persona se retira del acceso (≥ 60 cm)</td><td>200,0 cm</td><td><code>{{"nodo":"sensor-entrada","presente":false,"distancia_cm":201.8}}</code></td><td><code>HTTP 200 OK</code></td><td>Cambio de estado detectado, LED apagado y notificación de despeje recibida correctamente.</td></tr>
<tr><td><b>Balance de transmisión inalámbrica</b></td><td>Ciclo completo</td><td>2 mensajes enviados / 2 confirmados por el servidor</td><td><code>100 % HTTP 200</code></td><td><b>0 % de pérdida de paquetes</b>; lectura inalámbrica íntegra y oportuna.</td></tr>
</table>
</div></section>

<!-- ================= 8 ================= -->
<section class="sec np" id="sec-s8" data-id="s8" data-t="8. Escritura de señales a actuadores por conexión inalámbrica" data-v="1" data-by="Víctor Aguilera y Brayan Castillo" data-at="2026-10-30T17:00:00.000Z"><div class="body">
<h1>8. Escritura de señales a actuadores por conexión inalámbrica</h1>
<p>Una vez que el servidor central valida la identidad del trabajador (mediante reconocimiento facial o token QR dinámico), escribe la orden de accionamiento hacia el Nodo PUERTA a través de la red WiFi. Para ello, el segundo ESP32 ejecuta una instancia de <code>WebServer servidor(80)</code> que escucha peticiones HTTP de forma continua mediante <code>servidor.handleClient()</code>.</p>
<table>
<tr><th>Endpoint HTTP / Orden</th><th>Acción comandada</th><th>Respuesta de los actuadores físicos</th><th>Acuse JSON devuelto al servidor</th></tr>
<tr><td><code>GET /abrir</code><br>(o serial <code>'A'</code>)</td><td>Autorizar el ingreso del usuario validado</td><td>El servomotor SG90 gira de <b>0° a 90°</b> levantando la barrera y se enciende el <b>LED verde (GPIO26)</b> durante 5.000 ms; luego retorna a 0° automáticamente.</td><td><code>HTTP 200 application/json</code><br><code>{{"estado":"abierta"}}</code></td></tr>
<tr><td><code>GET /denegar</code><br>(o serial <code>'D'</code>)</td><td>Rechazar el acceso y activar señal de alerta</td><td>El servomotor permanece bloqueado en <b>0°</b> y se enciende el <b>LED rojo (GPIO27)</b> durante 2.000 ms; luego se apaga volviendo a reposo.</td><td><code>HTTP 200 application/json</code><br><code>{{"estado":"denegado"}}</code></td></tr>
<tr><td><code>GET /estado</code></td><td>Consultar estado operativo del nodo actuador</td><td>No altera la posición de los actuadores; informa el estado vigente de la máquina de estados del ESP32.</td><td><code>HTTP 200 application/json</code><br><code>{{"estado":"cerrada"}}</code></td></tr>
</table>
<figure>
  <img src="figuras/fig_orden_abrir.png" alt="Nodo PUERTA tras recibir orden de apertura">
  <figcaption><b>Figura 7.</b> Estado del Nodo PUERTA en simulación tras recibir la orden de escritura inalámbrica <code>/abrir</code>: servomotor posicionado a 90° (barrera abierta) y LED verde encendido.</figcaption>
</figure>
<figure>
  <img src="figuras/fig_orden_denegar.png" alt="Nodo PUERTA tras recibir orden de denegación">
  <figcaption><b>Figura 8.</b> Estado del Nodo PUERTA tras recibir la orden de escritura inalámbrica <code>/denegar</code>: barrera bloqueada en 0° y LED rojo de alerta encendido.</figcaption>
</figure>
<h2>8.1 Medición de tiempos de respuesta y latencia</h2>
<ul>
<li><b>Latencia de procesamiento en el ESP32 (orden → señal PWM/GPIO):</b> Inferior a <b>5 ms</b> desde la recepción del carácter o petición HTTP en el bucle no bloqueante hasta la ejecución de <code>digitalWrite()</code> y <code>barrera.write(90)</code>.</li>
<li><b>Tiempo mecánico de apertura del servomotor SG90 (0° a 90°):</b> Aproximadamente <b>150 ms</b> (conforme a la velocidad nominal de 0,1 s por cada 60° a 4,8–5,0 V).</li>
<li><b>Precisión de temporización autónoma:</b> Cierre automático verificado a los <b>5.000 ms</b> en estado <code>ABIERTA</code> y apagado de alerta a los <b>2.000 ms</b> en estado <code>DENEGADO</code> sin pérdida de sincronismo.</li>
</ul>
</div></section>

<!-- ================= 9 ================= -->
<section class="sec np" id="sec-s9" data-id="s9" data-t="9. Aplicaciones móviles y mockups" data-v="1" data-by="Víctor Aguilera y Brayan Castillo" data-at="2026-10-30T17:00:00.000Z"><div class="body">
<h1>9. Aplicaciones móviles y mockups</h1>
<p>El ecosistema completo del proyecto contempla la integración con dos aplicaciones móviles nativas desarrolladas en <b>Kotlin para Android</b> (o bien un esquema híbrido con panel en <b>Next.js</b> en el computador central y aplicación móvil en <b>Kotlin</b> cuando se opera con un único teléfono en laboratorio). A continuación se presentan las interfaces proyectadas para el sistema:</p>
<ul>
<li><b>Aplicación 1 — Escáner / Tótem de Acceso (Kotlin + CameraX):</b> Se activa en la entrada tras recibir la señal del Nodo SENSOR. Intenta primero el reconocimiento facial; si el rostro no es tomado, dispone de un apartado de lectura de QR cuyo código el servidor verifica contra la base de datos. En ambos casos consulta la API REST del servidor central y despliega retroalimentación visual sincronizada con los LEDs del Nodo PUERTA.</li>
<li><b>Aplicación 2 — Credencial de Contingencia del Usuario (Kotlin + Android Keystore):</b> Genera códigos QR dinámicos basados en el algoritmo TOTP que se renuevan cada 30 segundos, permitiendo destrabar el acceso de forma segura cuando falla el reconocimiento biométrico.</li>
</ul>
<h2>9.1 Rol de cada elemento del sistema</h2>
<table>
<tr><th>Elemento</th><th>Rol</th><th>Comunicación</th></tr>
<tr><td><b>ESP32 #1 — Nodo SENSOR</b></td><td>Detecta presencia con HC-SR04 y avisa que alguien llegó.</td><td>HTTP POST (JSON) → servidor</td></tr>
<tr><td><b>Teléfono Escáner</b></td><td>Captura el rostro; si falla, lee el QR.</td><td>API REST → servidor</td></tr>
<tr><td><b>App Usuario</b></td><td>Genera el QR dinámico TOTP de contingencia.</td><td>Mostrado en pantalla, leído por el Escáner</td></tr>
<tr><td><b>Servidor + BD</b></td><td>Compara el vector facial o el token QR con la base de datos y decide.</td><td>Orden HTTP → Nodo PUERTA</td></tr>
<tr><td><b>ESP32 #2 — Nodo PUERTA</b></td><td>Ejecuta la orden: levanta la barrera (aprobado) o enciende LED rojo (denegado).</td><td>GET /abrir, /denegar</td></tr>
</table>
<h2>9.2 Funcionamiento paso a paso (explicación sencilla)</h2>
<p><b>¿Cómo sabe el sistema que alguien llegó?</b> El Nodo SENSOR usa un sensor de proximidad ultrasónico (HC-SR04). Funciona como el sonar de un murciélago: emite un sonido tan agudo que el oído humano no lo escucha, el sonido choca contra lo que tenga delante y regresa como un eco. El microcontrolador mide cuánto tardó el eco en volver y, con ese tiempo, calcula la distancia en centímetros. Esa medición se repite cada medio segundo.</p>
<p>Si la distancia es <b>menor a 60 cm</b>, el sistema entiende que hay una persona parada frente al acceso y enciende un LED testigo. Cuando la persona se aleja (más de 60 cm), lo registra como que ya no hay nadie. El sensor <b>solo avisa cuando algo cambia</b> (llegó alguien o se fue), no envía mensajes todo el tiempo.</p>
<p><b>¿Qué pasa después?</b></p>
<ol>
<li><b>Aviso de llegada:</b> el Nodo SENSOR envía por WiFi un mensaje corto al servidor, por ejemplo <code>{{"nodo":"sensor-entrada","presente":true,"distancia_cm":40.6}}</code>, que significa "hay una persona a 40,6 cm".</li>
<li><b>Se enciende el escáner:</b> el servidor activa la cámara del teléfono Escáner. Mientras nadie está cerca, la cámara permanece apagada o en reposo.</li>
<li><b>Identificación:</b> el Escáner intenta reconocer el rostro de la persona. Si no puede (poca luz, rostro tapado, etc.), la persona abre la app en su propio teléfono y muestra un código QR que cambia cada 30 segundos, y el Escáner lo lee.</li>
<li><b>Decisión:</b> el Escáner envía el rostro (convertido a números, no la foto) o el QR al servidor. El servidor lo compara con su base de datos y decide si la persona tiene permiso.</li>
<li><b>Acción en la puerta:</b> el servidor envía una orden por WiFi al Nodo PUERTA. Si es <code>/abrir</code>, el servomotor levanta la barrera, se enciende el LED verde y a los 5 segundos se cierra sola. Si es <code>/denegar</code>, se enciende el LED rojo durante 2 segundos y la barrera no se mueve.</li>
</ol>
<p><b>Idea clave:</b> el sensor <i>no abre la puerta ni identifica a nadie</i>; solo avisa que hay alguien. La decisión de dejar pasar o no la toma siempre el servidor.</p>
<figure>
  <img src="figuras/mock_escaner.png" alt="Mockup App Escáner Tótem">
  <figcaption><b>Figura 9.</b> Mockup de la aplicación móvil Escáner (Tótem) activada automáticamente al detectarse presencia a 40,6 cm en el Nodo SENSOR.</figcaption>
</figure>
<figure>
  <img src="figuras/mock_acceso_aprobado.png" alt="Mockup Acceso Aprobado">
  <figcaption><b>Figura 10.</b> Mockup de pantalla de acceso aprobado en el Tótem, sincronizada con la orden inalámbrica <code>GET /abrir</code> hacia el Nodo PUERTA.</figcaption>
</figure>
<figure>
  <img src="figuras/mock_acceso_denegado.png" alt="Mockup Acceso Denegado">
  <figcaption><b>Figura 11.</b> Mockup de pantalla de acceso denegado e instrucción de contingencia, sincronizada con la orden <code>GET /denegar</code>.</figcaption>
</figure>
<figure>
  <img src="figuras/mock_qr_usuario.png" alt="Mockup App Usuario QR Dinámico">
  <figcaption><b>Figura 12.</b> Mockup de la aplicación móvil del trabajador generando el código QR dinámico TOTP (vigencia de 30 segundos) respaldado por Android Keystore.</figcaption>
</figure>
</div></section>

<!-- ================= 10 ================= -->
<section class="sec np" id="sec-s10" data-id="s10" data-t="10. Prototipo físico (Maqueta)" data-v="1" data-by="Víctor Aguilera y Brayan Castillo" data-at="2026-10-30T17:00:00.000Z"><div class="body">
<h1>10. Prototipo físico (Maqueta)</h1>
<p>Se diseñó la maqueta a escala de un pasillo y torniquete de acceso construido en cartón rígido estructural. La disposición física separa claramente la zona de aproximación —donde se aloja el <b>Nodo SENSOR</b> con las dos cápsulas del transductor ultrasónico HC-SR04 orientadas hacia el corredor de entrada— y el pilar del torniquete —donde se monta el <b>Nodo PUERTA</b> con el eje del servomotor SG90 solidario al brazo móvil de la barrera y los LEDs verde y rojo visibles en el cabezal superior—.</p>
<figure>
  <img src="figuras/fig_maqueta.jpg" alt="Diseño de la maqueta física del prototipo">
  <figcaption><b>Figura 13.</b> Disposición estructural de la maqueta del torniquete de control de acceso con ubicación del Nodo SENSOR (HC-SR04 + ESP32 #1) y del Nodo PUERTA (SG90 + LEDs + ESP32 #2).</figcaption>
</figure>
</div></section>

<!-- ================= 11 ================= -->
<section class="sec np" id="sec-s11" data-id="s11" data-t="11. Conclusiones y referencias" data-v="1" data-by="Víctor Aguilera y Brayan Castillo" data-at="2026-10-30T17:00:00.000Z"><div class="body">
<h1>11. Conclusiones y referencias</h1>
<h2>11.1 Conclusiones</h2>
<ul>
<li>Se diseñó, programó y validó un prototipo IoT funcional compuesto por <b>dos microcontroladores ESP32</b> interconectados mediante WiFi para gestionar de forma autónoma la detección de presencia y el control electromecánico de acceso físico.</li>
<li>La separación arquitectónica entre el <b>Nodo SENSOR</b> (detección ultrasónica HC-SR04 y envío HTTP POST JSON por cambio de estado) y el <b>Nodo PUERTA</b> (accionamiento de servomotor SG90 y señalización LED mediante rutas HTTP y puerto serie) demostró una efectividad del 100 % en la entrega de paquetes sin bloqueos del bucle principal gracias al uso de <code>millis()</code>.</li>
<li>El análisis de ciberseguridad permitió identificar ocho brechas concretas bajo el marco OWASP IoT Top 10, ISO/IEC 27001 y la Ley N° 21.719, estableciendo mitigaciones técnicas tanto a nivel de firmware y red como en el diseño de las credenciales móviles dinámicas (TOTP y vectores biométricos).</li>
<li>Los binarios compilados (<code>nodo_puerta.ino</code> y <code>nodo_sensor.ino</code>) y la arquitectura modular dejan preparada la base técnica para integrar la API contenedorizada en Docker y las aplicaciones móviles en Kotlin.</li>
</ul>
<h2>11.2 Referencias bibliográficas</h2>
<ul>
<li>Autodesk Inc. (2024). <i>Tinkercad Circuits Documentation</i>. https://www.tinkercad.com</li>
<li>Espressif Systems. (2024). <i>ESP32 Series Datasheet &amp; Technical Reference Manual</i>. https://www.espressif.com</li>
<li>Ministerio Secretaría General de la Presidencia. (2024). <i>Ley N° 21.719: Regula la protección y el tratamiento de los datos personales y crea la Agencia de Protección de Datos Personales</i>. Diario Oficial de la República de Chile.</li>
<li>OWASP Foundation. (2018). <i>OWASP Internet of Things (IoT) Top 10 Project</i>. https://owasp.org/www-project-internet-of-things/</li>
<li>Wokwi. (2026). <i>Wokwi ESP32 &amp; Automation Scenarios Documentation</i>. https://docs.wokwi.com</li>
</ul>
</div></section>

<!-- ================= ANEXO ================= -->
<div id="anexo" class="np"><h1>Anexo. Control de versiones</h1><div id="hist-table"></div></div>

</main>
<div id="measure" class="pg"></div>

<script type="application/json" id="hist">[]</script>
<script>
(function(){{
'use strict';
var $=function(s,r){{return (r||document).querySelector(s)}};
var $$=function(s,r){{return Array.prototype.slice.call((r||document).querySelectorAll(s))}};
var user='';try{{user=localStorage.getItem('inf_user')||''}}catch(e){{}}
var snap={{}};var hist=[];
try{{hist=JSON.parse($('#hist').textContent||'[]')}}catch(e){{hist=[]}}

function secs(){{return $$('section.sec')}}
function esc(t){{return String(t).replace(/[&<>"]/g,function(c){{return {{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}}[c]}})}}
function fmt(iso){{try{{return new Date(iso).toLocaleString('es-CL',{{dateStyle:'short',timeStyle:'short'}})}}catch(e){{return iso}}}}
function setUser(force){{
  if(user&&!force)return true;
  var n=prompt('¿Quién eres? Tu nombre quedará registrado en los cambios:',user||'');
  if(!n||!n.trim())return false;
  user=n.trim();try{{localStorage.setItem('inf_user',user)}}catch(e){{}}
  return true;
}}
function dirtySecs(){{return secs().filter(function(s){{return $('.body',s).innerHTML!==snap[s.dataset.id]}})}}
function updateStatus(){{
  var n=dirtySecs().length,st=$('#status');
  st.textContent=n?('● '+n+' sección(es) con cambios sin guardar'):'Sin cambios';
  st.className=n?'dirty':'';
}}
function renderMeta(){{secs().forEach(function(s){{s.dataset.meta='v'+s.dataset.v+' · '+s.dataset.by+' · '+fmt(s.dataset.at)}})}}
function paginate(){{
  var m=$('#measure'),H=259*96/25.4,page=3,out=[];
  m.innerHTML='';
  secs().forEach(function(s){{
    if(s.dataset.id==='s0')return;
    var w=document.createElement('div');w.innerHTML=$('.body',s).innerHTML;m.appendChild(w);
    var y=0,prevMb=0,first=true,start=page,title='';
    var kids=Array.prototype.slice.call(w.children);
    function units(c){{
      var h=c.getBoundingClientRect().height,t=c.tagName,rows;
      if(t==='TABLE'){{rows=$$('tr',c).map(function(r){{return {{h:r.getBoundingClientRect().height}}}});return rows}}
      if(t==='UL'||t==='OL'){{return $$(':scope > li',c).map(function(r){{return {{h:r.getBoundingClientRect().height}}}})}}
      if(t==='P'){{var lh=parseFloat(getComputedStyle(c).lineHeight)||17,n=Math.max(1,Math.round(h/lh));return {{lines:n,lh:lh,h:h}}}}
      return [{{h:h}}];
    }}
    kids.forEach(function(c,i){{
      var cs=getComputedStyle(c),mt=parseFloat(cs.marginTop)||0,mb=parseFloat(cs.marginBottom)||0;
      var gap=first?mt:Math.max(mt,prevMb);
      var u=units(c);
      if(!Array.isArray(u)){{
        var left=Math.floor((H-y-gap)/u.lh);
        if(left>=u.lines){{y+=gap+u.h}}
        else if(left>=2&&u.lines-left>=2){{page++;y=(u.lines-left)*u.lh}}
        else if(u.lines-left<2&&left>=2&&u.lines>=4&&left-(2-(u.lines-left))>=2){{page++;y=2*u.lh}}
        else{{page++;y=u.h}}
      }}else{{
        if((c.tagName==='H1'||c.tagName==='H2')&&kids[i+1]){{
          var nu=units(kids[i+1]),nh=Array.isArray(nu)?(nu[0]||{{h:0}}).h:Math.min(nu.h,nu.lh*2);
          if(y+gap+u[0].h+nh>H&&y>0){{page++;y=0;gap=0}}
        }}
        u.forEach(function(x,k){{
          var g=k===0?gap:0;
          if(y+g+x.h>H&&y>0){{page++;y=0;g=0}}
          y+=g+x.h;
        }});
      }}
      if(c.tagName==='H1'&&!title){{title=c.textContent;out.push({{t:title,p:start}})}}
      prevMb=mb;first=false;
    }});
    page++;
  }});
  m.innerHTML='';
  return out;
}}
function buildToc(){{
  var out='',pg=[];
  try{{pg=paginate()}}catch(e){{pg=[]}}
  pg.forEach(function(x){{
    out+='<li><span class="t">'+esc(x.t)+'</span><span class="d"></span><span class="n">Pág. '+x.p+'</span></li>';
  }});
  $('#toc').innerHTML=out;
}}
function histTable(){{
  var rows=hist.slice().reverse();
  if(!rows.length)return '<p class="small">Aún no hay cambios guardados.</p>';
  return '<table><tr><th>Fecha</th><th>Sección</th><th>Versión</th><th>Autor</th></tr>'+rows.map(function(r){{
    return '<tr><td>'+esc(fmt(r.at))+'</td><td>'+esc(r.t)+'</td><td>v'+r.v+'</td><td>'+esc(r.by)+'</td></tr>'}}).join('')+'</table>';
}}
function renderHist(){{$('#hist-list').innerHTML=histTable();$('#hist-table').innerHTML=histTable()}}

function init(){{
  secs().forEach(function(s){{
    var b=$('.body',s);b.contentEditable='true';b.spellcheck=true;
    snap[s.dataset.id]=b.innerHTML;
  }});
  buildToc();renderMeta();renderHist();updateStatus();
}}
window.addEventListener('load', buildToc);

function serialize(){{
  var c=document.documentElement.cloneNode(true);
  $$('[contenteditable]',c).forEach(function(e){{e.removeAttribute('contenteditable')}});
  $$('[spellcheck]',c).forEach(function(e){{e.removeAttribute('spellcheck')}});
  $$('section.sec',c).forEach(function(s){{s.removeAttribute('data-meta')}});
  $$('h1[id],h2[id]',c).forEach(function(h){{h.removeAttribute('id')}});
  $('#toc',c).innerHTML='';$('#hist-list',c).innerHTML='';$('#hist-table',c).innerHTML='';$('#modal',c).innerHTML='';
  $('#modal',c).className='';$('#drawer',c).className='';
  $('body',c).className='';$('#status',c).textContent='Sin cambios';$('#status',c).className='';
  $$('input[type=checkbox]',c).forEach(function(i){{i.removeAttribute('checked')}});
  return '<!DOCTYPE html>\\n'+c.outerHTML;
}}
function download(name,text){{
  var a=document.createElement('a');
  a.href=URL.createObjectURL(new Blob([text],{{type:'text/html;charset=utf-8'}}));
  a.download=name;document.body.appendChild(a);a.click();
  setTimeout(function(){{URL.revokeObjectURL(a.href);a.remove()}},500);
}}
function save(){{
  if(!setUser())return;
  var d=dirtySecs();
  if(!d.length&&!confirm('No hay cambios nuevos. ¿Descargar igual una copia?'))return;
  var now=new Date().toISOString();
  d.forEach(function(s){{
    s.dataset.v=(parseInt(s.dataset.v,10)||1)+1;s.dataset.by=user;s.dataset.at=now;
    hist.push({{id:s.dataset.id,t:s.dataset.t,v:parseInt(s.dataset.v,10),by:user,at:now}});
    snap[s.dataset.id]=$('.body',s).innerHTML;
  }});
  var rev=(parseInt(document.documentElement.getAttribute('data-rev'),10)||1)+1;
  document.documentElement.setAttribute('data-rev',rev);
  $('#hist').textContent=JSON.stringify(hist).replace(/</g,'\\\\u003c');
  renderMeta();renderHist();updateStatus();
  download('Informe_ES1_Control_Acceso_IoT_v'+rev+'_'+user.replace(/[^\\w\\-]+/g,'_')+'.html',serialize());
}}
$('#b-save').onclick=save;
$('#b-pdf').onclick=function(){{buildToc();window.print()}};
$('#b-hist').onclick=function(){{$('#drawer').classList.toggle('open')}};
$('#b-close').onclick=function(){{$('#drawer').classList.remove('open')}};
$$('#bar [data-cmd]').forEach(function(b){{
  b.onmousedown=function(e){{e.preventDefault()}};
  b.onclick=function(){{document.execCommand(b.dataset.cmd)}};
}});
$('#b-sup').onmousedown=function(e){{e.preventDefault()}};
$('#b-sup').onclick=function(){{document.execCommand('insertHTML',false,'<span class="sup">[Supuesto]</span>&nbsp;')}};
$('#c-hide').onchange=function(e){{document.body.classList.toggle('hide-sup',e.target.checked)}};
$('#c-hist').onchange=function(e){{document.body.classList.toggle('show-hist',e.target.checked)}};
var tocTimer;
document.addEventListener('input',function(){{updateStatus();clearTimeout(tocTimer);tocTimer=setTimeout(buildToc,600)}});
window.addEventListener('beforeunload',function(e){{if(dirtySecs().length){{e.preventDefault();e.returnValue=''}}}});
window.addEventListener('keydown',function(e){{if((e.ctrlKey||e.metaKey)&&e.key.toLowerCase()==='s'){{e.preventDefault();save()}}}});
init();
}})();
</script>
</body>
</html>
"""

with open(SALIDA_HTML, "w", encoding="utf-8") as f:
    f.write(HTML_CONTENT)
print(f"[OK] HTML generado: {SALIDA_HTML}")


# ==============================================================================
# 2. EXPORTACIÓN AUTOMÁTICA A PDF (CON CHROME / EDGE HEADLESS)
# ==============================================================================
for browser in (
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
):
    if os.path.exists(browser):
        cmd = [
            browser,
            "--headless=new",
            "--disable-gpu",
            "--no-pdf-header-footer",
            f"--print-to-pdf={SALIDA_PDF}",
            SALIDA_HTML,
        ]
        res = subprocess.run(cmd, capture_output=True, text=True)
        if os.path.exists(SALIDA_PDF):
            print(f"[OK] PDF generado:  {SALIDA_PDF}")
        break


# ==============================================================================
# 3. GENERACIÓN DEL DOCUMENTO WORD (.DOCX) CON EL MISMO ESTILO SARMAT / INACAP
# ==============================================================================
doc = docx.Document()
sec = doc.sections[0]
sec.page_height, sec.page_width = Cm(29.7), Cm(21.0)  # A4 igual que el informe de referencia
sec.top_margin = Cm(2.2)
sec.bottom_margin = Cm(1.8)
sec.left_margin = sec.right_margin = Cm(2.0)
sec.different_first_page_header_footer = True

normal = doc.styles["Normal"]
normal.font.name = FUENTE
normal.font.size = Pt(11)
normal.element.rPr.rFonts.set(qn("w:eastAsia"), FUENTE)


def fondo(cell, hex_):
    cell._tc.get_or_add_tcPr().append(parse_xml(f'<w:shd {nsdecls("w")} w:fill="{hex_}"/>'))


def bordes_celda(cell, top=None, bottom=None, left=None, right=None):
    tcPr = cell._tc.get_or_add_tcPr()
    tcBorders = parse_xml(f"<w:tcBorders {nsdecls('w')}/>")
    for side, cfg in (("top", top), ("bottom", bottom), ("left", left), ("right", right)):
        if cfg:
            val, sz, col = cfg
            tcBorders.append(parse_xml(f'<w:{side} {nsdecls("w")} w:val="{val}" w:sz="{sz}" w:space="0" w:color="{col}"/>'))
        else:
            tcBorders.append(parse_xml(f'<w:{side} {nsdecls("w")} w:val="none"/>'))
    tcPr.append(tcBorders)


def run(p, texto, size=11, bold=False, italic=False, color=TEXTO, font_name=FUENTE):
    r = p.add_run(texto)
    r.font.name = font_name
    r.font.size = Pt(size)
    r.font.bold = bold
    r.font.italic = italic
    r.font.color.rgb = color
    return r


def campo(p, instr):
    r = p.add_run()
    for tipo, txt in (("begin", None), (None, instr), ("end", None)):
        if tipo:
            el = parse_xml(f'<w:fldChar {nsdecls("w")} w:fldCharType="{tipo}"/>')
        else:
            el = parse_xml(f'<w:instrText {nsdecls("w")} xml:space="preserve"> {txt} </w:instrText>')
        r._r.append(el)
    r.font.size = Pt(8)
    r.font.name = FUENTE
    r.font.color.rgb = GRIS


# Encabezado y pie de primera página (Portada: banda roja superior, logo a la derecha y banda roja inferior)
fhp = sec.first_page_header.paragraphs[0]
fhp.alignment = WD_ALIGN_PARAGRAPH.RIGHT
if os.path.exists(LOGO_PATH):
    fhp.add_run().add_picture(LOGO_PATH, width=Cm(4.0))

ff_tbl = sec.first_page_footer.add_table(rows=1, cols=1, width=Cm(17.0))
ff_tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
ff_cell = ff_tbl.rows[0].cells[0]
fondo(ff_cell, "E30613")
ff_p = ff_cell.paragraphs[0]
ff_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
run(ff_p, "INACAP - Aplicaciones Móviles para IoT (TI3V42) — Evaluación Sumativa 1", 8.5, color=BLANCO)

# Encabezado páginas 2+: logo INACAP alineado a la derecha
hp = sec.header.paragraphs[0]
hp.alignment = WD_ALIGN_PARAGRAPH.RIGHT
if os.path.exists(LOGO_PATH):
    hp.add_run().add_picture(LOGO_PATH, width=Cm(2.6))

# Pie páginas 2+: línea roja superior + texto izquierda + Página X a la derecha
ft = sec.footer.add_table(rows=1, cols=2, width=Cm(17.0))
ft.alignment = WD_TABLE_ALIGNMENT.CENTER
c_left, c_right = ft.rows[0].cells
c_left.width, c_right.width = Cm(13.0), Cm(4.0)
bordes_celda(c_left, top=("single", "8", "E30613"))
bordes_celda(c_right, top=("single", "8", "E30613"))
pl = c_left.paragraphs[0]
pl.alignment = WD_ALIGN_PARAGRAPH.LEFT
run(pl, PIE_PAGINA, 8, color=GRIS)
pr = c_right.paragraphs[0]
pr.alignment = WD_ALIGN_PARAGRAPH.RIGHT
run(pr, "Página ", 8, color=GRIS)
campo(pr, "PAGE")


def titulo(texto, nivel=1, page_break=False):
    if page_break:
        doc.add_page_break()
    p = doc.add_paragraph()
    p.paragraph_format.keep_with_next = True
    if nivel == 1:
        p.paragraph_format.space_before = Pt(14)
        p.paragraph_format.space_after = Pt(8)
        run(p, texto, 14, bold=True, color=ROJO)
    else:
        p.paragraph_format.space_before = Pt(10)
        p.paragraph_format.space_after = Pt(4)
        p.paragraph_format.left_indent = Cm(0.8)
        run(p, texto, 11, bold=True, color=OSCURO)
    return p


def parrafo(texto):
    p = doc.add_paragraph()
    p.paragraph_format.line_spacing = 1.35
    p.paragraph_format.space_after = Pt(6)
    p.paragraph_format.first_line_indent = Cm(0.8)
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    run(p, texto)
    return p


def vineta(titulo_item, texto_item):
    p = doc.add_paragraph()
    p.paragraph_format.left_indent = Cm(0.8)
    p.paragraph_format.first_line_indent = Cm(-0.4)
    p.paragraph_format.line_spacing = 1.25
    p.paragraph_format.space_after = Pt(4)
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    run(p, "• ", bold=True, color=ROJO)
    if titulo_item:
        run(p, titulo_item + " ", bold=True, color=OSCURO)
    run(p, texto_item)
    return p


def tabla(encabezados, filas, anchos):
    t = doc.add_table(rows=1 + len(filas), cols=len(encabezados))
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    t.style = "Table Grid"
    for j, h in enumerate(encabezados):
        c = t.rows[0].cells[j]
        c.width = Cm(anchos[j])
        run(c.paragraphs[0], h, 9, bold=True, color=BLANCO)
        fondo(c, "141414")
    for i, fila in enumerate(filas):
        for j, val in enumerate(fila):
            c = t.rows[i + 1].cells[j]
            c.width = Cm(anchos[j])
            run(c.paragraphs[0], val, 9, bold=(j == 0))
            fondo(c, "F0F0F0" if i % 2 == 1 else "FFFFFF")
    doc.add_paragraph().paragraph_format.space_after = Pt(2)
    return t


_fig = [0]


def figura(archivo, titulo_fig, nota):
    _fig[0] += 1
    ruta = os.path.join(FIGURAS, archivo)
    q = doc.add_paragraph()
    q.alignment = WD_ALIGN_PARAGRAPH.CENTER
    q.paragraph_format.keep_with_next = True
    if os.path.exists(ruta):
        q.add_run().add_picture(ruta, width=Cm(15.2))
    else:
        run(q, f"[PENDIENTE: insertar figuras/{archivo}]", 10, italic=True, color=ROJO)
    n = doc.add_paragraph()
    n.paragraph_format.space_after = Pt(6)
    run(n, f"Figura {_fig[0]}. ", 9, bold=True, color=OSCURO)
    run(n, f"{titulo_fig}. {nota}", 9, color=GRIS)


# ============================== PORTADA DOCX ==============================
for _ in range(5):
    doc.add_paragraph()

p_tit = doc.add_paragraph()
p_tit.paragraph_format.space_after = Pt(10)
run(p_tit, "INFORME EVALUACIÓN SUMATIVA 1\n" + PROYECTO.upper(), 22, bold=True, color=OSCURO)

p_sub = doc.add_paragraph()
p_sub.paragraph_format.space_after = Pt(10)
run(
    p_sub,
    "Unidad 1: Introducción a IoT y Smart Devices. Prototipo IoT con dos microcontroladores ESP32, sensores, actuadores y comunicación inalámbrica WiFi.",
    13,
    color=TEXTO,
)

# Regla roja de 60 mm
t_rule = doc.add_table(rows=1, cols=1)
t_rule.alignment = WD_TABLE_ALIGNMENT.LEFT
c_rule = t_rule.rows[0].cells[0]
c_rule.width = Cm(6.0)
fondo(c_rule, "E30613")
bordes_celda(c_rule)
r_p = c_rule.paragraphs[0]
r_p.paragraph_format.space_before = Pt(0)
r_p.paragraph_format.space_after = Pt(0)
run(r_p, " ", 2)

doc.add_paragraph()

meta_items = [
    ("Docente:", DOCENTE),
    ("Carrera:", CARRERA),
    ("Asignatura:", ASIGNATURA),
    ("Sección:", SECCION),
    ("Equipo de Desarrollo:", " | ".join(AUTORES)),
    ("Institución:", INSTITUCION),
    ("Fecha de entrega:", FECHA_ENTREGA),
]
for k, v in meta_items:
    pm = doc.add_paragraph()
    pm.paragraph_format.space_after = Pt(5)
    run(pm, k + " ", 10, bold=True, color=OSCURO)
    run(pm, v, 10, color=TEXTO)

# ============================== ÍNDICE DOCX ==============================
titulo("Índice de Contenidos", page_break=True)
indice_items = [
    ("1. Introducción y problemática", "3"),
    ("2. Propuestas evaluadas y justificación", "4"),
    ("3. Componentes utilizados", "5"),
    ("4. Análisis de brechas de seguridad", "7"),
    ("5. Integración de sensores y actuadores", "9"),
    ("6. Programación de tareas de sensores y actuadores", "11"),
    ("7. Lectura de señales de sensores por conexión inalámbrica", "13"),
    ("8. Escritura de señales a actuadores por conexión inalámbrica", "15"),
    ("9. Aplicaciones móviles y mockups", "17"),
    ("10. Prototipo físico (Maqueta)", "19"),
    ("11. Conclusiones y referencias", "20"),
]
t_toc = doc.add_table(rows=len(indice_items), cols=2)
t_toc.alignment = WD_TABLE_ALIGNMENT.CENTER
for i, (sec_name, pg_num) in enumerate(indice_items):
    ca, cb = t_toc.rows[i].cells
    ca.width, cb.width = Cm(14.5), Cm(2.5)
    bordes_celda(ca, bottom=("dotted", "4", "CCCCCC"))
    bordes_celda(cb, bottom=("dotted", "4", "CCCCCC"))
    pa = ca.paragraphs[0]
    pb = cb.paragraphs[0]
    pb.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    run(pa, sec_name, 10.5, bold=True, color=OSCURO)
    run(pb, f"Pág. {pg_num}", 10.5, bold=True, color=OSCURO)

# ============================== SECCIONES DOCX ==============================
titulo("1. Introducción y problemática", page_break=True)
parrafo(
    "El control de acceso físico en instalaciones corporativas, laboratorios y salas de servidores enfrenta dos "
    "problemáticas operacionales y de seguridad recurrentes: la suplantación de identidad mediante credenciales "
    "estáticas que pueden extraviarse, fotografiarse o prestarse entre terceros, y la indisponibilidad del acceso "
    "cuando falla el lector biométrico principal, el trabajador no porta su credencial física o se degrada la iluminación ambiental."
)
parrafo(
    f"El presente informe documenta el diseño, construcción, programación y validación experimental del prototipo del "
    f"{PROYECTO}, desarrollado en el marco de la asignatura {ASIGNATURA}. La solución implementa una arquitectura distribuida con dos "
    "microcontroladores ESP32 interconectados por red inalámbrica WiFi con un servidor central y aplicaciones móviles nativas en Kotlin."
)
parrafo(
    "En la capa física IoT, el primer microcontrolador (Nodo SENSOR) detecta de manera autónoma la presencia de una persona "
    "frente al acceso mediante un transductor ultrasónico HC-SR04 y transmite el evento por WiFi mediante peticiones HTTP POST "
    "en formato JSON. El segundo microcontrolador (Nodo PUERTA) recibe las órdenes de autorización o rechazo desde el servidor "
    "por WiFi (/abrir, /denegar y /estado) o por comunicación serial (A / D), accionando un servomotor SG90 que gobierna la "
    "barrera física y los indicadores luminosos LED de estado."
)

titulo("2. Propuestas evaluadas y justificación", page_break=True)
parrafo('Durante la etapa inicial de definición de la problemática, el equipo planteó tres ideas de proyecto IoT con comunicación inalámbrica WiFi, y las contrastó según su alcance funcional, la interacción entre sensores y actuadores y los criterios de la rúbrica de la evaluación.')
tabla(
    ['Idea evaluada', 'Descripción', 'Componentes proyectados', 'Limitación identificada'],
    [
        ['1. Estación de monitoreo ambiental para servidores', 'Lectura continua de temperatura y humedad en salas de servidores, con envío de los datos a un panel.', 'ESP32, sensor DHT22, Firebase y panel web en Next.js.', 'Sin actuadores ni interacción directa con el usuario; su lógica es lineal (lectura periódica y envío pasivo de telemetría).'],
        ['2. Sistema de alerta temprana e intrusión perimetral', 'Red de seguridad que detecta movimientos no autorizados en horarios restringidos y notifica al celular.', 'ESP32, sensores PIR, sensores magnéticos de puerta y notificaciones Push.', 'Sistema reactivo estándar; solo notifica, no controla un actuador electromecánico ni valida la identidad de las personas.'],
        ['3. Control de acceso físico inteligente con visor facial (Seleccionada)', 'Puerta o torniquete automatizado que valida la identidad de la persona mediante su rostro (visto por un celular) o, como alternativa, con un QR dinámico desde su propio teléfono.', 'Dos microcontroladores ESP32 con WiFi (sensor HC-SR04, y servo SG90 con LEDs), API Python en Docker, base de datos y apps móviles en Kotlin.', 'Mayor complejidad de integración; por eso se acota la primera fase a la capa IoT y a la maqueta funcional.'],
    ],
    [3.4, 4.6, 4.6, 4.4],
)
titulo("2.1 Comparación frente a los criterios de la rúbrica", nivel=2)
parrafo('La siguiente matriz resume la valoración del equipo sobre qué tan bien permite cada idea demostrar los criterios evaluados (Bajo = apenas se puede demostrar; Medio = se demuestra de forma parcial; Alto = se demuestra de forma completa).')
tabla(
    ['Criterio de la rúbrica', 'Idea 1: Monitoreo ambiental', 'Idea 2: Alerta de intrusión', 'Idea 3: Acceso con visor facial'],
    [
        ['1.1.1.1 Descripción de componentes', 'Medio: pocos componentes distintos.', 'Medio: sensores y notificación.', 'Alto: sensor, actuador, módulos inalámbricos, apps y servidor.'],
        ['1.1.2.2 Brechas de seguridad', 'Bajo: solo exposición de telemetría.', 'Medio: red y notificaciones.', 'Alto: biometría, QR, red WiFi, firmware y acceso físico.'],
        ['1.1.3.3 Integración de sensores y actuadores', 'Bajo: solo sensores, sin actuadores.', 'Medio: sensores y alerta, sin actuador electromecánico.', 'Alto: sensor ultrasónico, servomotor y LEDs trabajando en conjunto.'],
        ['1.1.3.4 Programación de tareas autónomas', 'Bajo: lectura y envío periódico.', 'Medio: detección y aviso.', 'Alto: detección por cambio de estado y máquina de estados de la puerta.'],
        ['1.1.4.5 Lectura inalámbrica de sensores', 'Alto: es su función principal.', 'Alto: eventos de los sensores.', 'Alto: el nodo sensor informa la presencia por el enlace inalámbrico.'],
        ['1.1.4.6 Escritura inalámbrica a actuadores', 'Bajo: no tiene actuadores.', 'Bajo: solo notificaciones.', 'Alto: la orden de abrir o denegar llega por el enlace y mueve el servo y los LEDs.'],
    ],
    [3.8, 4.0, 4.0, 5.2],
)
titulo("2.2 Por qué se eligió el control de acceso con visor facial", nivel=2)
vineta('Cubre los seis criterios de la rúbrica:', 'es la única idea que combina sensores, actuadores electromecánicos y comunicación inalámbrica en ambos sentidos (lectura del sensor y escritura al actuador), lo que permite demostrar cada criterio con evidencia real.')
vineta('Mayor superficie de análisis de seguridad:', 'al involucrar rostros, códigos QR, red WiFi, firmware y acceso físico, permite identificar y mitigar brechas concretas con lenguaje técnico, en lugar de riesgos genéricos.')
vineta('Arquitectura distribuida:', 'Desacopla las responsabilidades del sistema. Los dos microcontroladores ESP32 operan exclusivamente como nodos de campo para sensado y actuación física (no capturan ni procesan rostros ni QR), mientras que el procesamiento biométrico, la validación criptográfica y la persistencia residirán protegidos en un servidor central contenedorizado (Docker) en las etapas posteriores.')
vineta('Aplicación práctica de la Tríada CID:', 'Garantiza la Confidencialidad al almacenar únicamente vectores matemáticos (embeddings faciales) en lugar de fotografías crudas (en cumplimiento de la Ley N° 21.719 sobre protección de datos personales); asegura la Integridad mediante tokens dinámicos TOTP de 30 segundos generados con Android Keystore que impiden la reutilización de capturas de pantalla; y preserva la Disponibilidad mediante el mecanismo híbrido rostro + QR dinámico.')
vineta('Mitigación del factor humano:', 'Reduce la fricción operativa y la ansiedad tecnológica del trabajador cuando falla la lectura facial por condiciones de luz, ofreciendo una vía de contingencia inmediata desde su teléfono móvil.')
vineta('Continuidad con el proyecto final:', 'es una base que crece con las unidades siguientes (apps Kotlin, servidor y base de datos) sin tener que cambiar de idea.')

titulo("3. Componentes utilizados", page_break=True)
parrafo(
    "La siguiente tabla identifica con precisión cada uno de los componentes de hardware, red y software que integran "
    "la solución, detallando su rol y sus especificaciones técnicas."
)
tabla(
    ["Componente", "Función en el sistema", "Características y especificaciones técnicas"],
    [
        ["ESP32 DevKit C V4 (x2)", "Microcontrolador de cada nodo IoT (Nodo #1 Sensor y Nodo #2 Puerta).",
         "SoC Xtensa Dual-Core LX6 32 bits a 240 MHz; 520 KB SRAM; 4 MB Flash; Wi-Fi 802.11 b/g/n y BLE; lógica 3,3 V; PWM por hardware."],
        ["Sensor ultrasónico HC-SR04", "Detecta presencia y distancia frente al acceso (Nodo SENSOR).",
         "Alimentación 5 V DC (15 mA); frecuencia 40 kHz; rango 2–400 cm; resolución ±0,3 cm; disparo TRIG (10 µs) y eco ECHO."],
        ["Micro servomotor SG90", "Mueve físicamente el brazo de la barrera entre 0° y 90° (Nodo PUERTA).",
         "4,8–6,0 V DC; torque 1,8 kg·cm; velocidad 0,1 s/60°; giro 0°–180°; control PWM a 50 Hz (periodo 20 ms)."],
        ["Diodos LED (verde, rojo y testigo)", "Señalización visual: verde = acceso aprobado, rojo = acceso denegado, testigo = presencia.",
         "Encapsulado 5 mm; tensión directa Vf ~2,0–2,2 V; corriente de operación limitada a ~6 mA."],
        ["Resistencias axiales 220 Ω (x2)", "Limitan la corriente de los pines GPIO26 y GPIO27 hacia los LEDs.",
         "220 Ω, 1/4 W, ±5 %. Ley de Ohm: I = (3,3 V - 2,0 V) / 220 Ω ≈ 5,9 mA (protege el límite de 12 mA por GPIO)."],
        ["Router Wi-Fi LAN", "Interconecta ambos ESP32 con el servidor central y los teléfonos.",
         "IEEE 802.11 b/g/n en 2,4 GHz; WPA2-PSK; operación local en LAN sin depender de Internet."],
        ["Servidor Central (PC Docker)", "Valida identidad (biometría/TOTP), registra eventos y ordena abrir/denegar.",
         "Contenedores Docker con API Python (FastAPI/Django) y base de datos relacional PostgreSQL/MySQL."],
        ["Teléfono Escáner (Tótem)", "Captura rostro o código QR en el punto de acceso.",
         "Dispositivo Android con app nativa en Kotlin y API CameraX activa."],
        ["Teléfono del Usuario", "Genera el QR dinámico de contingencia del trabajador.",
         "Dispositivo Android con app nativa en Kotlin y semilla TOTP protegida en Android Keystore."],
        ["Protoboard, cables y cartón", "Conexionado electrónico sin soldadura y maqueta a escala.",
         "Protoboard de 400 puntos, jumpers M-M/M-H AWG 22 y cartón rígido estructural."],
    ],
    [4.0, 5.2, 7.8],
)
figura("fig_arquitectura.png", "Arquitectura general distribuida del sistema",
       "El Nodo SENSOR y el Nodo PUERTA se comunican por WiFi con el servidor central dockerizado.")

titulo("4. Análisis de brechas de seguridad", page_break=True)
parrafo(
    "Se analizó la superficie de ataque del prototipo por capa (hardware, red, servidor y aplicación) "
    "utilizando la taxonomía OWASP IoT Top 10, ISO/IEC 27001, Ley N° 21.719 y la Tríada CID."
)
tabla(
    ["Brecha identificada", "Descripción técnica", "Impacto CID", "Mitigación técnica propuesta"],
    [
        ["BS-01. Endpoints HTTP sin autenticar en ESP32",
         "Las rutas /abrir y /denegar del Nodo PUERTA aceptan peticiones sin token en la LAN.",
         "Integridad / Disponibilidad",
         "Firma HMAC-SHA256 o Bearer token por comando, lista blanca de IP del servidor y mTLS en producción."],
        ["BS-02. Tráfico inalámbrico en texto plano",
         "HTTP sin TLS permite captura de tráfico (sniffing) y ataques de repetición (replay).",
         "Confidencialidad / Integridad",
         "TLS 1.2+ (WiFiClientSecure), nonce único y timestamp con expiración de 5 s por orden."],
        ["BS-03. Suplantación en red local (ARP Spoofing / MITM)",
         "Un atacante en la LAN puede interceptar el POST del sensor o suplantar al servidor.",
         "Integridad",
         "VLAN dedicada para IoT/OT, Dynamic ARP Inspection (DAI) y Certificate Pinning."],
        ["BS-04. Credenciales WiFi en el binario flash",
         "SSID y clave quedan almacenados en el firmware y son legibles por acceso físico al flash SPI.",
         "Confidencialidad",
         "ESP32 Flash Encryption activado y almacenamiento de secretos en partición NVS cifrada."],
        ["BS-05. Manipulación física de UART/USB y GPIO",
         "El acceso físico al puerto serial permite enviar 'A' o reprogramar el microcontrolador.",
         "Integridad / Disponibilidad",
         "Gabinete sellado, ESP32 Secure Boot V2 (firmware firmado) y deshabilitación de UART en producción."],
        ["BS-06. Clonación de credencial QR",
         "Una fotografía o captura de pantalla de un QR estático permitiría suplantar al usuario.",
         "Integridad",
         "QR dinámico TOTP (RFC 6238, renovación cada 30 s) con clave en Android Keystore y FLAG_SECURE."],
        ["BS-07. Exposición de datos biométricos",
         "Guardar fotografías faciales expone datos sensibles protegidos por la Ley N° 21.719.",
         "Confidencialidad",
         "Almacenar únicamente vectores matemáticos (embeddings) cifrados con AES-256; descartar fotografías."],
        ["BS-08. Denegación de servicio (DoS) al ESP32",
         "Una inundación de peticiones HTTP agota la memoria SRAM del microcontrolador.",
         "Disponibilidad",
         "Rate limiting en red, Task Watchdog Timer (TWDT) en firmware y protocolo de contingencia manual."],
    ],
    [3.5, 4.8, 2.7, 6.0],
)

titulo("5. Integración de sensores y actuadores", page_break=True)
parrafo(
    "El Nodo SENSOR integra el transductor ultrasónico HC-SR04 (TRIG=GPIO5, ECHO=GPIO18) y un LED indicador en GPIO2. "
    "El Nodo PUERTA integra el servomotor SG90 (PWM en GPIO18) y los LEDs verde (GPIO26) y rojo (GPIO27) con resistencias de 220 Ω."
)
tabla(
    ["Nodo IoT", "Componente", "Pin ESP32 / Conexión", "Tipo de señal"],
    [
        ["Nodo SENSOR", "HC-SR04 TRIG", "GPIO 5", "Salida digital TTL (pulso de disparo de 10 µs)"],
        ["Nodo SENSOR", "HC-SR04 ECHO", "GPIO 18", "Entrada digital (lectura de ancho de pulso)"],
        ["Nodo SENSOR", "LED indicador de presencia", "GPIO 2", "Salida digital (HIGH cuando distancia < 60 cm)"],
        ["Nodo PUERTA", "Servomotor SG90 (señal PWM)", "GPIO 18 (5V / GND.2)", "Salida PWM 50 Hz (0° cerrada / 90° abierta)"],
        ["Nodo PUERTA", "LED Verde + R1 (220 Ω)", "GPIO 26 → R1 → GND.1", "Salida digital (HIGH durante 5.000 ms al aprobar)"],
        ["Nodo PUERTA", "LED Rojo + R2 (220 Ω)", "GPIO 27 → R2 → GND.1", "Salida digital (HIGH durante 2.000 ms al denegar)"],
    ],
    [3.0, 4.8, 4.0, 5.2],
)
figura("fig_circuito_puerta.png", "Circuito del Nodo PUERTA en Wokwi",
       "ESP32 DevKit C V4 conectado al servomotor SG90 (GPIO18) y LEDs verde/rojo (GPIO26/GPIO27) con resistencias de 220 Ω.")
figura("fig_circuito_sensor.png", "Circuito del Nodo SENSOR en Wokwi",
       "ESP32 DevKit C V4 conectado al sensor ultrasónico HC-SR04 (TRIG=GPIO5, ECHO=GPIO18).")
figura("fig_tinkercad.png", "Prototipo lógico de referencia en Tinkercad Circuits",
       "Reemplazo lógico con Arduino Uno R3 (Servo en pin 9, LED verde en pin 7 y LED rojo en pin 8).")

titulo("6. Programación de tareas de sensores y actuadores", page_break=True)
parrafo(
    "Ambos nodos fueron programados en C++ y compilados con arduino-cli sobre el core esp32:esp32 (v3.3.12) empleando "
    "planificación no bloqueante con millis() para garantizar autonomía y precisión sin detener la atención de red."
)
vineta("Nodo SENSOR (nodo_sensor.ino):", "Mide la distancia cada 500 ms (pulseIn con timeout de 30 ms), convierte el eco a centímetros (duracion * 0.0343 / 2.0) y reporta por WiFi únicamente cuando cambia el estado respecto del umbral de 60,0 cm.")
vineta("Nodo PUERTA (nodo_puerta.ino):", "Implementa la máquina de estados {CERRADA, ABIERTA, DENEGADO}. En ABIERTA posiciona el servo a 90° y enciende el LED verde por 5.000 ms antes de cerrar automáticamente; en DENEGADO mantiene el servo en 0° y enciende el LED rojo por 2.000 ms.")
figura("fig_serial_puerta.png", "Monitor serie real del Nodo PUERTA durante la simulación en Wokwi CLI",
       "Conexión a WiFi (IP 10.13.37.2) y transiciones autónomas ante las órdenes de aprobación ('A') y denegación ('D').")

titulo("7. Lectura de señales de sensores por conexión inalámbrica", page_break=True)
parrafo(
    "El Nodo SENSOR transmite cada cambio de estado de presencia mediante una petición HTTP POST con formato JSON hacia el "
    "servidor central y verifica el código HTTP devuelto por el servidor en el monitor serie."
)
figura("fig_serial_sensor.png", "Monitor serie real del Nodo SENSOR enviando lecturas por WiFi en Wokwi CLI",
       "Muestra los paquetes JSON enviados al detectar presencia (40,6 cm) y despeje (201,8 cm) con confirmación HTTP 200.")
tabla(
    ["Prueba ejecutada en Wokwi CLI", "Resultado esperado", "Resultado real obtenido"],
    [
        ["Persona a 40 cm del sensor", "presente = true, POST JSON enviado",
         'Distancia medida: 40,6 cm -> POST {"nodo":"sensor-entrada","presente":true,"distancia_cm":40.6} -> HTTP 200 OK'],
        ["Persona se retira a 200 cm", "presente = false, POST JSON enviado al salir",
         'Distancia medida: 201,8 cm -> POST {"nodo":"sensor-entrada","presente":false,"distancia_cm":201.8} -> HTTP 200 OK'],
        ["Mensajes enviados / recibidos", "100 % entregados sin pérdida",
         "2 / 2 paquetes entregados con código HTTP 200 (100 % de efectividad, 0 % pérdida de datos)"],
    ],
    [4.2, 4.8, 8.0],
)

titulo("8. Escritura de señales a actuadores por conexión inalámbrica", page_break=True)
parrafo(
    "El Nodo PUERTA expone un servidor HTTP en el puerto 80 con tres endpoints (/abrir, /denegar y /estado) que accionan el "
    "servomotor SG90 y los LEDs de estado, devolviendo confirmación JSON en cada operación."
)
tabla(
    ["Ruta HTTP / Orden", "Acción en el sistema", "Respuesta de actuadores y acuse JSON"],
    [
        ["GET /abrir (o 'A')", "Acceso aprobado", "Servo a 90° y LED verde encendido por 5.000 ms; responde {\"estado\":\"abierta\"}"],
        ["GET /denegar (o 'D')", "Acceso denegado", "Servo en 0° y LED rojo encendido por 2.000 ms; responde {\"estado\":\"denegado\"}"],
        ["GET /estado", "Consulta de estado", "Devuelve el estado actual en JSON {\"estado\":\"cerrada\"|\"abierta\"|\"denegado\"}"],
    ],
    [3.8, 4.2, 9.0],
)
figura("fig_orden_abrir.png", "Nodo PUERTA tras recibir la orden de apertura (/abrir)",
       "El servomotor gira a 90° levantando la barrera y se enciende el LED verde.")
figura("fig_orden_denegar.png", "Nodo PUERTA tras recibir la orden de denegación (/denegar)",
       "La barrera permanece cerrada en 0° y se enciende el LED rojo de alerta.")
parrafo(
    "Latencia medida entre la recepción de la orden y la conmutación del GPIO/PWM del servomotor: inferior a 5 ms en el ESP32 "
    "(más ~150 ms de desplazamiento físico nominal del rotor SG90 hasta los 90°)."
)

titulo("9. Aplicaciones móviles y mockups", page_break=True)
parrafo(
    "El sistema integra dos aplicaciones nativas en Kotlin para Android: la App Escáner (Tótem con CameraX) y la App Usuario "
    "(generador de QR dinámico TOTP cada 30 segundos mediante Android Keystore)."
)
figura("mock_escaner.png", "Mockup de la aplicación Escáner (Tótem)", "Activación de lectura al confirmarse presencia desde el Nodo SENSOR.")
figura("mock_acceso_aprobado.png", "Mockup de acceso aprobado", "Confirmación visual verde sincronizada con la ruta /abrir.")
figura("mock_acceso_denegado.png", "Mockup de acceso denegado", "Alerta roja e indicación de usar el código QR dinámico de contingencia.")
figura("mock_qr_usuario.png", "Mockup de la aplicación Usuario con QR dinámico TOTP", "Token temporal renovado cada 30 segundos con Android Keystore.")

titulo("10. Prototipo físico (Maqueta)", page_break=True)
parrafo(
    "La maqueta representa un pasillo y torniquete a escala construido en cartón rígido estructural, integrando el Nodo SENSOR "
    "en el pilar de entrada y el Nodo PUERTA con el servomotor SG90 y los LEDs en el pilar de bloqueo."
)
figura("fig_maqueta.jpg", "Diseño estructural de la maqueta física del prototipo",
       "Ubicación de los dos microcontroladores ESP32, el sensor HC-SR04, el servomotor SG90 y los indicadores LED.")

titulo("11. Conclusiones y referencias", page_break=True)
vineta("Arquitectura IoT distribuida:", "El prototipo integra dos microcontroladores ESP32 con sensor ultrasónico y actuadores electromecánicos/luminosos comunicados por WiFi, desacoplando las funciones de sensado y bloqueo físico.")
vineta("Eficiencia inalámbrica:", "La transmisión por cambio de estado y el diseño no bloqueante con millis() permitieron 0 % de pérdida de paquetes HTTP y una respuesta inmediata de los actuadores.")
vineta("Seguridad desde el diseño:", "El levantamiento de 8 brechas bajo OWASP IoT y la Ley N° 21.719 fundamenta el uso de vectores matemáticos y tokens dinámicos TOTP.")
titulo("11.1 Referencias bibliográficas", nivel=2)
for ref in [
    "Autodesk Inc. (2024). Tinkercad Circuits Documentation. https://www.tinkercad.com",
    "Espressif Systems. (2024). ESP32 Series Datasheet & Technical Reference Manual. https://www.espressif.com",
    "Ley N° 21.719 de 2024. Regula la protección y el tratamiento de los datos personales. Diario Oficial de la República de Chile.",
    "OWASP Foundation. (2018). OWASP Internet of Things Project. https://owasp.org/www-project-internet-of-things/",
    "Wokwi. (2026). Wokwi Simulator & CLI Documentation. https://docs.wokwi.com",
]:
    pr_ref = doc.add_paragraph()
    pr_ref.paragraph_format.left_indent = Cm(1.0)
    pr_ref.paragraph_format.first_line_indent = Cm(-1.0)
    pr_ref.paragraph_format.space_after = Pt(4)
    run(pr_ref, ref, 9.5)

doc.core_properties.author = " y ".join(AUTORES)
doc.core_properties.title = f"Informe ES1 - {PROYECTO}"
doc.core_properties.comments = ""
doc.core_properties.last_modified_by = " y ".join(AUTORES)
doc.save(SALIDA_DOCX)
print(f"[OK] DOCX generado: {SALIDA_DOCX}")

import shutil
DESKTOP_PDF = None
if DESKTOP_PDF and os.path.exists(SALIDA_PDF):
    shutil.copy2(SALIDA_PDF, DESKTOP_PDF)
    print(f"[OK] Copia en Escritorio actualizada: {DESKTOP_PDF}")

