#!/bin/bash

# Iniciar el serial listener en segundo plano
# echo "[INFO] Iniciando serial_listener.py..."
# python core/serial_listener.py &

# Iniciar Uvicorn como servidor ASGI
echo "[INFO] Iniciando Uvicorn..."
exec uvicorn qrscan.asgi:application --host 0.0.0.0 --port 8000 --reload
