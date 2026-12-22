@echo off
chcp 65001 >nul
title Control de Acceso IoT - Servidor y Utilidades
cd /d "%~dp0"

echo ========================================================
echo   CONTROL DE ACCESO IoT - INICIO DE SERVIDOR
echo ========================================================
echo.

docker info >nul 2>&1
if errorlevel 1 (
    echo [AVISO] Docker Desktop no responde. Intentando iniciar...
    if exist "C:\Program Files\Docker\Docker\Docker Desktop.exe" (
        start "" "C:\Program Files\Docker\Docker\Docker Desktop.exe"
        echo Esperando a que Docker Desktop este listo...
        :wait_docker
        timeout /t 3 /nobreak >nul
        docker info >nul 2>&1
        if errorlevel 1 goto wait_docker
    ) else (
        echo [ERROR] No se encontro Docker Desktop. Abrelo manualmente y reintenta.
        pause
        exit /b 1
    )
)

echo [1/3] Levantando PostgreSQL y API FastAPI...
docker compose -p aplicacionesmoviles up -d
if errorlevel 1 (
    echo [ERROR] No se pudieron levantar los contenedores.
    pause
    exit /b 1
)

echo [2/3] Esperando que la API responda en /salud...
set /a TRIES=0
:wait_api
set /a TRIES+=1
powershell -NoProfile -Command "try { $r = Invoke-RestMethod http://localhost:8000/salud -TimeoutSec 2; if ($r.ok) { exit 0 } } catch {}; exit 1" >nul 2>&1
if errorlevel 1 (
    if %TRIES% GEQ 20 (
        echo [ERROR] La API no respondio despues de varios intentos. Revisa: docker logs aplicacionesmoviles-api-1
        pause
        exit /b 1
    )
    timeout /t 2 /nobreak >nul
    goto wait_api
)
echo [OK] Servidor y PostgreSQL activos.

echo [3/3] Detectando IP local activa para el celular...
set "LAN_IP=desconocida"
for /f "usebackq delims=" %%I in (`powershell -NoProfile -Command "(Get-NetIPConfiguration | Where-Object { $_.NetAdapter.Status -eq 'Up' -and $_.IPv4DefaultGateway -ne $null -and $_.InterfaceAlias -notmatch 'vEthernet|WSL|Docker|Loopback' } | Select-Object -First 1).IPv4Address.IPAddress"`) do set "LAN_IP=%%I"
if "%LAN_IP%"=="desconocida" (
    for /f "usebackq delims=" %%I in (`powershell -NoProfile -Command "(Get-NetIPAddress -AddressFamily IPv4 | Where-Object { $_.InterfaceAlias -notmatch 'Loopback|vEthernet|WSL|Docker' -and $_.IPAddress -notlike '169.254.*' -and $_.IPAddress -notlike '192.168.56.*' } | Select-Object -First 1 -ExpandProperty IPAddress)"`) do set "LAN_IP=%%I"
)

powershell -NoProfile -Command "if (Get-NetFirewallRule -DisplayName 'ControlAccesoIoT_8000' -ErrorAction SilentlyContinue) { exit 0 } else { exit 1 }" >nul 2>&1
if errorlevel 1 (
    echo [AVISO] El Firewall de Windows puede bloquear el puerto 8000 por WiFi.
    echo         Usa la opcion [4] de este menu UNA sola vez si la app se queda cargando.
)

set "ADB=%LOCALAPPDATA%\Android\Sdk\platform-tools\adb.exe"
if exist "%ADB%" (
    "%ADB%" reverse tcp:8000 tcp:8000 >nul 2>&1
    if not errorlevel 1 (
        echo [OK] Cable USB detectado: adb reverse tcp:8000 activado ^(puedes usar http://localhost:8000^)
    )
)

echo.
echo ========================================================
echo   CONEXION DESDE LA APP ESCANER
echo     Por WiFi  : http://%LAN_IP%:8000
echo     Por USB   : http://localhost:8000  ^(con adb reverse^)
echo     Panel Web : http://localhost:8000/panel
echo ========================================================

:menu
echo.
echo Elige una opcion:
echo   [1] Abrir Panel Web del Guardia en el navegador
echo   [2] Ver ID y Clave Secreta para la app "Mi acceso" (QR)
echo   [3] Activar adb reverse (conectar celular por cable USB)
echo   [4] Abrir puerto 8000 en el Firewall de Windows (Admin)
echo   [5] Salir (el servidor sigue corriendo en Docker)
echo.
set /p "OP=Opcion: "

if "%OP%"=="1" (
    start "" "http://localhost:8000/panel"
    goto menu
)
if "%OP%"=="2" (
    echo.
    echo --- Credenciales para la app "Mi acceso" (QR dinamico) ---
    docker exec aplicacionesmoviles-db-1 psql -U acceso -d acceso -c "SELECT u.id AS numero_usuario, u.nombre, u.secreto AS clave_secreta, COUNT(r.id) AS rostros FROM usuarios u LEFT JOIN rostros r ON r.usuario_id = u.id GROUP BY u.id, u.nombre, u.secreto ORDER BY u.id;"
    echo.
    goto menu
)
if "%OP%"=="3" (
    if exist "%ADB%" (
        "%ADB%" reverse tcp:8000 tcp:8000
        if not errorlevel 1 (
            echo [OK] adb reverse activado. Usa http://localhost:8000 en la app.
        ) else (
            echo [AVISO] No hay celular autorizado por USB. Revisa la depuracion USB.
        )
    ) else (
        echo [ERROR] No se encontro adb en %ADB%
    )
    goto menu
)
if "%OP%"=="4" (
    echo Solicitando permisos de administrador para abrir TCP 8000 ^(solo red local^)...
    powershell -NoProfile -Command "Start-Process powershell -Verb RunAs -ArgumentList '-NoProfile -Command Remove-NetFirewallRule -DisplayName ControlAccesoIoT_8000 -ErrorAction SilentlyContinue; New-NetFirewallRule -DisplayName ControlAccesoIoT_8000 -Direction Inbound -Protocol TCP -LocalPort 8000 -Action Allow -Profile Any -RemoteAddress LocalSubnet; Write-Host Listo! Puerto 8000 permitido en la red local.; pause'"
    goto menu
)
if "%OP%"=="5" exit /b 0
goto menu
