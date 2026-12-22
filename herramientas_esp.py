"""Utilidad para configurar WiFi del ESP32-C3 por USB y controlarlo por Bluetooth (BLE)."""
import argparse
import asyncio
import os
import re
import sys
import time
from pathlib import Path

import serial
import serial.tools.list_ports
from bleak import BleakClient, BleakScanner

BLE_NOMBRE = "Puerta-IoT-C3"
BLE_CARACT_UUID = "beb5483e-36e1-4688-b7f5-ea07361b26a8"
RAIZ = Path(__file__).resolve().parent


def elegir_puerto() -> str:
    puertos = list(serial.tools.list_ports.comports())
    if not puertos:
        print("No se detecto ningun ESP32 conectado por USB.")
        sys.exit(1)
    if len(puertos) == 1:
        print(f"Puerto detectado: {puertos[0].device} ({puertos[0].description})")
        return puertos[0].device

    print("Puertos seriales disponibles:")
    for i, p in enumerate(puertos, 1):
        print(f"  [{i}] {p.device} - {p.description}")
    idx = int(input("Elige el numero de puerto: ").strip()) - 1
    return puertos[idx].device


def actualizar_env_puerta_url(url: str) -> None:
    env_path = RAIZ / ".env"
    if not env_path.exists():
        return
    contenido = env_path.read_text(encoding="utf-8")
    if re.search(r"^PUERTA_URL=.*$", contenido, flags=re.MULTILINE):
        nuevo = re.sub(r"^PUERTA_URL=.*$", f"PUERTA_URL={url}", contenido, flags=re.MULTILINE)
    else:
        nuevo = contenido.rstrip() + f"\nPUERTA_URL={url}\n"
    env_path.write_text(nuevo, encoding="utf-8")
    print(f"Actualizado .env con PUERTA_URL={url}")


def modo_wifi() -> None:
    puerto = elegir_puerto()
    print("Conectando al ESP32-C3 por USB (115200 baudios)...")
    with serial.Serial(puerto, 115200, timeout=1) as ser:
        time.sleep(0.5)
        ser.reset_input_buffer()
        ser.write(b"W:OFF\n")
        time.sleep(0.5)
        ser.reset_input_buffer()
        ser.write(b"W:SCAN\n")

        redes: list[tuple[str, str]] = []
        inicio = time.time()
        print("Buscando redes WiFi 2.4 GHz...")
        while time.time() - inicio < 12:
            linea = ser.readline().decode("utf-8", errors="ignore").strip()
            if not linea:
                continue
            if linea.startswith("RED:"):
                partes = linea.split(":", 3)
                if len(partes) == 4:
                    redes.append((partes[2], partes[3]))
            elif linea == "FIN_SCAN":
                break

        if not redes:
            print("No se encontraron redes. Puedes escribir el nombre manualmente.")
            ssid = input("Nombre de la red WiFi (SSID): ").strip()
        else:
            print("\nRedes encontradas:")
            for i, (ssid_i, rssi) in enumerate(redes, 1):
                print(f"  [{i}] {ssid_i} ({rssi} dBm)")
            eleccion = input("\nElige el numero de red (o escribe el nombre): ").strip()
            if eleccion.isdigit() and 1 <= int(eleccion) <= len(redes):
                ssid = redes[int(eleccion) - 1][0]
            else:
                ssid = eleccion

        clave = input(f"Contraseña para '{ssid}': ")
        ser.write(f"W:{ssid}|{clave}\n".encode("utf-8"))
        print("\nEsperando IP del ESP32-C3...")

        inicio = time.time()
        url_encontrada = None
        while time.time() - inicio < 15:
            linea = ser.readline().decode("utf-8", errors="ignore").strip()
            if not linea:
                continue
            print(" ", linea)
            m = re.search(r"PUERTA_URL=(http://\S+)", linea)
            if m:
                url_encontrada = m.group(1)
                break

        if url_encontrada:
            actualizar_env_puerta_url(url_encontrada)
            resp = input("\nReiniciar contenedor API de Docker para aplicar la IP? [S/n]: ").strip().lower()
            if resp in ("", "s", "si"):
                os.system("docker compose -p aplicacionesmoviles up -d api")
        else:
            print("\nNo se recibio IP en 15 s. Verifica la contraseña o que la red sea 2.4 GHz.")


async def modo_ble() -> None:
    print(f"Buscando dispositivo Bluetooth '{BLE_NOMBRE}'...")
    dispositivo = await BleakScanner.find_device_by_name(BLE_NOMBRE, timeout=10.0)
    if not dispositivo:
        print(f"No se encontro '{BLE_NOMBRE}'. Asegurate de que el ESP32-C3 este encendido y Bluetooth activado en Windows.")
        return

    print(f"Conectando a {dispositivo.name} ({dispositivo.address})...")
    async with BleakClient(dispositivo) as client:
        print("Conectado por Bluetooth (BLE)!")
        while True:
            print("\nControl de puerta por Bluetooth:")
            print("  [A] Abrir puerta")
            print("  [D] Denegar (traqueteo)")
            print("  [C] Cerrar puerta")
            print("  [E] Consultar estado")
            print("  [Q] Salir")
            op = input("Elige una opcion: ").strip().upper()
            if op == "Q":
                break
            if op not in ("A", "D", "C", "E"):
                print("Opcion no valida.")
                continue
            await client.write_gatt_char(BLE_CARACT_UUID, op.encode("utf-8"), response=True)
            estado = await client.read_gatt_char(BLE_CARACT_UUID)
            print("Respuesta ESP32:", estado.decode("utf-8", errors="ignore"))


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--modo", choices=("wifi", "ble"), required=True)
    args = parser.parse_args()
    if args.modo == "wifi":
        modo_wifi()
    else:
        asyncio.run(modo_ble())


if __name__ == "__main__":
    main()
