# Control de Acceso Físico Inteligente Híbrido — Aplicaciones Móviles para IoT (INACAP TI3V42)

**Creadores:** Víctor Aguilera y Brayan Castillo

Sistema integral de control de acceso físico inteligente e híbrido desarrollado para **"Aplicaciones Móviles para IoT" (TI3V42)**. Evoluciona desde la simulación inicial con microcontroladores (Unidad 1 / ES1), pasando por aplicaciones móviles Android en Kotlin, biometría facial local (FaceNet TFLite), QR dinámico TOTP, comunicación inalámbrica híbrida (**WiFi HTTP + BLE GATT + USB OTG**), persistencia en **PostgreSQL 16 con Docker** y validación completa de la maqueta física con **ESP32-C3 SuperMini** (Unidad 2 y Unidad 3 / ES2–ES3).

---

## Arquitectura y evolución del proyecto

| Etapa | Ubicación | Descripción |
| :--- | :--- | :--- |
| **ES1 — Prototipo simulado** | `simulacion/`, `version_r3/simulacion/` | Prototipo inicial con ESP32 en Wokwi y versión Arduino UNO R3 + Bluetooth HC-05. |
| **ES2 / ES3 — Solución completa** | `app_usuario/`, `app_escaner/`, `servidor/`, `version_r3/esp32c3/` | Dos apps Android en Kotlin + Compose, API FastAPI + PostgreSQL 16 en Docker, panel web del guardia y nodo puerta ESP32-C3 real con WiFi, BLE GATT y USB OTG. |

### Componentes principales

| Componente | Tecnología | Función principal |
| :--- | :--- | :--- |
| **App Usuario (`app_usuario/`)** | Kotlin, Jetpack Compose, ZXing, Keystore AES-GCM | Genera el **QR dinámico TOTP (HMAC-SHA1, 30 s)** 100% sin internet (`minSdk 24`). Mantiene `FLAG_SECURE` activo en compilación `release` (en `debug` se desactiva solo para evidencias). |
| **App Escáner (`app_escaner/`)** | Kotlin, CameraX (frontal/trasera), ML Kit, TensorFlow Lite (`facenet.tflite`), SQLite, WorkManager, `usb-serial-for-android` | Lee QR o rostro (vector 128-D, nunca guarda fotos), valida contra la API, incluye **barra de acciones inferior**, pantalla **Personas** (listar y eliminar solo rostro o persona completa), enrolamiento facial **atómico con consistencia por pares (`≥ 0.50`)**, cola offline fail-secure y control manual WiFi / USB OTG. |
| **Servidor y BD (`servidor/`, `docker-compose.yml`)** | FastAPI (Python 3.12), PostgreSQL 16, SQLAlchemy, Pydantic, `scrypt` | Login con bloqueo (5 intentos / 5 min), Bearer tokens guardados como SHA-256, RBAC (`operador`/`admin`), endpoints `POST /api/usuarios/con-rostro`, `GET/DELETE /api/usuarios`, `DELETE /api/rostros/{id}`, `GET /api/accesos` con nombres reales, sincronización idempotente de lotes y **Panel Web del Guardia (`/panel`)**. |
| **Nodo Puerta (`version_r3/esp32c3/nodo_puerta_c3/`)** | ESP32-C3 SuperMini + 2 servomotores SG90 | Puertas tipo *saloon* en espejo (`GPIO 3` y `GPIO 4`, PWM 50 Hz no bloqueante). Rutas HTTP protegidas con `X-Puerta-Token` (`/abrir`, `/denegar`, `/estado`, `/eventos`), respaldo **BLE GATT (`Puerta-IoT-C3`)**, provisión WiFi en NVS y contingencia Serial USB a 115200 baudios (`A`, `D`, `C`, `E`). |

---

## Novedades de la versión ES3

- **Enrolamiento facial atómico y consistente:** captura primero 5 muestras verificando similitud coseno por pares (`≥ 0.50`) para evitar mezclar dos rostros distintos, y luego crea usuario + vectores en una sola transacción (`POST /api/usuarios/con-rostro`, cero usuarios huérfanos).
- **Gestión completa de personas:** nueva pantalla **Personas** (`GET /api/usuarios`) para ver cuántos vectores tiene cada usuario y elegir entre **Solo rostro** (`DELETE /api/rostros/{id}`) o **Eliminar persona** (`DELETE /api/usuarios/{id}`), conservando la auditoría en `accesos` (`usuario_id = NULL`).
- **Interfaz ergonómica:** encabezado limpio y **barra de navegación inferior** en la App Escáner (`Cámara | Enrolar | Personas | Puerta | Historial | Salir`).
- **Nombres reales en historial y panel web:** `GET /api/accesos` y `/panel` muestran el nombre real de la persona (con escape XSS).
- **Scripts de arranque rápido:** nuevo [`iniciar_servidor.bat`](iniciar_servidor.bat) (Docker + detección automática de IP activa + `adb reverse` + menú para ver credenciales QR y abrir puerto 8000 en Firewall) y mejora en `herramientas_esp.py` (`W:OFF` antes de `W:SCAN` y `-p aplicacionesmoviles`).
- **Pruebas automatizadas:** **24/24 pruebas aprobadas** en `servidor/tests/test_api.py` (incluyendo multi-persona, rechazo de rostros mezclados, atomicidad y borrado preservando historial) + tests unitarios JUnit en Android (`PoliticasTest` y `TotpTest`).

---

## Cómo levantar el sistema en laboratorio o con hotspot

### 1. Variables de entorno (`.env`)
Copia `.env.example` a `.env` en la raíz (nunca subas `.env` a GitHub):
```ini
DB_PASSWORD=...
API_KEY_ESCANER=...
API_KEY_ADMIN=...
ADMIN_USUARIO=guardia
ADMIN_CONTRASENA=...
PUERTA_URL=http://<IP_DEL_ESP32>
PUERTA_TOKEN=<TOKEN_COMPARTIDO>
UMBRAL_ROSTRO=0.70
MARGEN_ROSTRO=0.05
```

### 2. Conectar el ESP32-C3 por WiFi (2,4 GHz o hotspot del celular)
1. Activa el hotspot del celular en banda **2,4 GHz**.
2. Conecta el ESP32-C3 por USB al PC y ejecuta **`conectar_esp_wifi.bat`**.
3. Elige la red, ingresa la contraseña y el script guarda el WiFi en NVS, actualiza `PUERTA_URL` en `.env` y reinicia el contenedor `api`.

### 3. Iniciar servidor y obtener la URL para la App Escáner
Ejecuta **`iniciar_servidor.bat`**, que:
- inicia Docker Desktop si está cerrado y levanta `db` + `api`,
- espera a `http://localhost:8000/salud`,
- muestra la IP activa para la App Escáner (`http://<IP>:8000`) y activa `adb reverse` si hay celular por USB,
- incluye menú para abrir **`/panel`**, consultar `ID` y `clave secreta` para la App *Mi acceso* y permitir TCP `8000` en el Firewall de Windows (`LocalSubnet`).

### 4. Pruebas automatizadas
```powershell
# Backend (FastAPI + SQLite aislada)
docker run --rm -v "${PWD}\servidor:/app" -w /app python:3.12-slim bash -c "pip install -q -r requirements-dev.txt && python -m pytest -v; rm -f prueba_api.db"

# App Escáner (JDK 21 + Android SDK)
cd app_escaner
.\gradlew.bat testDebugUnitTest assembleDebug --no-daemon
```

---

## Evidencias reales del proyecto (maqueta, servidor y apps)

### 1. Maqueta final armada y cableada en laboratorio (ESP32-C3 + 2 × SG90)
![Maqueta final cerrada](evidencias/maqueta_final_cerrada.jpg)

### 2. Accionamiento de las puertas tipo *saloon* abiertas
![Maqueta final abierta](evidencias/maqueta_final_abierta.jpg)

### 3. Detalle del cableado final del ESP32-C3 SuperMini en protoboard
![Cableado final ESP32-C3](evidencias/esp32c3_cableado_final.jpg)

### 4. Enlace WiFi real del ESP32-C3 al hotspot del celular (`PUERTA_URL`)
![ESP32 WiFi OK](evidencias/esp32_wifi_ok_real.png)

### 5. Arranque automatizado del servidor con `iniciar_servidor.bat`
![Inicio del servidor](evidencias/servidor_iniciar_bat.jpg)

### 6. Panel Web del Guardia (`/panel`) en vivo con nombres reales
![Panel del Guardia](evidencias/panel_guardia_real.png)

### 7. App Escáner ES3 — Personas, historial real y control de puerta
![App Escáner ES3](evidencias/app_es3_vistas.png)

### 8. App Usuario (*Mi acceso*) — Activación y QR dinámico TOTP
![App Usuario QR](evidencias/app_es3_qr.png)

### Evidencias previas del proceso de armado
- ![Estructura de acrílico inicial](evidencias/maqueta_acrilico_servos.jpg)
- ![ESP32-C3 en protoboard inicial](evidencias/esp32c3_protoboard.jpg)
- ![Vista superior inicial](evidencias/maqueta_vista_superior.jpg)
