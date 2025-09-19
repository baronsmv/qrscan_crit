@echo off
setlocal

echo [INFO] Verificando si Docker está corriendo...
docker info >nul 2>&1

if %ERRORLEVEL% neq 0 (
    echo [INFO] Docker no está corriendo. Iniciando Docker Desktop...
    start "" /min "C:\Program Files\Docker\Docker\Docker Desktop.exe"

    echo [INFO] Esperando que Docker inicie...
    :wait_docker
    timeout /t 2 >nul
    docker info >nul 2>&1
    if %ERRORLEVEL% neq 0 (
        goto wait_docker
    )
    echo [INFO] Docker está listo.
) else (
    echo [INFO] Docker ya está en ejecución.
)

echo [INFO] Activando entorno virtual de Python...
call .venv\Scripts\activate

echo [INFO] Iniciando listener serial en Windows...
start "Serial Listener" cmd /k python core\serial_listener.py

echo [INFO] Levantando servicios Docker (web + redis)...
start "Docker Compose" cmd /k docker compose up --build

:: Esperar a que http://localhost:8000/ esté disponible
echo [INFO] Esperando a que el servidor esté disponible en http://localhost:8000/ ...
:wait_server
curl --silent --head http://localhost:8000/ | find "200 OK" >nul
if %ERRORLEVEL% neq 0 (
    timeout /t 2 >nul
    goto wait_server
)

echo [INFO] Servidor disponible. Abriendo navegador...
start "" http://localhost:8000/
