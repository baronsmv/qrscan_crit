from os import path
from typing import Dict

import qrcode
import requests
from msal import ConfidentialClientApplication


def obtener_token(config: Dict[str, object]) -> str:
    """
    Autentica con Microsoft Graph API usando MSAL y retorna el token de acceso.

    Args:
        config (Dict[str, object]): Diccionario de configuración con credenciales.

    Returns:
        str: Token de acceso válido.

    Raises:
        Exception: Si no se puede obtener el token.
    """
    app = ConfidentialClientApplication(
        client_id=str(config["client_id"]),
        authority=f"{config['authority_base']}/{config['tenant_id']}",
        client_credential=config["client_secret"],
    )
    result = app.acquire_token_for_client(scopes=config["scopes"])  # type: ignore
    if "access_token" not in result:
        raise Exception(f"Error al obtener token: {result.get('error_description')}")
    return result["access_token"]  # type: ignore


def subir_archivo(file_path: str, access_token: str, config: Dict[str, object]) -> str:
    """
    Sube un archivo a OneDrive en la carpeta raíz del usuario.

    Args:
        file_path (str): Ruta local del archivo a subir.
        access_token (str): Token de acceso de Graph API.
        config (Dict[str, object]): Configuración global de la aplicación.

    Returns:
        str: ID del archivo subido en OneDrive.

    Raises:
        Exception: Si ocurre un error durante la subida.
    """
    file_name = path.basename(file_path)
    upload_url = f"{config['graph_base_url']}/me/drive/root:/{file_name}:/content"

    with open(file_path, "rb") as file_data:
        response = requests.put(
            upload_url,
            headers={"Authorization": f"Bearer {access_token}"},
            data=file_data,
        )

    if response.status_code in [200, 201]:
        print(f"✅ Archivo '{file_name}' subido correctamente.")
        return response.json()["id"]
    else:
        raise Exception(
            f"❌ Error al subir archivo: {response.status_code} - {response.text}"
        )


def generar_link_archivo(
    file_id: str,
    access_token: str,
    config: Dict[str, object],
    tipo: str = "view",
    alcance: str = "anonymous",
) -> str:
    """
    Genera un enlace compartido para un archivo en OneDrive.

    Args:
        file_id (str): ID del archivo en OneDrive.
        access_token (str): Token de acceso de Graph API.
        config (Dict[str, object]): Configuración global de la aplicación.
        tipo (str, optional): Tipo de permiso ('view' o 'edit'). Defaults to 'view'.
        alcance (str, optional): Alcance del link ('anonymous' o 'organization'). Defaults to 'anonymous'.

    Returns:
        str: URL del enlace compartido.

    Raises:
        Exception: Si no se puede generar el enlace.
    """
    share_url = f"{config['graph_base_url']}/me/drive/items/{file_id}/createLink"
    payload = {"type": tipo, "scope": alcance}
    response = requests.post(
        share_url,
        headers={
            "Authorization": f"Bearer {access_token}",
            "Content-Type": "application/json",
        },
        json=payload,
    )

    if response.status_code == 200:
        url = response.json()["link"]["webUrl"]
        print(f"🔗 Link generado: {url}")
        return url
    else:
        raise Exception(
            f"❌ Error al generar link: {response.status_code} - {response.text}"
        )


def generar_qr(url: str, qr_path: str) -> None:
    """
    Genera un código QR de acuerdo a un enlace web.

    Args:
        url (str): URL del enlace compartido.
        qr_path (str): Ruta local del código QR.
    """
    qr = qrcode.QRCode(
        version=1,  # controla la cantidad de datos (1 a 40)
        error_correction=qrcode.constants.ERROR_CORRECT_H,
        box_size=20,  # tamaño de cada cuadrado
        border=4,  # grosor del borde blanco
    )
    qr.add_data(url)
    qr.make(fit=True)

    img = qr.make_image(fill_color="black", back_color="white")
    img.save(qr_path)
