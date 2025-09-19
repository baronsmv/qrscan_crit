import os
import sys
import time
from pathlib import Path
from random import choice
from threading import Thread
from typing import Optional, Dict

import django
import serial
from asgiref.sync import async_to_sync
from channels.layers import get_channel_layer
from pygame import mixer
from serial.tools import list_ports

# Configurar entorno Django
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.append(BASE_DIR)
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "qrscan.settings")
django.setup()

from core.models import Contador
from utils.config import config
from utils.logger import get_logger

logger = get_logger("serial_listener")

# Configuración
serial_cfg: Dict = config.get("serial", {})

BAUDRATE: int = serial_cfg.get("baudrate", 9600)
RECONNECTION_TIME: float = serial_cfg.get("tiempo_reconexión", 1)
WAIT_TIME: float = serial_cfg.get("tiempo_espera", 0.3)
INPUT_TEXT: str = serial_cfg.get("texto_entrada", "BOTON: 2")
SERIAL_KEYWORDS: list[str] = serial_cfg.get(
    "palabras_clave", ["CH340", "USB", "SERIAL"]
)

sound_path = Path("BASE_DIR") / "media" / "sounds"
sound = (
    sound_path.is_dir() and len(sound_effects := tuple(sound_path.glob("*.ogg"))) > 0
)
if sound:
    try:
        mixer.init()
    except Exception as e:
        print(
            "No se pudo inicializar el audio, posiblemente no se encuentra el dispositivo de audio:",
            e,
        )
        sound = False


channel_layer = get_channel_layer()
ultimo_tiempo: float = 0  # Control de tiempo entre eventos


def reproducir_sonido():
    mixer.Sound(choice(sound_effects)).play()


def detectar_puerto() -> Optional[str]:
    """
    Detecta y retorna el primer puerto serial compatible disponible.
    """
    for puerto in list_ports.comports():
        if any(keyword in puerto.description for keyword in SERIAL_KEYWORDS):
            logger.info(f"Puerto compatible detectado: {puerto.device}")
            return puerto.device
    logger.warning("No se detectó ningún puerto compatible.")
    return None


def decrementar_contador() -> int:
    """
    Disminuye el valor del contador en la base de datos, si es mayor que cero.

    Returns:
        int: Valor actualizado del contador.
    """
    contador, _ = Contador.objects.get_or_create(pk=1)
    logger.info(f"Contador actual: {contador.restantes}")
    if contador.restantes > 0:
        contador.restantes -= 1
        contador.save()
        logger.debug(f"Contador decrementado a {contador.restantes}")
    else:
        logger.warning("Contador ya está en 0.")
    return contador.restantes


def disparar_evento() -> None:
    """
    Dispara un evento a través de Django Channels si se ha cumplido el tiempo mínimo desde el último evento.
    """
    global ultimo_tiempo
    ahora = time.time()

    if ahora - ultimo_tiempo > WAIT_TIME:
        restantes = decrementar_contador()
        ultimo_tiempo = ahora

        if sound:
            Thread(target=reproducir_sonido, daemon=True).start()

        async_to_sync(channel_layer.group_send)(
            "boton",
            {"type": "boton.presionado", "restantes": restantes},
        )
        logger.info(f"Evento enviado. Restantes: {restantes}")
    else:
        logger.debug("Evento ignorado por espera mínima.")


def escuchar_serial() -> None:
    """
    Escucha continuamente un puerto serial en busca de una línea específica para disparar un evento.
    """
    ser: Optional[serial.Serial] = None

    while True:
        if ser is None or not ser.is_open:
            puerto_actual = detectar_puerto()
            if puerto_actual:
                try:
                    ser = serial.Serial(puerto_actual, BAUDRATE, timeout=1)
                    logger.info(f"Conectado al puerto: {puerto_actual}")
                except serial.SerialException as e:
                    logger.error(f"Error al abrir puerto: {e}")
                    ser = None
            else:
                logger.info("Esperando dispositivo serial...")
                time.sleep(RECONNECTION_TIME)
                continue

        try:
            linea = ser.readline().decode("utf-8", errors="ignore").strip()
            if linea:
                logger.debug(f"Recibido: {linea}")
                if INPUT_TEXT in linea:
                    logger.info(f"Línea válida detectada: {linea}")
                    disparar_evento()
        except (serial.SerialException, OSError) as e:
            logger.error(f"Conexión perdida: {e}")
            if ser:
                ser.close()
                ser = None
            time.sleep(RECONNECTION_TIME)


if __name__ == "__main__":
    logger.info("Iniciando listener de puerto serial...")
    escuchar_serial()
