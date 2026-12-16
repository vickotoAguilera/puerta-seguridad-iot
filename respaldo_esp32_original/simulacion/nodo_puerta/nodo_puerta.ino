// Nodo PUERTA (actuador) - ESP32
// Recibe la orden del servidor por WiFi (HTTP) o por serial ('A' / 'D')
// y acciona el servo (barrera) y los LEDs de estado.
#include <WiFi.h>
#include <WebServer.h>
#include <ESP32Servo.h>

const char* WIFI_SSID = "Wokwi-GUEST";
const char* WIFI_PASS = "";

const int PIN_SERVO = 18;
const int PIN_VERDE = 26;
const int PIN_ROJO  = 27;

const int ANGULO_CERRADO = 0;
const int ANGULO_ABIERTO = 90;
const unsigned long TIEMPO_ABIERTO_MS = 5000;
const unsigned long TIEMPO_ALERTA_MS  = 2000;

Servo barrera;
WebServer servidor(80);

enum Estado { CERRADA, ABIERTA, DENEGADO };
Estado estado = CERRADA;
unsigned long inicioEstado = 0;

void cambiarEstado(Estado nuevo) {
  estado = nuevo;
  inicioEstado = millis();
  digitalWrite(PIN_VERDE, nuevo == ABIERTA ? HIGH : LOW);
  digitalWrite(PIN_ROJO,  nuevo == DENEGADO ? HIGH : LOW);
  barrera.write(nuevo == ABIERTA ? ANGULO_ABIERTO : ANGULO_CERRADO);
  Serial.println(nuevo == ABIERTA ? "[PUERTA] Acceso aprobado, barrera abierta"
               : nuevo == DENEGADO ? "[PUERTA] Acceso denegado"
               : "[PUERTA] Barrera cerrada");
}

void responderEstado() {
  const char* txt = estado == ABIERTA ? "abierta" : estado == DENEGADO ? "denegado" : "cerrada";
  servidor.send(200, "application/json", String("{\"estado\":\"") + txt + "\"}");
}

void setup() {
  Serial.begin(115200);
  pinMode(PIN_VERDE, OUTPUT);
  pinMode(PIN_ROJO, OUTPUT);
  barrera.attach(PIN_SERVO);
  cambiarEstado(CERRADA);

  WiFi.begin(WIFI_SSID, WIFI_PASS);
  Serial.print("Conectando a WiFi");
  while (WiFi.status() != WL_CONNECTED) {
    delay(250);
    Serial.print(".");
  }
  Serial.print("\nWiFi OK, IP: ");
  Serial.println(WiFi.localIP());

  servidor.on("/abrir",   []() { cambiarEstado(ABIERTA);  responderEstado(); });
  servidor.on("/denegar", []() { cambiarEstado(DENEGADO); responderEstado(); });
  servidor.on("/estado",  responderEstado);
  servidor.begin();
  Serial.println("Esperando orden del servidor (A=aprobar, D=denegar)...");
}

void loop() {
  servidor.handleClient();

  if (Serial.available() > 0) {
    char orden = Serial.read();
    if (orden == 'A') cambiarEstado(ABIERTA);
    else if (orden == 'D') cambiarEstado(DENEGADO);
  }

  unsigned long transcurrido = millis() - inicioEstado;
  if (estado == ABIERTA && transcurrido >= TIEMPO_ABIERTO_MS) cambiarEstado(CERRADA);
  if (estado == DENEGADO && transcurrido >= TIEMPO_ALERTA_MS) cambiarEstado(CERRADA);
}
