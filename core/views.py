import base64
import os
import uuid
from datetime import datetime

from django.conf import settings
from django.http import JsonResponse
from django.shortcuts import render

from core import drive
from core.models import Contador


# token = drive.obtener_token(config.onedrive_cfg)


def bienvenida(request):
    contador, _ = Contador.objects.get_or_create(id=1)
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
    contador, _ = Contador.objects.get_or_create(id=1)
    if contador.restantes > 0:
        contador.restantes -= 1
        contador.save()
    return JsonResponse({"restantes": contador.restantes})


def cuenta_regresiva(request):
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
    if request.method == "POST":
        import json

        data = json.loads(request.body)
        image_data = data.get("image")

        if not image_data:
            return JsonResponse({"error": "No se envió imagen"}, status=400)
        if not (
            image_data.startswith("data:image/png;base64,")
            or image_data.startswith("data:image/jpeg;base64,")
        ):
            return JsonResponse({"error": "Formato de imagen no válido"}, status=400)

        try:
            header, encoded = image_data.split(",", 1)
            binary_data = base64.b64decode(encoded)

            output_dir = os.path.join(settings.MEDIA_ROOT, "fotos")
            os.makedirs(output_dir, exist_ok=True)

            common = f"foto_{datetime.now().strftime('%Y%m%d_%H%M%S')}_{uuid.uuid4().hex[:6]}"
            image = f"{common}.png"
            qr = f"{common}_qr.png"
            image_path = os.path.join(output_dir, image)
            qr_path = os.path.join(output_dir, qr)
            with open(image_path, "wb") as f:
                f.write(binary_data)

            """file_id = drive.subir_archivo(file_path, token, config.onedrive_cfg)
            url = drive.generar_link_archivo(file_id, token, config.onedrive_cfg)"""
            url = "https://www.google.com/"

            try:
                drive.generar_qr(url, qr_path)
            except Exception as qr_error:
                print("ERROR al generar QR:", qr_error)
                return JsonResponse(
                    {"error": "Fallo al generar el QR: " + str(qr_error)}, status=500
                )

            return JsonResponse({"image_path": image, "qr_path": qr})
        except Exception as e:
            return JsonResponse({"error": str(e)}, status=500)

    return JsonResponse({"error": "Método no permitido"}, status=405)
