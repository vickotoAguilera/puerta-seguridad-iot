# Plan del proyecto: Sistema de Control de Acceso Físico Inteligente Híbrido

Asignatura: Aplicaciones Móviles para IoT (TI3V42), INACAP Sede Santiago Sur
Sección: 2026/P TI3V42/V-FB50-N4-P14-C1/V Santiago Sur FB5
Docente: Emilio Gonzalo Soto Rojas
Integrantes: Víctor Aguilera, Brayan Castillo
Evaluación: Sumativa Unidad 1 (ES1), en dupla, 5 semanas. Entrega de sketches por el AAI (no se acepta correo).

## Objetivo
Prototipo IoT con **al menos dos microcontroladores** con sensores y actuadores, comunicados por WiFi, más un informe INACAP guiado por la rúbrica (100 puntos), con mockups y pantallazos de las apps.

## Arquitectura
- **Nodo SENSOR** (ESP32 + HC-SR04): detecta presencia y reporta al servidor por HTTP POST (JSON) cuando cambia el estado.
- **Nodo PUERTA** (ESP32 + servo SG90 + LED verde/rojo): recibe la orden del servidor (`/abrir`, `/denegar`, `/estado`) o por serial (`A`/`D`) y acciona la barrera.
- **Servidor central** (PC, docker-compose): API en Python (FastAPI/Django) + base de datos; valida rostro (vectores, no fotos) o QR dinámico (TOTP).
- **App Escáner (tótem)**: Kotlin + CameraX, lee rostro/QR y lo envía al servidor.
- **App Usuario**: Kotlin, genera el QR dinámico con Android Keystore.
- Si se usa un solo equipo: panel en Next.js en el PC y Kotlin en el celular.

## Rúbrica (100 pts) y dónde se cubre
| Criterio | Pts | Evidencia |
|---|---|---|
| 1.1.1.1 Componentes | 10 | Tabla de componentes y arquitectura |
| 1.1.2.2 Brechas de seguridad | 10 | Tabla de 8 brechas con mitigaciones |
| 1.1.3.3 Integración sensores/actuadores | 20 | Tabla de pines y circuitos |
| 1.1.3.4 Programación de tareas | 20 | Sketches (.ino) |
| 1.1.4.5 Lectura inalámbrica | 20 | POST JSON y monitor serie |
| 1.1.4.6 Escritura inalámbrica | 20 | Rutas HTTP y estado de actuadores |

## Estructura de carpetas
```
aplicaciones moviles/
├── PLAN.md / TAREAS.md
├── .env                 (tokens Wokwi, NO se sube)
├── .env.example
├── .gitignore
├── simulacion/
│   ├── nodo_puerta/     (.ino, diagram.json, wokwi.toml)
│   └── nodo_sensor/     (.ino, diagram.json, wokwi.toml)
└── informe/
    ├── generar_informe.py
    ├── assets/logo_inacap.jpg
    ├── figuras/         (capturas y mockups; se insertan al generar)
    └── Informe_ES1_Control_Acceso_IoT.docx
```

## Herramientas
- Simulación: **Wokwi** (`wokwi-cli` en `C:\Users\Vickoto\bin\wokwi-cli.exe`, token en `.env`). Tinkercad no tiene API: sus capturas se sacan a mano.
- Compilación: `arduino-cli` (`C:\Program Files\Arduino CLI\`) con core `esp32:esp32` y librería `ESP32Servo`.
- Informe: `python-docx` (`informe/generar_informe.py`).
- Android Studio: está en el disco D:; conectarlo cuando toque la parte Kotlin.

## Reglas del proyecto
- Los tokens van solo en `.env` (ignorado por git). Nunca en el chat ni en el código.
- No dejar rastro de herramientas de asistencia en commits, código ni documentos (ver `.gitignore`).
- No inventar resultados: las mediciones del informe salen de las simulaciones reales.
- Plan Wokwi gratis: 50 min de simulación cada 30 días y 5 min por sesión; usar con cuidado.

## Pendientes de decisión
- Confirmar la carrera que aparece en el encabezado ("Analista Programador").
- Confirmar si el docente exige una portada específica.
- Definir si el servidor real corre en un PC con Docker o solo se simula en esta unidad.
