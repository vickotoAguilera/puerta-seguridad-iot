@echo off
title Control Bluetooth (BLE) del ESP32-C3
cd /d "%~dp0"
python "%~dp0herramientas_esp.py" --modo ble
echo.
pause
