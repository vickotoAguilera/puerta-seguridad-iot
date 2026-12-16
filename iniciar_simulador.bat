@echo off
title Simulador Maqueta ESP32 - Gemelo Digital
echo ========================================================
echo   INICIANDO GEMELO DIGITAL / SIMULADOR ESP32 IOT
echo ========================================================
echo Abriendo simulador en puerto 8080...
start http://localhost:8080
python "%~dp0simulacion\simulador_maqueta_esp32.py"
pause

