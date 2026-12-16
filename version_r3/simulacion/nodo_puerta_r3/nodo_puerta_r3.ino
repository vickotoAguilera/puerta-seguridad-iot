// Nodo PUERTA (actuador) - Arduino UNO R3
// Recibe por Bluetooth (modulo HC-05, serial transparente) el aviso del Nodo SENSOR
// y las ordenes 'A' (aprobar) / 'D' (denegar). Tambien acepta 'A'/'D' por USB.
#include <SoftwareSerial.h>
#include <Servo.h>

const int PIN_SERVO = 9;
const int PIN_VERDE = 7;
const int PIN_ROJO  = 8;
const int PIN_BT_RX = 10;  // recibe desde TX del HC-05
const int PIN_BT_TX = 11;  // envia hacia RX del HC-05 (divisor 1k/2k)

const int ANGULO_CERRADO = 0;
const int ANGULO_ABIERTO = 90;
const unsigned long TIEMPO_ABIERTO_MS = 5000;
const unsigned long TIEMPO_ALERTA_MS  = 2000;

Servo barrera;
SoftwareSerial bluetooth(PIN_BT_RX, PIN_BT_TX);

enum Estado { CERRADA, ABIERTA, DENEGADO };
Estado estado = CERRADA;
unsigned long inicioEstado = 0;
String linea = "";

void cambiarEstado(Estado nuevo) {
  estado = nuevo;
  inicioEstado = millis();
  digitalWrite(PIN_VERDE, nuevo == ABIERTA ? HIGH : LOW);
  digitalWrite(PIN_ROJO,  nuevo == DENEGADO ? HIGH : LOW);
  barrera.write(nuevo == ABIERTA ? ANGULO_ABIERTO : ANGULO_CERRADO);
  Serial.println(nuevo == ABIERTA ? "[PUERTA] Acceso aprobado, barrera abierta"
               : nuevo == DENEGADO ? "[PUERTA] Acceso denegado"
               : "[PUERTA] Barrera cerrada");
  bluetooth.println(nuevo == ABIERTA ? "estado:abierta" : nuevo == DENEGADO ? "estado:denegado" : "estado:cerrada");
}

void procesarOrden(char c) {
  if (c == 'A') cambiarEstado(ABIERTA);
  else if (c == 'D') cambiarEstado(DENEGADO);
}

// Las lineas JSON del Nodo SENSOR llegan completas; las ordenes A/D son de 1 caracter.
void leerPuerto(Stream &puerto, const char *origen) {
  while (puerto.available() > 0) {
    char c = puerto.read();
    if (c == '\n') {
      if (linea.startsWith("{")) {
        Serial.print("[PUERTA] ");
        Serial.print(origen);
        Serial.print(" RX <- ");
        Serial.println(linea);
        if (linea.indexOf("\"presente\":true") >= 0)
          Serial.println("[PUERTA] Presencia detectada, esperando validacion (A/D)");
      }
      linea = "";
    } else if (c == 'A' || c == 'D') {
      procesarOrden(c);
    } else if (c != '\r') {
      linea += c;
      if (linea.length() > 120) linea = "";
    }
  }
}

void setup() {
  Serial.begin(9600);
  bluetooth.begin(9600);
  pinMode(PIN_VERDE, OUTPUT);
  pinMode(PIN_ROJO, OUTPUT);
  barrera.attach(PIN_SERVO);
  cambiarEstado(CERRADA);
  Serial.println("[PUERTA] Listo. Esperando orden (A=aprobar, D=denegar)...");
}

void loop() {
  leerPuerto(bluetooth, "BT");
  leerPuerto(Serial, "USB");

  unsigned long transcurrido = millis() - inicioEstado;
  if (estado == ABIERTA && transcurrido >= TIEMPO_ABIERTO_MS) cambiarEstado(CERRADA);
  if (estado == DENEGADO && transcurrido >= TIEMPO_ALERTA_MS) cambiarEstado(CERRADA);
}
