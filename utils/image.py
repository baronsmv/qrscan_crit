from typing import Optional, Tuple

from PIL import Image


def enmarcar(
    image_path: str,
    marco_path: str,
    output_path: Optional[str] = None,
    position: Tuple[int, int] = (281, 174),
):
    """
    Pone la imagen base detrás del marco (más grande, con hueco transparente),
    y guarda el resultado sobrescribiendo la imagen base.

    position: coordenadas donde se colocará la imagen dentro del marco.
    """
    # La imagen que se da, se escala a 31.88% en nuestro contexto.
    # Abrir ambas imágenes en modo RGBA (para transparencia)
    imagen = Image.open(image_path).convert("RGBA")
    marco = Image.open(marco_path).convert("RGBA")

    # Crear una nueva imagen del tamaño del marco (fondo transparente)
    fondo = Image.new("RGBA", marco.size, (0, 0, 0, 0))

    # Pegar la imagen base dentro del fondo en la posición deseada
    fondo.paste(imagen, position, mask=imagen)

    # Pegar el marco encima (como capa superior), respetando transparencia
    fondo.paste(marco, (0, 0), mask=marco)

    # Guardar el resultado
    output_path = output_path or image_path
    fondo.save(output_path)

    print(f"Imagen enmarcada guardada en: {output_path}")


if __name__ == "__main__":
    enmarcar(
        image_path="../media/ejemplos/ejemplo.png",
        marco_path="../media/marcos/amarillo.png",
        output_path="../media/ejemplos/ejemplo_enmarcado.png",
    )
