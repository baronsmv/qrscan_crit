import base64
import json
import os
import uuid
from datetime import datetime

from django.conf import settings
from django.http import JsonResponse
from django.shortcuts import render

from core import drive
from core.models import Contador
from utils.logger import get_logger

logger = get_logger("views")

# token = drive.obtener_token(config.onedrive_cfg)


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
            "title": "Desboteador",
            "superior_message": "Botes restantes:",
            "restantes": f"{contador.restantes:,}",
            "inferior_message": "Presiona el botón para iniciar.",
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
    return JsonResponse({"restantes": contador.restantes})


def cuenta_regresiva(request):
    """
    Muestra la página de cuenta regresiva.
    """
    logger.info("Se accedió a la vista de cuenta regresiva.")
    return render(
        request,
        "core/countdown.html",
        {
            "title": "¡Cuenta Regresiva!",
            "mensaje_superior": "¡Prepárate para una foto! ⏰",
            "numero_inicial": 10,
            "mensaje_final": "¡Muchas gracias por tu participación!",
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

        logger.info(f"Imagen guardada en: {image_path}")

        # file_id = drive.subir_archivo(file_path, token, config.onedrive_cfg)
        # url = drive.generar_link_archivo(file_id, token, config.onedrive_cfg)

        # Simulamos generación de QR con URL ficticia
        url = "https://www.google.com/"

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
