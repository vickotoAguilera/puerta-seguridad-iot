# Control de Acceso Físico Inteligente Híbrido — Aplicaciones Móviles para IoT (INACAP TI3V42)

**Creadores:** Brayan y Víctor

Bienvenidos a nuestro proyecto del módulo **"Aplicaciones Móviles para IoT" (TI3V42)**. Es un sistema de control de acceso físico inteligente e híbrido que evoluciona desde un prototipo inicial de simulación con microcontroladores (Unidad 1 / ES1), pasando por la arquitectura móvil en Android con Kotlin, biometría facial, QR dinámico TOTP, comunicación inalámbrica + contingencia USB OTG y persistencia en PostgreSQL con Docker (Unidad 2 y Unidad 3 / ES2).

Este README es nuestro **diario de trabajo**: vamos registrando los avances del código, las pruebas en dispositivos reales y el armado físico de la maqueta con el ESP32-C3.

---

# Unidad 1 / Evaluación 1 — Prototipo IoT y Simulación (Diario de trabajo)

### Qué construimos en la primera etapa

Diseñamos la arquitectura base del sistema separando la detección, la validación y el accionamiento físico de la puerta:
- `simulacion/` — prototipo inicial con dos ESP32 en Wokwi (nodo sensor + nodo puerta).
- `version_r3/` — versión con **Arduino UNO R3 + módulos Bluetooth HC-05** y su informe técnico completo (`version_r3/informe/`).
- `informe/` — documentación técnica de la primera entrega.

---

# Unidad 2 y Unidad 3 — Aplicaciones Android, Servidor Docker y ESP32-C3 (Diario de trabajo)

> Acá registramos la evolución del proyecto hacia la solución completa en dispositivos reales: dos aplicaciones Android en **Kotlin + Jetpack Compose**, un backend **FastAPI + PostgreSQL 16 en Docker**, un **panel web para el guardia** y el firmware del **ESP32-C3 SuperMini** conectado por WiFi (y USB OTG como contingencia).

### Arquitectura de la solución

| Componente | Tecnología | Función principal |
| :--- | :--- | :--- |
| **App Usuario (`app_usuario/`)** | Kotlin, Jetpack Compose, ZXing | Genera el **QR dinámico TOTP (HMAC-SHA1)** cada 30 segundos sin depender de internet (`minSdk 24`, compatible con Android 7.0+). |
| **App Escáner (`app_escaner/`)** | Kotlin, CameraX (frontal y trasera), ML Kit, TensorFlow Lite (`facenet.tflite`), `usb-serial-for-android` | Lee el QR y captura el rostro con ambas cámaras, valida contra el servidor, guarda cola offline en SQLite y envía órdenes por USB OTG si cae el WiFi. |
| **Servidor y Base de Datos (`servidor/`, `docker-compose.yml`)** | FastAPI (Python 3.12), PostgreSQL 16, SQLAlchemy, Pydantic | Autenticación de operadores con Bearer Token, validación TOTP y vectorial facial, registro de intentos en BD y **Panel Web del Guardia** (`/panel`). |
| **Nodo Puerta (`version_r3/esp32c3/nodo_puerta_c3/`)** | ESP32-C3 SuperMini + 2 servomotores SG90 | Recibe órdenes HTTP (`/abrir`, `/denegar`, `/estado`, `/eventos`) protegidas con `X-Puerta-Token` y responde también por Serial USB a 115200 baudios (`A`, `D`, `C`, `E`). |

---

### Cómo levantar el servidor y la base de datos en Docker

**Paso 1 — Variables de entorno (`.env`):**
Copiamos `.env.example` a `.env` en la raíz del proyecto y definimos las credenciales del guardia inicial y la puerta:
```ini
DB_PASSWORD=...
API_KEY_ESCANER=...
API_KEY_ADMIN=...
ADMIN_USUARIO=guardia
ADMIN_CONTRASENA=...
PUERTA_URL=http://<IP_DEL_ESP32>
PUERTA_TOKEN=<TOKEN_COMPARTIDO>
```

**Paso 2 — Levantar PostgreSQL y la API:**
```powershell
docker compose up -d --build
```
Con eso quedan corriendo:
- `db` (`postgres:16-alpine`) con persistencia en volumen `pgdata`.
- `api` (`FastAPI` + `uvicorn`) escuchando en el puerto `8000`:
  - Salud del sistema: `http://localhost:8000/salud`
  - **Panel Web del Guardia:** `http://localhost:8000/panel` (muestra en vivo si los accesos fueron aprobados o denegados, el motivo y controles manuales de puerta).

---

### Cómo usar las dos apps en los celulares (Brayan y Víctor)

1. **Celular Usuario (`app_usuario`):** genera el QR dinámico TOTP de acceso.
2. **Celular Escáner (`app_escaner`):** en la pantalla de inicio de sesión se ingresa la URL del servidor en la red WiFi local (por ejemplo `http://192.168.1.103:8000`) y las credenciales de operador. Permite alternar entre **cámara frontal y trasera** para escanear tanto el QR como el rostro.
3. **Firmware ESP32-C3:** cargar `version_r3/esp32c3/nodo_puerta_c3/nodo_puerta_c3.ino` configurando `config_wifi.h` con la misma red WiFi 2.4 GHz y el `PUERTA_TOKEN`.

---

### Evidencias del proceso de armado del proyecto (Maqueta y ESP32-C3)

#### 1. Estructura de acrílico con los dos servomotores SG90 montados
![Estructura de acrílico y servomotores SG90](evidencias/maqueta_acrilico_servos.jpg)

#### 2. ESP32-C3 SuperMini montado en protoboard para pruebas de conexión
![ESP32-C3 SuperMini en protoboard](evidencias/esp32c3_protoboard.jpg)

#### 3. Vista superior de la maqueta en proceso de armado e integración
![Vista superior de la maqueta](evidencias/maqueta_vista_superior.jpg)
