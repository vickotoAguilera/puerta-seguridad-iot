@echo off
title Configurar WiFi del ESP32-C3
cd /d "%~dp0"
python "%~dp0herramientas_esp.py" --modo wifi
echo.
pause
