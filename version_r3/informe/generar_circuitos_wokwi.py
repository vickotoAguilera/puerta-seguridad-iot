# -*- coding: utf-8 -*-
"""Renderiza los esquemas de circuito de la version R3 con los componentes graficos oficiales de Wokwi
(@wokwi/elements, licencia MIT) en Chrome headless y guarda PNG en figuras/.

Los pines y conexiones coinciden con simulacion/nodo_*_r3/diagram.json. El modulo HC-05 se dibuja aparte
porque Wokwi no lo incluye."""
import json
import os
import subprocess
import sys

BASE = os.path.dirname(os.path.abspath(__file__))
FIG = os.path.join(BASE, "figuras")
BUNDLE = "assets/wokwi-elements.bundle.min.js"
CHROME = r"C:\Program Files\Google\Chrome\Application\chrome.exe"

PAGINA = """<!DOCTYPE html><html><head><meta charset="utf-8"><style>
html,body{margin:0;width:1200px;height:675px;overflow:hidden;background:#1a1a1a;font-family:Segoe UI,Arial,sans-serif}
#top{position:absolute;left:0;top:0;width:1200px;height:52px;background:#2b2b2b;border-bottom:1px solid #000;color:#e5e7eb;display:flex;align-items:center;gap:14px;font-size:15px}
#play{margin-left:14px;width:30px;height:30px;border-radius:50%;background:#16a34a;display:flex;align-items:center;justify-content:center}
#play:after{content:"";border-left:11px solid #fff;border-top:7px solid transparent;border-bottom:7px solid transparent;margin-left:3px}
#time{background:#111;border:1px solid #444;border-radius:5px;padding:4px 9px;font-family:Consolas,monospace;font-size:13px}
#tag{margin-left:auto;margin-right:16px;background:#111;border:1px solid #555;border-radius:6px;padding:6px 12px;font-size:13px}
#canvas{position:absolute;left:0;top:52px;width:1200px;height:623px;background:#0e1013;
 background-image:radial-gradient(#2a2f36 1px,transparent 1px);background-size:20px 20px}
.p{position:absolute;transform-origin:0 0}
.lbl{position:absolute;color:#cbd5e1;font-size:13px;background:#111a;border:1px solid #475569;border-radius:5px;padding:3px 8px;white-space:nowrap}
.hc05{position:absolute;width:210px;height:110px;background:#1e40af;border:2px solid #172554;border-radius:6px;color:#fff}
.hc05 b{position:absolute;left:12px;top:8px;font-size:15px}
.hc05 .pin{position:absolute;bottom:-14px;width:14px;height:14px;background:#d1d5db;border-radius:2px}
.hc05 .pn{position:absolute;bottom:20px;font:11px Consolas,monospace;color:#bfdbfe}
.hc05 small{position:absolute;left:12px;top:40px;font-size:12px;color:#bfdbfe}
svg{position:absolute;left:0;top:0;pointer-events:none}
#nota{position:absolute;left:16px;right:16px;bottom:10px;background:#0b1220cc;border-left:4px solid #38bdf8;color:#e2e8f0;padding:8px 12px;font-size:13px;line-height:1.5}
</style></head><body>
<div id="top"><div style="margin-left:18px;font-weight:600">__TITULO__</div><div id="tag">__ETIQUETA__</div></div>
<div id="canvas"></div>
<script src="__BUNDLE__"></script>
<script>
const CFG = __CFG__;
const cv = document.getElementById('canvas');
const svgNS = 'http://www.w3.org/2000/svg';
const svg = document.createElementNS(svgNS, 'svg'); svg.setAttribute('width', 1200); svg.setAttribute('height', 623);
const els = {};
for (const p of CFG.partes) {
  const e = document.createElement(p.tag);
  e.className = 'p';
  for (const [k, v] of Object.entries(p.attrs || {})) e.setAttribute(k, v);
  e.style.left = p.x + 'px'; e.style.top = p.y + 'px';
  e.style.transform = 'scale(' + (p.s || 1) + ')' + (p.rot ? ' rotate(' + p.rot + 'deg)' : '');
  cv.appendChild(e); els[p.id] = {e, p};
}
for (const l of CFG.etiquetas) { const d = document.createElement('div'); d.className = 'lbl'; d.style.left = l.x + 'px'; d.style.top = l.y + 'px'; d.textContent = l.t; cv.appendChild(d); }
for (const h of CFG.hc05) {
  const d = document.createElement('div'); d.className = 'hc05'; d.style.left = h.x + 'px'; d.style.top = h.y + 'px';
  d.innerHTML = '<b>HC-05 (Bluetooth)</b><small>no simulado en Wokwi</small>';
  const nombres = ['VCC','GND','TXD','RXD']; const xs = [24, 64, 104, 144];
  nombres.forEach((n, i) => { d.innerHTML += '<div class="pin" style="left:' + xs[i] + 'px"></div><div class="pn" style="left:' + (xs[i]-3) + 'px">' + n + '</div>'; });
  cv.appendChild(d);
  els[h.id] = {hc: true, pins: {VCC: [h.x + 31, h.y + 124], GND: [h.x + 71, h.y + 124], TXD: [h.x + 111, h.y + 124], RXD: [h.x + 151, h.y + 124]}};
}
function pin(ref) {
  const [id, name] = ref.split(':');
  const o = els[id];
  if (o.hc) return o.pins[name];
  const info = (o.e.pinInfo || []).find(q => q.name === name);
  if (!info) throw new Error('sin pin ' + ref);
  return [o.p.x + info.x * (o.p.s || 1), o.p.y + info.y * (o.p.s || 1)];
}
function dibujar() {
  for (const w of CFG.cables) {
    const a = pin(w.de), b = pin(w.a);
    const ev = (v) => (typeof v === 'number') ? v : Function('ax','ay','bx','by','return ' + v)(a[0], a[1], b[0], b[1]);
    const pts = [a].concat((w.via || []).map(v => [ev(v[0]), ev(v[1])])).concat([b]);
    const path = document.createElementNS(svgNS, 'path');
    let d = 'M' + pts[0][0] + ',' + pts[0][1];
    for (let i = 1; i < pts.length; i++) d += ' L' + pts[i][0] + ',' + pts[i][1];
    path.setAttribute('d', d); path.setAttribute('fill', 'none'); path.setAttribute('stroke', w.c);
    path.setAttribute('stroke-width', 3.2); path.setAttribute('stroke-linejoin', 'round'); path.setAttribute('stroke-linecap', 'round'); path.setAttribute('opacity', .95);
    svg.appendChild(path);
    for (const q of [a, b]) { const c = document.createElementNS(svgNS, 'circle'); c.setAttribute('cx', q[0]); c.setAttribute('cy', q[1]); c.setAttribute('r', 3.6); c.setAttribute('fill', w.c); svg.appendChild(c); }
  }
  cv.appendChild(svg);
  if (CFG.nota) { const n = document.createElement('div'); n.id = 'nota'; n.innerHTML = CFG.nota; cv.appendChild(n); }
  document.title = 'listo';
}
setTimeout(dibujar, 900);
</script></body></html>"""


def render(nombre, titulo, etiqueta, cfg):
    html = (PAGINA.replace("__TITULO__", titulo).replace("__ETIQUETA__", etiqueta)
            .replace("__BUNDLE__", BUNDLE).replace("__CFG__", json.dumps(cfg)))
    ruta_html = os.path.join(BASE, f"_tmp_{nombre}.html")
    with open(ruta_html, "w", encoding="utf-8") as f:
        f.write(html)
    salida = os.path.join(FIG, nombre)
    cmd = [CHROME, "--headless=new", "--disable-gpu", "--allow-file-access-from-files", "--hide-scrollbars",
           "--window-size=1200,675", "--force-device-scale-factor=1", "--virtual-time-budget=4000",
           f"--screenshot={salida}", "file:///" + ruta_html.replace("\\", "/")]
    subprocess.run(cmd, capture_output=True, text=True)
    os.remove(ruta_html)
    print("[OK]", salida if os.path.exists(salida) else "FALLO " + nombre)


UNO = {"id": "uno", "tag": "wokwi-arduino-uno", "x": 40, "y": 250, "s": 1.5}
ROJO, VERDE, AZUL, NEGRO, NARANJA, MORADO, CIAN, AMARILLO = "#ef4444", "#22c55e", "#3b82f6", "#e5e7eb", "#f97316", "#a855f7", "#06b6d4", "#facc15"




SENSOR = {
    "partes": [
        UNO,
        {"id": "ultra", "tag": "wokwi-hc-sr04", "x": 640, "y": 60, "s": 1.3, "attrs": {"distance": "40"}},
        {"id": "led", "tag": "wokwi-led", "x": 330, "y": 40, "s": 1.5, "attrs": {"color": "yellow", "value": "1"}},
        {"id": "r1", "tag": "wokwi-resistor", "x": 400, "y": 120, "s": 1.2, "attrs": {"value": "220"}},
    ],
    "hc05": [{"id": "bt", "x": 900, "y": 330}],
    "etiquetas": [{"x": 640, "y": 20, "t": "HC-SR04 - distancia simulada: 40 cm"}, {"x": 300, "y": 8, "t": "LED de presencia (D13)"},
                  {"x": 900, "y": 300, "t": "Modulo Bluetooth (pines D10 / D11)"}],
    "cables": [
        {"de": "uno:GND.1", "a": "ultra:GND", "c": NEGRO, "via": [["ax", 200], ["bx", 200]]},
        {"de": "uno:8", "a": "ultra:ECHO", "c": AZUL, "via": [["ax", 212], ["bx", 212]]},
        {"de": "uno:9", "a": "ultra:TRIG", "c": VERDE, "via": [["ax", 224], ["bx", 224]]},
        {"de": "uno:5V", "a": "ultra:VCC", "c": ROJO, "via": [["ax", 580], [480, 580], [480, 236], ["bx", 236]]},
        {"de": "uno:13", "a": "led:A", "c": AMARILLO, "via": [["ax", 150], ["bx", 150]]},
        {"de": "led:C", "a": "r1:1", "c": AMARILLO, "via": [["ax", "by"]]},
        {"de": "r1:2", "a": "uno:GND.1", "c": NEGRO, "via": [["ax", 188], [195, 188], [195, "by"]]},
        {"de": "uno:11", "a": "bt:RXD", "c": CIAN, "via": [["ax", 246], [880, 246], [880, 495], ["bx", 495]]},
        {"de": "uno:10", "a": "bt:TXD", "c": MORADO, "via": [["ax", 254], [860, 254], [860, 510], ["bx", 510]]},
    ],
    "nota": "<b>Nodo SENSOR (UNO #1):</b> HC-SR04 TRIG=D9 / ECHO=D8, LED de presencia en D13 con 220 &Omega;, HC-05 en D10 (RX) y D11 (TX, con divisor 1k/2k).",
}

PUERTA = {
    "partes": [
        UNO,
        {"id": "servo", "tag": "wokwi-servo", "x": 700, "y": 80, "s": 1.3, "attrs": {"horn": "double"}},
        {"id": "ledV", "tag": "wokwi-led", "x": 300, "y": 40, "s": 1.5, "attrs": {"color": "green", "value": "1"}},
        {"id": "ledR", "tag": "wokwi-led", "x": 430, "y": 40, "s": 1.5, "attrs": {"color": "red"}},
        {"id": "r1", "tag": "wokwi-resistor", "x": 320, "y": 120, "s": 1.2, "attrs": {"value": "220"}},
        {"id": "r2", "tag": "wokwi-resistor", "x": 450, "y": 120, "s": 1.2, "attrs": {"value": "220"}},
    ],
    "hc05": [{"id": "bt", "x": 900, "y": 330}],
    "etiquetas": [{"x": 700, "y": 40, "t": "Servomotor SG90 (barrera)"}, {"x": 290, "y": 8, "t": "LED verde (D7)"}, {"x": 420, "y": 8, "t": "LED rojo (D8)"},
                  {"x": 900, "y": 300, "t": "Modulo Bluetooth (pines D10 / D11)"}],
    "cables": [
        {"de": "uno:GND.1", "a": "servo:GND", "c": NEGRO, "via": [["ax", 185], [640, 185], [640, "by"]]},
        {"de": "uno:5V", "a": "servo:V+", "c": ROJO, "via": [["ax", 580], [480, 580], [480, 197], [650, 197], [650, "by"]]},
        {"de": "uno:9", "a": "servo:PWM", "c": NARANJA, "via": [["ax", 209], [660, 209], [660, "by"]]},
        {"de": "uno:7", "a": "ledV:A", "c": VERDE, "via": [["ax", 225], [380, 225], [380, "by"]]},
        {"de": "uno:8", "a": "ledR:A", "c": ROJO, "via": [["ax", 235], [520, 235], [520, "by"]]},
        {"de": "ledV:C", "a": "r1:1", "c": VERDE, "via": [["ax", "by"]]},
        {"de": "ledR:C", "a": "r2:1", "c": ROJO, "via": [["ax", "by"]]},
        {"de": "r1:2", "a": "uno:GND.1", "c": NEGRO, "via": [["ax", 150], [195, 150], [195, "by"]]},
        {"de": "r2:2", "a": "uno:GND.1", "c": NEGRO, "via": [["ax", 160], [190, 160], [190, "by"]]},
        {"de": "uno:11", "a": "bt:RXD", "c": CIAN, "via": [["ax", 246], [880, 246], [880, 495], ["bx", 495]]},
        {"de": "uno:10", "a": "bt:TXD", "c": MORADO, "via": [["ax", 254], [860, 254], [860, 510], ["bx", 510]]},
    ],
    "nota": "<b>Nodo PUERTA (UNO #2):</b> servo SG90 en D9, LED verde en D7 y LED rojo en D8 (220 &Omega;), HC-05 en D10 (RX) y D11 (TX, con divisor 1k/2k).",
}

if __name__ == "__main__":
    which = sys.argv[1:] or ["sensor", "puerta"]
    if "sensor" in which:
        render("fig_circuito_sensor_r3.png", "Esquema de interconexion - nodo_sensor_r3 (componentes graficos de Wokwi)", "Arduino UNO R3 + HC-SR04 + HC-05", SENSOR)
    if "puerta" in which:
        render("fig_circuito_puerta_r3.png", "Esquema de interconexion - nodo_puerta_r3 (componentes graficos de Wokwi)", "Arduino UNO R3 + SG90 + LEDs + HC-05", PUERTA)
