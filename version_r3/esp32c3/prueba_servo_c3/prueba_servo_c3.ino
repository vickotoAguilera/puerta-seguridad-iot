// Prueba de cableado: barre un servo de 30 a 150 grados sin parar en GPIO 0 a 4 a la vez.
// Sirve para confirmar que la senal llega al servo sin importar en que fila quedo el cable.
#include <ESP32Servo.h>

const int PINES[] = { 0, 1, 2, 3, 4 };
const int CANTIDAD = sizeof(PINES) / sizeof(PINES[0]);
Servo servos[CANTIDAD];

void moverTodos(int angulo) {
  for (int i = 0; i < CANTIDAD; i++) servos[i].write(angulo);
}

void setup() {
  Serial.begin(115200);
  for (int i = 0; i < CANTIDAD; i++) {
    servos[i].setPeriodHertz(50);
    servos[i].attach(PINES[i], 500, 2400);
  }
  Serial.println("[PRUEBA] Barriendo servo en GPIO 0-4");
}

void loop() {
  moverTodos(30);
  Serial.println("[PRUEBA] 30 grados");
  delay(1200);
  moverTodos(150);
  Serial.println("[PRUEBA] 150 grados");
  delay(1200);
}
