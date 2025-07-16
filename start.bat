@echo off

echo [INFO] Activando entorno virtual de Python...
call .venv\Scripts\activate

echo [INFO] Iniciando listener serial en Windows...
start "Serial Listener" cmd /k python core\serial_listener.py

echo [INFO] Levantando servicios Docker (web + redis)...
docker compose up --build