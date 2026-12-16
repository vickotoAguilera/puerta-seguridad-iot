// Prueba de contacto: GPIO 0-4 con pull-up interno. Si un pin se une al riel GND
// con un cable y marca 0, ese pin y el pin GND de la placa hacen buen contacto.
const int PINES[] = { 0, 1, 2, 3, 4 };
const int CANTIDAD = sizeof(PINES) / sizeof(PINES[0]);

void setup() {
  Serial.begin(115200);
  for (int i = 0; i < CANTIDAD; i++) pinMode(PINES[i], INPUT_PULLUP);
}

void loop() {
  Serial.print("[CONTACTO]");
  for (int i = 0; i < CANTIDAD; i++) {
    Serial.print(" GPIO");
    Serial.print(PINES[i]);
    Serial.print("=");
    Serial.print(digitalRead(PINES[i]) == LOW ? "GND" : "libre");
  }
  Serial.println();
  delay(500);
}
