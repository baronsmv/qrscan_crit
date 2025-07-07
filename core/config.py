import sys
from os import path
from typing import Dict

from yaml import safe_load


def resource_path(relative_path: str) -> str:
    """
    Devuelve la ruta absoluta a un recurso, considerando si se ejecuta como .py o compilado (.exe).

    Args:
        relative_path (str): Ruta relativa del recurso (por ejemplo, 'assets/logo.png').

    Returns:
        str: Ruta absoluta al recurso.
    """
    if getattr(sys, "frozen", False):
        # Ejecutado como .exe (por ejemplo, Nuitka o PyInstaller)
        base_path = path.dirname(sys.executable)
    else:
        # Ejecutado como .py
        base_path = path.dirname(path.abspath(__file__))

    return path.join(base_path, relative_path)


config_file: str = resource_path("../config.yml")

if not path.exists(config_file):
    raise FileNotFoundError(
        f"No se encontró el archivo de configuración: {config_file}"
    )
else:
    with open(config_file, "r", encoding="utf-8") as f:
        config: Dict[str, object] = safe_load(f) or {}

onedrive_cfg = config["onedrive"]
webcam_cfg = config["webcam"]
rutas_cfg = config["rutas"]
