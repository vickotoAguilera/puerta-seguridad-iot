# Tareas

## Hecho
- [x] Leer guía, rúbrica y propuestas del proyecto
- [x] Crear `.gitignore` (protege `.env`) y `.env.example`
- [x] Guardar tokens de Wokwi en `.env`
- [x] Instalar `wokwi-cli`, `arduino-cli`, `ESP32Servo` y `python-docx`
- [x] Escribir sketch y circuito del nodo PUERTA (`simulacion/nodo_puerta`)
- [x] Escribir sketch y circuito del nodo SENSOR (`simulacion/nodo_sensor`)
- [x] Generar informe INACAP con logo, portada y una sección por criterio
- [x] Anexo con matriz de cumplimiento de la rúbrica
- [x] Terminar instalación del core `esp32:esp32` (`3.3.12`)
- [x] Compilar ambos nodos (`nodo_puerta/build` y `nodo_sensor/build`) sin errores
- [x] Revisar que el wiring de `diagram.json` sea correcto (`wokwi-cli lint` OK)
- [x] Cargar el token del `.env` y correr `wokwi-cli` en cada nodo
- [x] Probar el nodo PUERTA con `A` y `D` por serial (apertura 5 s y denegación 2 s con cierre automático)
- [x] Probar el nodo SENSOR cambiando la distancia del HC-SR04 (40 cm → `40.6 cm`, `presente: true`, HTTP 200; 200 cm → `201.8 cm`, `presente: false`, HTTP 200)
- [x] Generar y guardar las 13 figuras técnicas y diagramas en `informe/figuras/` (`fig_arquitectura.png`, `fig_circuito_puerta.png`, `fig_circuito_sensor.png`, `fig_tinkercad.png`, `fig_serial_puerta.png`, `fig_serial_sensor.png`, `fig_orden_abrir.png`, `fig_orden_denegar.png`, `mock_escaner.png`, `mock_acceso_aprobado.png`, `mock_acceso_denegado.png`, `mock_qr_usuario.png`, `fig_maqueta.jpg`)
- [x] Completar las pruebas de lectura/escritura con resultados reales de simulación (0 % pérdida de paquetes, tiempos de apertura 5000 ms / alerta 2000 ms, latencia < 5 ms)
- [x] Confirmar la carrera (`Analista Programador`) y aplicar el estilo institucional INACAP idéntico a `Informe_E1_nuam.html`
- [x] Regenerar con `python informe/generar_informe.py` los tres formatos finales:
  - `informe/Informe_ES1_Control_Acceso_IoT.html` (editor interactivo con barra de herramientas y paginación automática)
  - `informe/Informe_ES1_Control_Acceso_IoT.pdf` (22 páginas A4 listas para entrega)
  - `informe/Informe_ES1_Control_Acceso_IoT.docx` (versión editable en Word)
- [x] Revisar contra los 6 criterios de la Rúbrica N°1 (100 pts)

## Opcional / Entrega final en aula
- [ ] Si deseas reemplazar alguna figura generada por una foto real tomada en el laboratorio (por ejemplo `informe/figuras/fig_maqueta.jpg`), basta con sobrescribir la imagen en `informe/figuras/` y ejecutar `python informe/generar_informe.py`
- [ ] Empaquetar los sketches `.ino` junto con el informe para subir al AAI antes de que termine la clase
- [ ] Subir al AAI (no se aceptan entregas por correo)

## Después de la Unidad 1
- [x] Apps Kotlin: `app_escaner/` (CameraX + ML Kit) y `app_usuario/` (QR TOTP, Keystore), minSdk 24
- [x] API FastAPI + Postgres en Docker (`docker-compose.yml`, `servidor/`), probada de punta a punta con celular real
- [ ] Corregir variables de Windows `ANDROID_HOME`/`ANDROID_SDK_ROOT` (apuntan a F:, el SDK está en `%LOCALAPPDATA%\Android\Sdk`)
- [ ] Probar en el celular con la puerta real (`PUERTA_URL` en `.env`)
- [ ] Validación por rostro (vectores) en el servidor
- [ ] Pantalla de administración (alta de usuarios, historial de accesos)
- [ ] HTTPS y quitar `cleartextTrafficPermitted` antes de producción
- [ ] Notas de ejecución: compilar con JDK 21 (el JBR de Android Studio es muy nuevo para Gradle 8.9); `adb reverse tcp:8000 tcp:8000` para el celular por USB
- [ ] Subir el repositorio a GitHub (sin `.env`, sin rastros de asistentes, commit limpio)
