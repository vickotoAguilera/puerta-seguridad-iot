// Nodo SENSOR (entrada) - Arduino UNO R3
// Mide con HC-SR04 si hay una persona frente a la barrera y envia el evento
// por Bluetooth (modulo HC-05, serial transparente) al Nodo PUERTA.
#include <SoftwareSerial.h>

const int PIN_TRIG = 9;
const int PIN_ECHO = 8;
const int PIN_LED  = 13;
const int PIN_BT_RX = 10;  // recibe desde TX del HC-05 (via divisor de voltaje no necesario en este sentido)
const int PIN_BT_TX = 11;  // envia hacia RX del HC-05 (usar divisor 1k/2k: HC-05 trabaja a 3,3 V)

const float DISTANCIA_UMBRAL_CM = 60.0;
const unsigned long INTERVALO_MS = 500;

SoftwareSerial bluetooth(PIN_BT_RX, PIN_BT_TX);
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
  String cuerpo = String("{\"nodo\":\"sensor-entrada\",\"presente\":") + (presente ? "true" : "false") +
                  ",\"distancia_cm\":" + String(distancia, 1) + "}";
  bluetooth.println(cuerpo);          // hacia el Nodo PUERTA por Bluetooth
  Serial.print("[SENSOR] BT TX -> ");  // copia en el monitor serie USB
  Serial.println(cuerpo);
}

void setup() {
  Serial.begin(9600);
  bluetooth.begin(9600);
  pinMode(PIN_TRIG, OUTPUT);
  pinMode(PIN_ECHO, INPUT);
  pinMode(PIN_LED, OUTPUT);
  Serial.println("[SENSOR] Listo. Enlace Bluetooth HC-05 a 9600 baudios");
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
