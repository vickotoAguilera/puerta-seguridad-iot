// Nodo SENSOR (entrada) - ESP32
// Mide con HC-SR04 si hay una persona frente a la barrera y reporta
// el evento al servidor por WiFi (HTTP POST). Segundo microcontrolador del sistema.
#include <WiFi.h>
#include <HTTPClient.h>

const char* WIFI_SSID = "Wokwi-GUEST";
const char* WIFI_PASS = "";
// En el prototipo real: IP del PC con docker-compose, p.ej. http://192.168.1.50:8000/api/presencia
const char* URL_SERVIDOR = "http://httpbin.org/post";

const int PIN_TRIG = 5;
const int PIN_ECHO = 18;
const int PIN_LED  = 2;

const float DISTANCIA_UMBRAL_CM = 60.0;
const unsigned long INTERVALO_MS = 500;

bool personaPresente = false;
unsigned long ultimaLectura = 0;

float medirDistanciaCm() {
  digitalWrite(PIN_TRIG, LOW);
  delayMicroseconds(2);
  digitalWrite(PIN_TRIG, HIGH);
  delayMicroseconds(10);
  digitalWrite(PIN_TRIG, LOW);
  long duracion = pulseIn(PIN_ECHO, HIGH, 30000);
  if (duracion == 0) return 999.0;
  return duracion * 0.0343 / 2.0;
}

void reportarPresencia(bool presente, float distancia) {
  if (WiFi.status() != WL_CONNECTED) return;
  HTTPClient http;
  http.begin(URL_SERVIDOR);
  http.addHeader("Content-Type", "application/json");
  String cuerpo = String("{\"nodo\":\"sensor-entrada\",\"presente\":") + (presente ? "true" : "false") +
                  ",\"distancia_cm\":" + String(distancia, 1) + "}";
  int codigo = http.POST(cuerpo);
  Serial.print("[SENSOR] POST ");
  Serial.print(cuerpo);
  Serial.print(" -> HTTP ");
  Serial.println(codigo);
  http.end();
}

void setup() {
  Serial.begin(115200);
  pinMode(PIN_TRIG, OUTPUT);
  pinMode(PIN_ECHO, INPUT);
  pinMode(PIN_LED, OUTPUT);

  WiFi.begin(WIFI_SSID, WIFI_PASS);
  Serial.print("Conectando a WiFi");
  while (WiFi.status() != WL_CONNECTED) {
    delay(250);
    Serial.print(".");
  }
  Serial.print("\nWiFi OK, IP: ");
  Serial.println(WiFi.localIP());
}

void loop() {
  if (millis() - ultimaLectura < INTERVALO_MS) return;
  ultimaLectura = millis();

  float distancia = medirDistanciaCm();
  bool presente = distancia < DISTANCIA_UMBRAL_CM;
  digitalWrite(PIN_LED, presente ? HIGH : LOW);

  if (presente != personaPresente) {
    personaPresente = presente;
    reportarPresencia(presente, distancia);
  }
}
