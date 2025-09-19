@echo off
setlocal

echo [INFO] Verificando si Docker está corriendo...

:: Intenta correr un comando docker simple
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
docker compose up --build
