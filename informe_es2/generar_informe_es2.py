# -*- coding: utf-8 -*-
"""Genera el informe ES2 (Aplicaciones Móviles para IoT - TI3V42) en estilo institucional INACAP.

VERSIÓN ES2 (apps Android + servidor + nodo ESP32-C3). Produce tres salidas sincronizadas en la carpeta informe/:
1. Informe_ES2_Control_Acceso_IoT.html (editor interactivo estilo SARMAT/INACAP con barra de herramientas)
2. Informe_ES2_Control_Acceso_IoT.pdf  (exportación directa lista para lectura/entrega)
3. Informe_ES2_Control_Acceso_IoT.docx (documento Word con el mismo diseño, colores y figuras)

Uso: python informe_es2/generar_informe_es2.py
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
SALIDA_DOCX = os.path.join(BASE, "Informe_ES2_Control_Acceso_IoT.docx")
SALIDA_HTML = os.path.join(BASE, "Informe_ES2_Control_Acceso_IoT.html")
SALIDA_PDF = os.path.join(BASE, "Informe_ES2_Control_Acceso_IoT.pdf")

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
FECHA_ENTREGA = "Diciembre de 2026"
PIE_PAGINA = "INACAP - Aplicaciones Móviles para IoT (TI3V42) – Evaluación Sumativa 2"



# Secciones del informe (HTML editable). Se reutilizan tal cual para derivar el DOCX.
with open(os.path.join(BASE, "secciones_es2.html"), "r", encoding="utf-8") as f:
    SECCIONES = f.read().replace("@@PROYECTO@@", PROYECTO).replace("@@ASIGNATURA@@", ASIGNATURA)

# ==============================================================================
# 1. GENERACIÓN DEL INFORME INTERACTIVO HTML (ESTILO PROYECTO INTEGRADO / INACAP)
# ==============================================================================
HTML_CONTENT = f"""<!DOCTYPE html>
<html lang="es" data-rev="1">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Informe Evaluación Sumativa 2 - {PROYECTO}</title>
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
  @bottom-left{{-webkit-print-color-adjust:exact;print-color-adjust:exact;content:"INACAP - Aplicaciones Móviles para IoT (TI3V42) \\2013  Evaluación Sumativa 2";width:75%;border-top:.5mm solid #e30613;padding-top:3mm;vertical-align:top;font:8pt Helvetica,Arial,sans-serif;color:#646464}}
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
  @bottom-center{{-webkit-print-color-adjust:exact;print-color-adjust:exact;content:"INACAP - Aplicaciones Móviles para IoT (TI3V42) \\2014  Evaluación Sumativa 2";width:100%;border:0;padding:0 0 3.5mm;vertical-align:bottom;text-align:center;font:8pt Helvetica,Arial,sans-serif;color:#fff;background:linear-gradient(transparent 6mm,#e30613 6mm)}}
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
    <h1 class="tit">INFORME EVALUACIÓN SUMATIVA 2<br>SISTEMA DE CONTROL DE ACCESO FÍSICO INTELIGENTE HÍBRIDO</h1>
    <p class="sub">Unidades 2 y 3: Aplicaciones Móviles Android e Integración de Smart Devices. App Android en Kotlin con autenticación, almacenamiento local y sincronización, conectada de forma segura a un nodo IoT ESP32-C3 por WiFi y serial USB.</p>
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

{SECCIONES}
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
  download('Informe_ES2_Control_Acceso_IoT_v'+rev+'_'+user.replace(/[^\\w\\-]+/g,'_')+'.html',serialize());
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
run(ff_p, "INACAP - Aplicaciones Móviles para IoT (TI3V42) — Evaluación Sumativa 2", 8.5, color=BLANCO)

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
run(p_tit, "INFORME EVALUACIÓN SUMATIVA 2\n" + PROYECTO.upper(), 22, bold=True, color=OSCURO)

p_sub = doc.add_paragraph()
p_sub.paragraph_format.space_after = Pt(10)
run(
    p_sub,
    "Unidades 2 y 3: Aplicaciones Móviles Android e Integración de Smart Devices. App Android en Kotlin con autenticación, almacenamiento local y sincronización, conectada de forma segura a un nodo IoT ESP32-C3 por WiFi y serial USB.",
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
    ("1. Introducción y problemática", ""),
    ("2. Propuestas evaluadas y justificación", ""),
    ("3. Componentes utilizados", ""),
    ("4. Análisis de brechas de seguridad", ""),
    ("5. Integración de sensores y actuadores", ""),
    ("6. Programación de tareas de sensores y actuadores", ""),
    ("7. Lectura de señales de sensores por conexión inalámbrica", ""),
    ("8. Escritura de señales a actuadores por conexión inalámbrica", ""),
    ("9. Aplicaciones móviles y mockups", ""),
    ("10. Prototipo físico (Maqueta)", ""),
    ("11. Conclusiones y referencias", ""),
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
    run(pb, f"Pág. {pg_num}" if pg_num else "", 10.5, bold=True, color=OSCURO)


# ============================== SECCIONES DOCX (derivadas del HTML) ==============================
from html.parser import HTMLParser
import re as _re


class _Nodo:
    def __init__(self, tag, attrs):
        self.tag, self.attrs, self.hijos = tag, dict(attrs), []

    def clase(self):
        return self.attrs.get("class", "")


class _Arbol(HTMLParser):
    VACIAS = {"br", "img", "hr", "meta", "input"}

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.raiz = _Nodo("raiz", [])
        self.pila = [self.raiz]

    def handle_starttag(self, tag, attrs):
        n = _Nodo(tag, attrs)
        self.pila[-1].hijos.append(n)
        if tag not in self.VACIAS:
            self.pila.append(n)

    def handle_endtag(self, tag):
        if tag in self.VACIAS:
            return
        for i in range(len(self.pila) - 1, 0, -1):
            if self.pila[i].tag == tag:
                del self.pila[i:]
                break

    def handle_data(self, data):
        self.pila[-1].hijos.append(data)


def _texto(n):
    if isinstance(n, str):
        return n
    if n.tag == "br":
        return " "
    return "".join(_texto(h) for h in n.hijos)


def _limpio(s):
    return _re.sub(r"\s+", " ", s).strip()


def _inline(p, n, size=11, bold=False, italic=False, mono=False, color=TEXTO):
    if isinstance(n, str):
        t = _re.sub(r"\s+", " ", n)
        if t:
            run(p, t, size - (1 if mono else 0), bold=bold, italic=italic, color=color, font_name="Consolas" if mono else FUENTE)
        return
    if n.tag == "br":
        run(p, " ", size)
        return
    b = bold or n.tag in ("b", "strong")
    i = italic or n.tag in ("i", "em")
    m = mono or n.tag == "code"
    for h in n.hijos:
        _inline(p, h, size, b, i, m, color)


def _parrafo_rico(n, indent=True):
    p = doc.add_paragraph()
    p.paragraph_format.line_spacing = 1.35
    p.paragraph_format.space_after = Pt(6)
    if indent:
        p.paragraph_format.first_line_indent = Cm(0.8)
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    for h in n.hijos:
        _inline(p, h)
    return p


def _lista(n):
    ordenada = n.tag == "ol"
    k = 0
    for li in [h for h in n.hijos if not isinstance(h, str) and h.tag == "li"]:
        k += 1
        p = doc.add_paragraph()
        p.paragraph_format.left_indent = Cm(0.9)
        p.paragraph_format.first_line_indent = Cm(-0.5)
        p.paragraph_format.line_spacing = 1.25
        p.paragraph_format.space_after = Pt(4)
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        run(p, f"{k}. " if ordenada else "• ", bold=True, color=ROJO)
        for h in li.hijos:
            _inline(p, h)


def _tabla_html(n):
    filas = []
    for tr in _buscar(n, "tr"):
        celdas = [c for c in tr.hijos if not isinstance(c, str) and c.tag in ("th", "td")]
        filas.append(celdas)
    enc = [_limpio(_texto(c)) for c in filas[0]]
    cuerpo = filas[1:]
    ncol = len(enc)
    anchos = {2: [5.0, 12.0], 3: [4.2, 6.4, 6.4], 4: [3.8, 5.0, 3.8, 4.4], 5: [4.6, 3.0, 3.6, 3.2, 2.6]}[ncol]
    t = doc.add_table(rows=1 + len(cuerpo), cols=ncol)
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    t.style = "Table Grid"
    for j, h in enumerate(enc):
        c = t.rows[0].cells[j]
        c.width = Cm(anchos[j])
        run(c.paragraphs[0], h, 9, bold=True, color=BLANCO)
        fondo(c, "141414")
    for i, fila in enumerate(cuerpo):
        for j, celda in enumerate(fila):
            c = t.rows[i + 1].cells[j]
            c.width = Cm(anchos[j])
            for h in celda.hijos:
                _inline(c.paragraphs[0], h, size=9)
            fondo(c, "F0F0F0" if i % 2 == 1 else "FFFFFF")
    doc.add_paragraph().paragraph_format.space_after = Pt(2)


def _buscar(n, tag):
    out = []
    for h in n.hijos:
        if isinstance(h, str):
            continue
        if h.tag == tag:
            out.append(h)
        else:
            out.extend(_buscar(h, tag))
    return out


def _figura_html(n):
    img = _buscar(n, "img")[0]
    cap = _buscar(n, "figcaption")[0]
    ruta = os.path.join(BASE, img.attrs["src"].replace("/", os.sep))
    q = doc.add_paragraph()
    q.alignment = WD_ALIGN_PARAGRAPH.CENTER
    q.paragraph_format.keep_with_next = True
    if os.path.exists(ruta):
        q.add_run().add_picture(ruta, width=Cm(15.2))
    else:
        run(q, f"[PENDIENTE: insertar {img.attrs['src']}]", 10, italic=True, color=ROJO)
    c = doc.add_paragraph()
    c.paragraph_format.space_after = Pt(6)
    for h in cap.hijos:
        if not isinstance(h, str) and h.tag == "b":
            _inline(c, h, size=9, bold=True, color=OSCURO)
        else:
            _inline(c, h, size=9, color=GRIS)


def _codigo(n):
    p = doc.add_paragraph()
    p.paragraph_format.left_indent = Cm(0.8)
    p.paragraph_format.space_after = Pt(6)
    run(p, _texto(n).strip("\n"), 8.5, color=OSCURO, font_name="Consolas")


_arbol = _Arbol()
_arbol.feed(SECCIONES)
for _sec in _buscar(_arbol.raiz, "section"):
    _body = [h for h in _sec.hijos if not isinstance(h, str) and h.tag == "div"][0]
    for h in _body.hijos:
        if isinstance(h, str):
            continue
        if h.tag == "h1":
            titulo(_limpio(_texto(h)), page_break=True)
        elif h.tag == "h2":
            titulo(_limpio(_texto(h)), nivel=2)
        elif h.tag == "p":
            _parrafo_rico(h)
        elif h.tag in ("ul", "ol"):
            _lista(h)
        elif h.tag == "table":
            _tabla_html(h)
        elif h.tag == "figure":
            _figura_html(h)
        elif h.tag == "pre":
            _codigo(h)

doc.core_properties.author = " y ".join(AUTORES)
doc.core_properties.title = f"Informe ES2 - {PROYECTO}"
doc.core_properties.comments = ""
doc.core_properties.last_modified_by = " y ".join(AUTORES)
doc.save(SALIDA_DOCX)
print(f"[OK] DOCX generado: {SALIDA_DOCX}")

