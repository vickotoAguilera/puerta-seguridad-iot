# Versiones del proyecto (ES1)

| Carpeta | Contenido | Cuándo usarla |
|---|---|---|
| `informe/` + `simulacion/` | Versión con **2 ESP32** (WiFi/HTTP). El informe aclara que la placa final proyectada es el Arduino UNO R3. | Respaldo: si no alcanza el tiempo para la versión R3. |
| `version_r3/` | Versión con **2 Arduino UNO R3** + módulos Bluetooth HC-05. Sketches, simulación Wokwi, figuras e informe propios. | Versión principal. |
| `respaldo_esp32_original/` | Copia intacta del estado previo a los cambios (sin binarios de compilación). | Solo por seguridad; no se edita. |

## Regenerar informes
- ESP32: `python informe/generar_informe.py`
- R3: figuras con `generar_circuitos_wokwi.py`, `generar_figuras_html.py` y `generar_figuras_r3.py` (monitores serie), todos en `version_r3/informe/` (solo si cambian), y luego `python version_r3/informe/generar_informe_r3.py`
  (el texto del informe R3 está en `version_r3/informe/secciones_r3.html`; el DOCX se deriva de ese mismo archivo).

## Sketches para subir al AAI
- ESP32: `simulacion/nodo_puerta/nodo_puerta.ino`, `simulacion/nodo_sensor/nodo_sensor.ino`
- R3: `version_r3/simulacion/nodo_puerta_r3/nodo_puerta_r3.ino`, `version_r3/simulacion/nodo_sensor_r3/nodo_sensor_r3.ino`

## Capturas reales
Si quieren reemplazar un esquema por una captura real del editor de Wokwi: subir `diagram.json` a wokwi.com, tomar la captura y guardarla en `version_r3/informe/figuras/` con el mismo nombre (`fig_circuito_sensor_r3.png`, `fig_circuito_puerta_r3.png`); luego regenerar el informe.
