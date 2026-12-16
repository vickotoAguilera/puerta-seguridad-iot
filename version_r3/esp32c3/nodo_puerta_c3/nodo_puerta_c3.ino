// Nodo PUERTA (actuador) - ESP32-C3 SuperMini
// Dos servos SG90 moviendo puertas tipo saloon (vaiven del viejo oeste), montadas en espejo.
//
// Flujo del sistema: App Escaner -> Servidor (POST /api/validar o /api/validar-rostro)
//   -> Servidor llama GET {PUERTA_URL}/abrir o /denegar -> este nodo mueve las puertas.
// Rutas HTTP (exigen cabecera X-Puerta-Token): /abrir, /denegar, /estado, /eventos
//   responden {"estado":"abierta|denegado|cerrada","wifi":true,"pendientes":N}
// Serial USB a 115200 (Monitor Serie o App Escaner por OTG): A = aprobar, D = denegar,
//   C = cerrar, E = estado en JSON. Sirve de contingencia si se cae el WiFi.
#include <ESP32Servo.h>
#include <Preferences.h>
#include <BLEDevice.h>
#include <BLEServer.h>
#include <BLEUtils.h>

#define USAR_WIFI 1  // 0 = solo pruebas por USB / BLE
#define USAR_BLE  1  // 1 = respaldo Bluetooth Low Energy (BLE GATT)

#if USAR_WIFI
#include <WiFi.h>
#include <WebServer.h>
#include "config_wifi.h"  // WIFI_SSID y WIFI_PASS (no subir con datos reales)
WebServer servidor(80);
bool ipInformada = false;
Preferences prefsWifi;
#endif

#if USAR_BLE
const char* BLE_NOMBRE        = "Puerta-IoT-C3";
const char* BLE_SERVICIO_UUID = "4fafc201-1fb5-459e-8fcc-c5c9c331914b";
const char* BLE_CARACT_UUID   = "beb5483e-36e1-4688-b7f5-ea07361b26a8";
BLECharacteristic* bleCaract = nullptr;
bool bleActivo = true;
#endif

// GPIO 2, 8 y 9 son pines de arranque del C3: no usarlos para los servos.
const int PIN_SERVO_IZQ = 3;
const int PIN_SERVO_DER = 4;

// Angulo del servo con la puerta cerrada (en el centro, para que pueda batir hacia ambos lados).
const int CENTRO_IZQ = 90;
const int CENTRO_DER = 90;
const int APERTURA   = 80;  // grados que se abre cada hoja

const unsigned long TIEMPO_ABIERTO_MS = 5000;
const unsigned long TIEMPO_ALERTA_MS  = 1500;
const unsigned long MS_POR_GRADO      = 6;  // velocidad del movimiento (mas alto = mas lento)

// Secuencias de angulo de la hoja (0 = cerrada, + = abierta, - = bate hacia el otro lado).
const int SEC_ABRIR[]   = { APERTURA };
const int SEC_VAIVEN[]  = { -30, 18, -9, 4, 0 };   // cierre con rebote amortiguado
const int SEC_DENEGAR[] = { 8, -8, 8, -8, 0 };     // traqueteo corto: acceso denegado
const int SEC_CERRAR[]  = { 0 };

Servo servoIzq;
Servo servoDer;

enum Estado { CERRADA, ABIERTA, DENEGADO };
Estado estado = CERRADA;
unsigned long inicioEstado = 0;

const int* secuencia = SEC_CERRAR;
int largoSecuencia = 1;
int indicePaso = 0;
int anguloActual = 0;
unsigned long ultimoPaso = 0;

void escribirPuertas(int angulo) {
  // Montaje en espejo: una hoja suma y la otra resta para abrir hacia el mismo lado.
  servoIzq.write(constrain(CENTRO_IZQ + angulo, 0, 180));
  servoDer.write(constrain(CENTRO_DER - angulo, 0, 180));
}

void reproducir(const int* sec, int largo) {
  secuencia = sec;
  largoSecuencia = largo;
  indicePaso = 0;
}

// Avanza 1 grado cada MS_POR_GRADO sin bloquear el loop.
void actualizarMovimiento() {
  if (indicePaso >= largoSecuencia) return;
  if (millis() - ultimoPaso < MS_POR_GRADO) return;
  ultimoPaso = millis();

  int objetivo = secuencia[indicePaso];
  if (anguloActual < objetivo) anguloActual++;
  else if (anguloActual > objetivo) anguloActual--;
  escribirPuertas(anguloActual);

  if (anguloActual == objetivo) indicePaso++;
}

#define LARGO(a) (sizeof(a) / sizeof(a[0]))

void cambiarEstado(Estado nuevo) {
  Estado anterior = estado;
  estado = nuevo;
  inicioEstado = millis();

  if (nuevo == ABIERTA) {
    reproducir(SEC_ABRIR, LARGO(SEC_ABRIR));
    Serial.println("[PUERTA] Acceso aprobado, puertas abiertas");
  } else if (nuevo == DENEGADO) {
    reproducir(SEC_DENEGAR, LARGO(SEC_DENEGAR));
    Serial.println("[PUERTA] Acceso denegado");
  } else if (anterior == ABIERTA) {
    reproducir(SEC_VAIVEN, LARGO(SEC_VAIVEN));
    Serial.println("[PUERTA] Cerrando con vaiven");
  } else {
    reproducir(SEC_CERRAR, LARGO(SEC_CERRAR));
    Serial.println("[PUERTA] Puertas cerradas");
  }
}

// Memoria temporal: ultimas ordenes en RAM (anillo). Si el servidor pierde contacto,
// al reconectar puede leerlas en /eventos. 50 eventos x 8 bytes = 400 B de 320 KB de RAM.
struct Evento { unsigned long ms; char origen; char orden; };  // origen: 'W' WiFi, 'S' serial, 'B' BLE
const int MAX_EVENTOS = 50;
Evento eventos[MAX_EVENTOS];
int totalEventos = 0;  // contador historico; el indice en el anillo es total % MAX
int pendientes = 0;    // eventos aun no leidos por el servidor

void registrarEvento(char origen, char orden) {
  eventos[totalEventos % MAX_EVENTOS] = { millis(), origen, orden };
  totalEventos++;
  if (pendientes < MAX_EVENTOS) pendientes++;
}

const char* textoEstado() {
  return estado == ABIERTA ? "abierta" : estado == DENEGADO ? "denegado" : "cerrada";
}

bool wifiConectado() {
#if USAR_WIFI
  return WiFi.status() == WL_CONNECTED;
#else
  return false;
#endif
}

String jsonEstado() {
  return String("{\"estado\":\"") + textoEstado() + "\",\"wifi\":" + (wifiConectado() ? "true" : "false") +
         ",\"pendientes\":" + pendientes + "}";
}

// Solo se aceptan ordenes conocidas; cualquier otro byte se ignora.
void procesarOrden(char c, char origen) {
  c = toupper(c);
  if (c == 'A') cambiarEstado(ABIERTA);
  else if (c == 'D') cambiarEstado(DENEGADO);
  else if (c == 'C') cambiarEstado(CERRADA);
  else if (c == 'E') { Serial.println(jsonEstado()); return; }
  else return;
  registrarEvento(origen, c);
}

#if USAR_WIFI
// Compara sin cortar en el primer caracter distinto, para no filtrar el token por tiempo de respuesta.
bool tokenValido(const String& recibido) {
  size_t largo = strlen(PUERTA_TOKEN);
  if (largo == 0 || recibido.length() != largo) return false;
  uint8_t diferencia = 0;
  for (size_t i = 0; i < largo; i++) diferencia |= recibido[i] ^ PUERTA_TOKEN[i];
  return diferencia == 0;
}

bool autorizado() {
  if (tokenValido(servidor.header("X-Puerta-Token"))) return true;
  servidor.send(401, "application/json", "{\"error\":\"token invalido\"}");
  Serial.println("[PUERTA] Orden rechazada: token invalido");
  return false;
}

void responderEstado() {
  servidor.send(200, "application/json", jsonEstado());
}

void ordenWifi(char orden) {
  if (!autorizado()) return;
  procesarOrden(orden, 'W');
  responderEstado();
}

void responderEventos() {
  if (!autorizado()) return;
  String json = "{\"eventos\":[";
  int desde = max(0, totalEventos - pendientes);
  for (int i = desde; i < totalEventos; i++) {
    const Evento& e = eventos[i % MAX_EVENTOS];
    if (i > desde) json += ",";
    json += String("{\"hace_ms\":") + (millis() - e.ms) + ",\"origen\":\"" + e.origen + "\",\"orden\":\"" + e.orden + "\"}";
  }
  json += "]}";
  pendientes = 0;
  servidor.send(200, "application/json", json);
}

// No bloquea: las puertas y el USB funcionan aunque el WiFi tarde o se caiga.
void conectarWifiGuardado() {
  prefsWifi.begin("wifi", true);
  String ssid = prefsWifi.getString("ssid", "");
  String pass = prefsWifi.getString("pass", "");
  prefsWifi.end();

  if (ssid.length() == 0 && strcmp(WIFI_SSID, "NOMBRE_RED") != 0) {
    ssid = WIFI_SSID;
    pass = WIFI_PASS;
  }
  if (ssid.length() > 0) {
    WiFi.begin(ssid.c_str(), pass.c_str());
    Serial.print("[PUERTA] Conectando a WiFi: ");
    Serial.println(ssid);
  } else {
    Serial.println("[PUERTA] Sin WiFi guardado. Usa conectar_esp_wifi.bat o config_wifi.h");
  }
}

void iniciarWifi() {
  WiFi.mode(WIFI_STA);
  WiFi.setAutoReconnect(true);
  WiFi.setTxPower(WIFI_POWER_8_5dBm);  // la antena del SuperMini conecta mejor con menos potencia
  conectarWifiGuardado();

  const char* cabeceras[] = { "X-Puerta-Token" };
  servidor.collectHeaders(cabeceras, 1);
  servidor.on("/abrir",   []() { ordenWifi('A'); });
  servidor.on("/denegar", []() { ordenWifi('D'); });
  servidor.on("/estado",  []() { if (autorizado()) responderEstado(); });
  servidor.on("/eventos", responderEventos);
  servidor.onNotFound([]() { servidor.send(404, "application/json", "{\"error\":\"ruta no existe\"}"); });
  servidor.begin();
}

// Informa la IP cada vez que conecta: es la que va en PUERTA_URL del servidor.
void vigilarWifi() {
  bool conectado = WiFi.status() == WL_CONNECTED;
  if (conectado && !ipInformada) {
    Serial.print("[PUERTA] WiFi OK. PUERTA_URL=http://");
    Serial.println(WiFi.localIP());
  } else if (!conectado && ipInformada) {
    Serial.println("[PUERTA] WiFi perdido, reintentando...");
  }
  ipInformada = conectado;
}
#endif

#if USAR_BLE
class CallbacksServidorBle : public BLEServerCallbacks {
  void onDisconnect(BLEServer* pServer) override {
    if (bleActivo) BLEDevice::startAdvertising();
  }
};

class CallbacksCaractBle : public BLECharacteristicCallbacks {
  void onWrite(BLECharacteristic* pChar) override {
    String val = pChar->getValue();
    if (val.length() > 0) {
      procesarOrden(val[0], 'B');
      pChar->setValue(jsonEstado().c_str());
    }
  }
  void onRead(BLECharacteristic* pChar) override {
    pChar->setValue(jsonEstado().c_str());
  }
};

void iniciarBle() {
  BLEDevice::init(BLE_NOMBRE);
  BLEServer* srv = BLEDevice::createServer();
  srv->setCallbacks(new CallbacksServidorBle());
  BLEService* svc = srv->createService(BLE_SERVICIO_UUID);
  bleCaract = svc->createCharacteristic(
    BLE_CARACT_UUID,
    BLECharacteristic::PROPERTY_READ | BLECharacteristic::PROPERTY_WRITE
  );
  bleCaract->setCallbacks(new CallbacksCaractBle());
  bleCaract->setValue(jsonEstado().c_str());
  svc->start();
  BLEAdvertising* adv = BLEDevice::getAdvertising();
  adv->addServiceUUID(BLE_SERVICIO_UUID);
  adv->setScanResponse(true);
  BLEDevice::startAdvertising();
  Serial.println("[PUERTA] BLE activo como Puerta-IoT-C3");
}
#endif

String bufferSerial = "";

void procesarLineaSerial(String linea) {
  linea.trim();
  if (linea.length() == 0) return;

  if (linea.length() == 1) {
    procesarOrden(linea[0], 'S');
    return;
  }

#if USAR_WIFI
  if (linea == "W:SCAN") {
    Serial.println("[WIFI] Escaneando redes 2.4 GHz...");
    int n = WiFi.scanNetworks();
    for (int i = 0; i < n; i++) {
      Serial.printf("RED:%d:%s:%d\n", i + 1, WiFi.SSID(i).c_str(), WiFi.RSSI(i));
    }
    Serial.println("FIN_SCAN");
    WiFi.scanDelete();
    return;
  }
  if (linea == "W:OFF") {
    WiFi.disconnect(true);
    ipInformada = false;
    Serial.println("[WIFI] Desconectado");
    return;
  }
  if (linea.startsWith("W:")) {
    String resto = linea.substring(2);
    int sep = resto.indexOf('|');
    if (sep > 0) {
      String ssid = resto.substring(0, sep);
      String pass = resto.substring(sep + 1);
      prefsWifi.begin("wifi", false);
      prefsWifi.putString("ssid", ssid);
      prefsWifi.putString("pass", pass);
      prefsWifi.end();
      ipInformada = false;
      WiFi.disconnect();
      WiFi.begin(ssid.c_str(), pass.c_str());
      Serial.print("[WIFI] Guardado y conectando a: ");
      Serial.println(ssid);
      return;
    }
  }
#endif

#if USAR_BLE
  if (linea == "B:ON") {
    bleActivo = true;
    BLEDevice::startAdvertising();
    Serial.println("[BLE] Activado (Puerta-IoT-C3)");
    return;
  }
  if (linea == "B:OFF") {
    bleActivo = false;
    BLEDevice::getAdvertising()->stop();
    Serial.println("[BLE] Desactivado");
    return;
  }
#endif

  // Si enviaron varios bytes sueltos (ej. "AA"), procesarlos uno por uno
  for (unsigned int i = 0; i < linea.length(); i++) procesarOrden(linea[i], 'S');
}

void setup() {
  Serial.begin(115200);
  delay(500);

  servoIzq.setPeriodHertz(50);
  servoDer.setPeriodHertz(50);
  servoIzq.attach(PIN_SERVO_IZQ, 500, 2400);
  servoDer.attach(PIN_SERVO_DER, 500, 2400);
  escribirPuertas(0);

#if USAR_WIFI
  iniciarWifi();
#endif
#if USAR_BLE
  iniciarBle();
#endif

  Serial.println("[PUERTA] Listo. Ordenes: A = aprobar, D = denegar, C = cerrar, E = estado");
}

void loop() {
#if USAR_WIFI
  servidor.handleClient();
  vigilarWifi();
#endif

  while (Serial.available() > 0) {
    char c = (char)Serial.read();
    if (c == '\n' || c == '\r') {
      if (bufferSerial.length() > 0) {
        procesarLineaSerial(bufferSerial);
        bufferSerial = "";
      }
    } else {
      bufferSerial += c;
      // Si es una orden de 1 letra sin salto de linea y no empieza con W: o B:, actuar al instante
      if (bufferSerial.length() == 1 && strchr("aAdDcCeE", c) != nullptr) {
        procesarOrden(c, 'S');
        bufferSerial = "";
      }
    }
  }

  actualizarMovimiento();

  unsigned long transcurrido = millis() - inicioEstado;
  if (estado == ABIERTA && transcurrido >= TIEMPO_ABIERTO_MS) cambiarEstado(CERRADA);
  if (estado == DENEGADO && transcurrido >= TIEMPO_ALERTA_MS) cambiarEstado(CERRADA);
}
