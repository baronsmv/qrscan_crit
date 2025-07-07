### 1. Levanta un contenedor de Redis con Docker

Abre una terminal y ejecuta:

```bash
docker run -d --name redis-server -p 6379:6379 redis
```

* `-d`: corre en segundo plano
* `--name redis-server`: le pones un nombre al contenedor
* `-p 6379:6379`: expone el puerto 6379 para que tu app pueda conectarse
* `redis`: imagen oficial de Redis en Docker Hub

Esto descargará la imagen si no la tienes y levantará Redis en el puerto 6379.

---

### 2. Verifica que Redis esté corriendo en Docker

```bash
docker ps
```

Deberías ver el contenedor `redis-server` activo.

Puedes conectarte al contenedor para hacer pruebas:

```bash
docker exec -it redis-server redis-cli ping
```

Si responde `PONG`, está listo.

---

### 3. Configura tu `settings.py` para que use Redis del contenedor Docker

Como levantaste Redis en el localhost (puerto 6379) y lo expones directamente, tu configuración `CHANNEL_LAYERS` en
Django sigue igual:

```python
CHANNEL_LAYERS = {
    "default": {
        "BACKEND": "channels_redis.core.RedisChannelLayer",
        "CONFIG": {
            "hosts": [("127.0.0.1", 6379)],
        },
    },
}
```

Si usas Docker para todo (Django + Redis), entonces tendrás que usar el nombre del servicio (por ejemplo `redis-server`)
como host, pero si solo Redis está en Docker y Django corre localmente, `127.0.0.1` funciona.

---

### 4. Si quieres usar Docker Compose para Django + Redis juntos

Puedes crear un archivo `docker-compose.yml` para levantar Redis y tu app en conjunto.

Ejemplo básico:

```yaml
version: '3'

services:
  redis:
    image: redis
    ports:
      - "6379:6379"

  web:
    build: ../scripts
    command: uvicorn qrscan.asgi:application --host 0.0.0.0 --port 8000 --reload
    volumes:
      - .:/app
    ports:
      - "8000:8000"
    depends_on:
      - redis
    environment:
      - REDIS_HOST=redis
```

En este caso, dentro de tu `settings.py`:

```python
import os

REDIS_HOST = os.getenv("REDIS_HOST", "127.0.0.1")

CHANNEL_LAYERS = {
    "default": {
        "BACKEND": "channels_redis.core.RedisChannelLayer",
        "CONFIG": {
            "hosts": [(REDIS_HOST, 6379)],
        },
    },
}
```

Así, tu app Django dentro del contenedor usará `redis` (el nombre del servicio) para conectarse a Redis.

---

### 5. Levantar todo con Docker Compose

Ejecuta:

```bash
docker-compose up --build
```

Esto levantará Redis y tu app Django (si tienes el Dockerfile configurado).
