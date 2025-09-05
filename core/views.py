import base64
import json
import os
import random
import uuid
from datetime import datetime
from typing import Dict

from django.conf import settings
from django.http import JsonResponse
from django.shortcuts import render

from core import drive
from core.models import Contador
from utils.config import config
from utils.image import enmarcar
from utils.logger import get_logger

logger = get_logger("views")

service = drive.autenticar_drive()

welcome_cfg: Dict = config.get("pantalla_bienvenida", {})
countdown_cfg: Dict = config.get("countdown", {})
webcam_cfg: Dict = config.get("webcam", {})


def bienvenida(request):
    """
    Página principal con contador de botes.
    """
    contador, _ = Contador.objects.get_or_create(id=1)
    logger.info(f"Acceso a bienvenida. Restantes: {contador.restantes}")
    return render(
        request,
        "core/welcome.html",
        {
            "título": welcome_cfg.get("título", "Desboteador"),
            "mensaje_superior": welcome_cfg.get("mensaje_superior", "Botes restantes:"),
            "restantes": f"{contador.restantes:,}",
            "mensaje_inferior": welcome_cfg.get(
                "mensaje_inferior", "Presiona el botón para iniciar."
            ),
        },
    )


def restar_contador(request):
    """
    Disminuye el contador y retorna el nuevo valor.
    """
    contador, _ = Contador.objects.get_or_create(id=1)
    if contador.restantes > 0:
        contador.restantes -= 1
        contador.save()
        logger.info(f"Contador restado: {contador.restantes}")
    else:
        logger.warning("Intento de restar con contador en 0.")
    return JsonResponse({"restantes": f"{contador.restantes}"})


def cuenta_regresiva(request):
    """
    Muestra la página de cuenta regresiva.
    """
    logger.info("Se accedió a la vista de cuenta regresiva.")
    return render(
        request,
        "core/countdown.html",
        {
            "título": countdown_cfg.get("título", "¡Cuenta Regresiva!"),
            "número_inicial": countdown_cfg.get("número_inicial", 10),
            "mensaje_superior": countdown_cfg.get(
                "mensaje_superior", "¡Prepárate para una foto! ⏰"
            ),
            "webcam_ancho": webcam_cfg.get("ancho", 1920),
            "webcam_alto": webcam_cfg.get("alto", 1080),
            "mensaje_superior_éxito": countdown_cfg.get(
                "mensaje_superior_éxito", "¡Aquí está tu foto! 📸"
            ),
            "mensaje_final": countdown_cfg.get(
                "mensaje_final", "¡Muchas gracias por tu participación!"
            ),
            "tiempo_redirección": countdown_cfg.get("tiempo_redirección", 30),
            "mensaje_redirección": countdown_cfg.get(
                "mensaje_redirección", "Redirigiendo en"
            ),
        },
    )


def guardar_foto(request):
    """
    Guarda una imagen enviada en base64, genera un QR, y retorna las rutas.
    """
    if request.method != "POST":
        logger.warning(f"Método no permitido: {request.method}")
        return JsonResponse({"error": "Método no permitido"}, status=405)

    try:
        data = json.loads(request.body)
        image_data = data.get("image")

        if not image_data:
            logger.warning("No se envió imagen en la petición.")
            return JsonResponse({"error": "No se envió imagen"}, status=400)

        if not (
            image_data.startswith("data:image/png;base64,")
            or image_data.startswith("data:image/jpeg;base64,")
        ):
            logger.warning("Formato de imagen inválido.")
            return JsonResponse({"error": "Formato de imagen no válido"}, status=400)

        # Decodificar y guardar imagen
        header, encoded = image_data.split(",", 1)
        binary_data = base64.b64decode(encoded)

        output_dir = os.path.join(settings.MEDIA_ROOT, "fotos")
        os.makedirs(output_dir, exist_ok=True)

        common = (
            f"foto_{datetime.now().strftime('%Y%m%d_%H%M%S')}_{uuid.uuid4().hex[:6]}"
        )
        image = f"{common}.png"
        qr = f"{common}_qr.png"
        image_path = os.path.join(output_dir, image)
        qr_path = os.path.join(output_dir, qr)

        with open(image_path, "wb") as f:
            f.write(binary_data)

        marco_path = os.path.join(
            settings.MEDIA_ROOT,
            "marcos",
            random.choice(("amarillo", "morado")) + ".png",
        )
        enmarcar(
            image_path=image_path,
            marco_path=str(marco_path),
        )

        logger.info(f"Imagen guardada en: {image_path}")

        url = drive.subir_archivo(service, image_path)

        try:
            drive.generar_qr(url, qr_path)
            logger.info(f"QR generado en: {qr_path} con URL: {url}")
        except Exception as qr_error:
            logger.exception("Error al generar QR.")
            return JsonResponse(
                {"error": "Fallo al generar el QR: " + str(qr_error)}, status=500
            )

        return JsonResponse({"image_path": image, "qr_path": qr})

    except Exception as e:
        logger.exception("Error inesperado en guardar_foto.")
        return JsonResponse({"error": str(e)}, status=500)
