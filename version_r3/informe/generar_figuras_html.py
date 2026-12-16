# -*- coding: utf-8 -*-
"""Genera con Chrome headless las figuras de arquitectura y maqueta de la version R3
(componentes graficos de Wokwi + maquetacion HTML/CSS)."""
import os
import subprocess

BASE = os.path.dirname(os.path.abspath(__file__))
FIG = os.path.join(BASE, "figuras")
CHROME = r"C:\Program Files\Google\Chrome\Application\chrome.exe"

ESTILO = """
html,body{margin:0;width:1200px;height:675px;overflow:hidden;font-family:Segoe UI,Arial,sans-serif;color:#111}
.bar{position:absolute;left:0;top:0;width:1200px;height:50px;background:#141414;border-bottom:4px solid #e30613;color:#fff;
 font:700 20px Segoe UI,Arial,sans-serif;display:flex;align-items:center;padding-left:22px;box-sizing:border-box}
.p{position:absolute;transform-origin:0 0}
"""


def render(nombre, html, espera=3500):
    ruta = os.path.join(BASE, f"_tmp_{nombre}.html")
    with open(ruta, "w", encoding="utf-8") as f:
        f.write(html)
    salida = os.path.join(FIG, nombre)
    subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--allow-file-access-from-files", "--hide-scrollbars",
                    "--window-size=1200,675", "--force-device-scale-factor=1", f"--virtual-time-budget={espera}",
                    f"--screenshot={salida}", "file:///" + ruta.replace("\\", "/")], capture_output=True, text=True)
    os.remove(ruta)
    print("[OK]" if os.path.exists(salida) else "[FALLO]", salida)


ARQ = """<!DOCTYPE html><html><head><meta charset="utf-8"><style>%s
body{background:#f4f6fa}
.card{position:absolute;background:#fff;border-radius:12px;box-shadow:0 3px 12px #0002;overflow:hidden;border:2px solid var(--c)}
.card h3{margin:0;padding:9px 14px;background:var(--c);color:#fff;font-size:15px}
.card ul{margin:0;padding:10px 14px 10px 28px;font-size:14.5px;line-height:1.55}
.card li b{color:var(--c)}
.sec{position:absolute;font:700 15px Segoe UI,Arial;letter-spacing:.3px}
.link{position:absolute;background:#eff6ff;border:2px solid #1e40af;border-radius:12px;padding:12px 16px;font-size:14px;line-height:1.5;text-align:center}
.link b{display:block;color:#1e40af;font-size:16px;margin-bottom:4px}
code{font-family:Consolas,monospace;font-size:12.5px;color:#334155}
svg{position:absolute;left:0;top:0}
.later{border-style:dashed;opacity:.92}
</style></head><body>
<div class="bar">ARQUITECTURA DEL PROTOTIPO: DOS ARDUINO UNO R3 CON ENLACE BLUETOOTH</div>
<div class="sec" style="left:40px;top:66px;color:#e30613">CAPA DE DISPOSITIVOS IoT (PROTOTIPO ES1)</div>
<div class="sec" style="left:720px;top:66px;color:#6b7280">ETAPAS POSTERIORES DEL PROYECTO</div>
<div class="card" style="--c:#1e40af;left:40px;top:96px;width:350px"><h3>NODO SENSOR &middot; Arduino UNO R3 #1</h3><ul>
<li>Microcontrolador ATmega328P, 16 MHz</li><li>Sensor ultras&oacute;nico <b>HC-SR04</b> (TRIG D9 / ECHO D8)</li><li>LED de presencia (D13)</li><li>M&oacute;dulo <b>Bluetooth HC-05</b> (D10 / D11)</li><li><b>Umbral &lt; 60 cm</b> &middot; reporte solo por cambio</li></ul></div>
<div class="card" style="--c:#166534;left:40px;top:380px;width:350px"><h3>NODO PUERTA &middot; Arduino UNO R3 #2</h3><ul>
<li>Servomotor <b>SG90</b> (D9): barrera 0&deg; / 90&deg;</li><li>LED verde (D7) y LED rojo (D8)</li><li>M&oacute;dulo <b>Bluetooth HC-05</b> (D10 / D11)</li><li>&Oacute;rdenes: <b>'A'</b> aprobar &middot; <b>'D'</b> denegar</li></ul></div>
<div class="link" style="left:440px;top:170px;width:230px"><b>ENLACE BLUETOOTH</b>HC-05 maestro &rarr; HC-05 esclavo<br>Serie transparente, 9600 baudios<br><code>{"nodo":"sensor-entrada",...}</code></div>
<div class="card later" style="--c:#581c87;left:720px;top:96px;width:440px"><h3>TEL&Eacute;FONO ESC&Aacute;NER &middot; Kotlin + CameraX</h3><ul>
<li>Captura el rostro; si falla, lee el QR</li><li>Se activa al detectar presencia</li><li><b>Fase posterior</b></li></ul></div>
<div class="card later" style="--c:#b45309;left:720px;top:290px;width:440px"><h3>SERVIDOR + BD &middot; APP USUARIO</h3><ul>
<li>Valida vector facial o token QR (TOTP)</li><li>App Usuario: QR din&aacute;mico cada 30 s</li><li>Env&iacute;a la orden <b>'A' / 'D'</b> al Nodo PUERTA</li><li><b>En el prototipo ES1 la orden se simula con el monitor serie USB</b></li></ul></div>
<svg width="1200" height="675"><defs>
<marker id="a" markerWidth="10" markerHeight="8" refX="9" refY="4" orient="auto"><path d="M0,0 L10,4 L0,8 z" fill="#1e40af"/></marker>
<marker id="b" markerWidth="10" markerHeight="8" refX="9" refY="4" orient="auto"><path d="M0,0 L10,4 L0,8 z" fill="#b45309"/></marker></defs>
<path d="M390,200 L440,200" stroke="#1e40af" stroke-width="3" fill="none" marker-end="url(#a)"/>
<path d="M555,262 L555,330 L392,430" stroke="#1e40af" stroke-width="3" fill="none" marker-end="url(#a)"/>
<path d="M720,420 L392,470" stroke="#b45309" stroke-width="3" stroke-dasharray="9 7" fill="none" marker-end="url(#b)"/></svg>
<div style="position:absolute;left:470px;top:340px;font:700 13px Consolas,monospace;color:#1e40af;transform:rotate(-17deg)">JSON de presencia</div>
<div style="position:absolute;left:500px;top:455px;font:700 13px Consolas,monospace;color:#b45309">orden A / D (simulada)</div>
</body></html>""" % ESTILO

MAQ = """<!DOCTYPE html><html><head><meta charset="utf-8"><style>%s
body{background:linear-gradient(#e8edf4,#cfd8e6)}
.pilar{position:absolute;background:repeating-linear-gradient(90deg,#d6a96f 0 6px,#cf9f62 6px 12px);border:3px solid #8b5e34;border-radius:6px;box-shadow:0 6px 14px #0004}
.pilar h4{margin:0;padding:8px 12px;background:#5a3a1c;color:#fff;font-size:14px;letter-spacing:.3px}
.base{position:absolute;left:60px;top:582px;width:1080px;height:62px;background:repeating-linear-gradient(90deg,#d6a96f 0 6px,#cf9f62 6px 12px);border:3px solid #8b5e34;border-radius:8px;
 font:700 15px Segoe UI,Arial;color:#3b2410;display:flex;align-items:center;justify-content:center;box-shadow:0 6px 14px #0004}
.hc05{position:absolute;width:140px;height:58px;background:#1e40af;border:2px solid #172554;border-radius:5px;color:#fff;font:700 13px Segoe UI,Arial;padding:6px 8px;box-sizing:border-box}
.hc05 small{display:block;font:11px Segoe UI;color:#bfdbfe}
.brazo{position:absolute;height:22px;background:repeating-linear-gradient(90deg,#dc2626 0 28px,#fff 28px 56px);border:2px solid #991b1b;border-radius:11px;transform-origin:0 50%%}
.info{position:absolute;left:830px;top:330px;width:330px;background:#fff;border:2px solid #9ca3af;border-radius:10px;padding:10px 14px;font-size:13.5px;line-height:1.55;box-shadow:0 3px 10px #0003}
.info b.t{display:block;margin-bottom:3px;font-size:14.5px}
svg{position:absolute;left:0;top:0}
</style></head><body>
<div class="bar">DISE&Ntilde;O DE LA MAQUETA A ESCALA &middot; DOS ARDUINO UNO R3 EN CART&Oacute;N ESTRUCTURAL</div>
<div class="pilar" style="left:90px;top:80px;width:330px;height:490px"><h4>PILAR DE ENTRADA &middot; NODO SENSOR</h4></div>
<div class="pilar" style="left:490px;top:80px;width:330px;height:490px"><h4>PILAR TORNIQUETE &middot; NODO PUERTA</h4></div>
<wokwi-hc-sr04 class="p" style="left:150px;top:150px;transform:scale(1.4)"></wokwi-hc-sr04>
<wokwi-arduino-uno class="p" style="left:112px;top:300px;transform:scale(1.0)"></wokwi-arduino-uno>
<div class="hc05" style="left:190px;top:518px">HC-05<small>Bluetooth</small></div>
<wokwi-led class="p" color="green" value="1" style="left:530px;top:125px;transform:scale(1.5)"></wokwi-led>
<wokwi-led class="p" color="red" style="left:640px;top:125px;transform:scale(1.5)"></wokwi-led>
<wokwi-servo class="p" horn="single" style="left:540px;top:185px;transform:scale(1.2)"></wokwi-servo>
<div class="brazo" style="left:648px;top:208px;width:300px;transform:rotate(-30deg)"></div>
<wokwi-arduino-uno class="p" style="left:512px;top:300px;transform:scale(1.0)"></wokwi-arduino-uno>
<div class="hc05" style="left:590px;top:518px">HC-05<small>Bluetooth</small></div>
<svg width="1200" height="675"><path d="M330,547 L590,547" stroke="#7c3aed" stroke-width="4" stroke-dasharray="10 8" fill="none"/></svg>
<div style="position:absolute;left:400px;top:518px;font:700 14px Consolas,monospace;color:#6d28d9;background:#fff;padding:1px 7px;border-radius:4px">Bluetooth</div>
<div class="base">BASE DE CART&Oacute;N R&Iacute;GIDO (40 cm &times; 25 cm) &middot; CANALIZACI&Oacute;N INTERNA DE CABLES DUPONT</div>
<div class="info"><b class="t">Funcionamiento en la maqueta</b>1. El HC-SR04 detecta al usuario (&lt; 60 cm).<br>2. El UNO #1 avisa por Bluetooth.<br>3. El UNO #2 recibe la orden <b>A</b> / <b>D</b> y gira el servo a 90&deg;.<br>4. El LED verde o rojo indica el estado.</div>
<script src="assets/wokwi-elements.bundle.min.js"></script>
</body></html>""" % ESTILO

if __name__ == "__main__":
    render("fig_arquitectura_r3.png", ARQ, 1500)
    render("fig_maqueta_r3.png", MAQ, 4000)
