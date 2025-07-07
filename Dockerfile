# Usamos imagen oficial de Python
FROM python:3.12-slim

# Variables de entorno para que Python no genere .pyc y buffer stdout
ENV PYTHONDONTWRITEBYTECODE 1
ENV PYTHONUNBUFFERED 1

# Directorio de trabajo dentro del contenedor
WORKDIR /app

# Copiamos requirements para instalarlos primero (cache)
COPY requirements.txt /app/

# Instalamos dependencias (incluyendo uvicorn, channels, channels-redis, etc)
RUN pip install --upgrade pip
RUN pip install -r requirements.txt

# Copiamos todo el proyecto
COPY . /app/

# Exponemos el puerto donde uvicorn correrá
EXPOSE 8000

# Copiamos el entrypoint y damos permisos de ejecución
COPY scripts/entrypoint.sh /app/scripts/entrypoint.sh
RUN chmod +x /app/scripts/entrypoint.sh

# Usamos el script como entrypoint
ENTRYPOINT ["/app/scripts/entrypoint.sh"]