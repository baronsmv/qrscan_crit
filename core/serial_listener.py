import os
import sys
import threading
import time

import django
import keyboard
import serial
from asgiref.sync import async_to_sync
from channels.layers import get_channel_layer
from serial.tools import list_ports

# Configura Django para poder usar su ORM y settings
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.append(BASE_DIR)

from utils.logger import get_logger

logger = get_logger("serial_listener")

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "qrscan.settings")
django.setup()

# Parámetros serial y lógica de filtrado
baudrate = 9600
sleep_time = 1
wait_time = 2
input_text = "BOTON: 2"
serial_keywords = ("CH340", "USB", "SERIAL")

# Inicializar capa de canales
channel_layer = get_channel_layer()
ultimo_tiempo = 0  # compartido entre hilos


def detectar_puerto():
    puertos = list_ports.comports()
    for p in puertos:
        if any(keyword in p.description for keyword in serial_keywords):
            logger.info(f"Puerto compatible detectado: {p.device}")
            return p.device
    logger.warning("No se detectó ningún puerto compatible.")
    return None


def decrementar_contador():
    from core.models import Contador

    contador, _ = Contador.objects.get_or_create(pk=1)
    logger.info(f"Contador recibido desde base de datos: {contador}")
    if contador.restantes > 0:
        contador.restantes -= 1
        contador.save()
        logger.debug(f"Contador decrementado. Restantes: {contador.restantes}")
    else:
        logger.warning("Contador ya está en 0. No se puede decrementar.")
    return contador.restantes


def disparar_evento():
    global ultimo_tiempo
    ahora = time.time()
    if ahora - ultimo_tiempo > wait_time:
        restantes = decrementar_contador()
        ultimo_tiempo = ahora

        async_to_sync(channel_layer.group_send)(
            "boton",
            {
                "type": "boton.presionado",
                "restantes": restantes,
            },
        )
        logger.info(f"Evento disparado. Restantes: {restantes}")
    else:
        logger.debug("Evento ignorado por tiempo de espera mínimo.")


# ⌨️ Captura tecla espacio para pruebas con keyboard
def iniciar_escucha_teclado():
    logger.info("Keyboard listener iniciado.")
    try:
        keyboard.on_press_key("space", lambda _: disparar_evento())
        keyboard.wait()
    except Exception as e:
        logger.exception("Keyboard listener falló.")


def escuchar_serial():
    global ultimo_tiempo
    ser = None
    while True:
        if ser is None or not ser.is_open:
            puerto_actual = detectar_puerto()
            if puerto_actual:
                try:
                    ser = serial.Serial(puerto_actual, baudrate, timeout=1)
                    logger.info(f"Conectado a puerto serial: {puerto_actual}")
                except serial.SerialException as e:
                    logger.error(f"No se pudo abrir el puerto serial: {e}")
                    ser = None
            else:
                logger.info("Esperando dispositivo serial...")
                time.sleep(sleep_time)
                continue

        try:
            linea = ser.readline().decode("utf-8", errors="ignore").strip()
            if linea:
                logger.debug(f"Línea recibida desde serial: {linea}")
            if linea and input_text in linea:
                logger.info(f"Línea válida detectada: {linea}")
                disparar_evento()
        except (serial.SerialException, OSError) as e:
            logger.error(f"Conexión serial perdida: {e}")
            if ser:
                ser.close()
                ser = None
            time.sleep(sleep_time)


if __name__ == "__main__":
    logger.info("Iniciando listener de serial y teclado...")
    threading.Thread(target=iniciar_escucha_teclado, daemon=True).start()
    escuchar_serial()  # bloqueante (principal)
