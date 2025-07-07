# Propuesta de trabajo

## Flujo de trabajo

![Diagrama de flujo.](diagrama.png)

1. Visualización del QR en la pantalla:
    - El servidor genera un código QR.
    - Se muestra el QR en la pantalla.
    - El usuario ve el QR y lo escanea con su teléfono.
2. Contador y página web:
    - Al escanear el QR, el servidor recibe una petición de página (HTTP).
    - El servidor suma 1 al contador.
    - El servidor responde con una página, que crea desde una plantilla web.
3. Cuenta regresiva y captura de foto:
    - Cuando el usuario accede a la página, comienza una cuenta regresiva.
    - Durante la cuenta regresiva, se muestra en la pantalla un mensaje que le avise al usuario que se prepare para
      tomar la foto.
    - Al final de la cuenta regresiva, la foto se captura automáticamente.
4. Envío y procesamiento de la foto:
    - La imagen capturada se sube al servidor.
    - El servidor procesa la imagen y la ajusta a una plantilla.
    - El servidor muestra la foto procesada en la pantalla.
    - La página en el teléfono se actualiza para mostrar la foto, con una opción para descargarla.

## Tecnologías previstas para cada característica

### Frontend (Interfaz de Usuario)

- **HTML/CSS**: Elementos gráficos en pantalla y en navegador, código QR y vista previa de la foto.
- **JavaScript**: Cuenta regresiva, captura de la foto, y actualización automática de la página.

### Backend (Servidor)

- **Python**: Lógica del servidor y generación de respuestas.
    - **Django**: Vistas y URLs.
    - **Pillow**: Procesamiento de fotos.
    - **`qrcode`**: Generación del código QR.
- **Docker**: Despliegue en un entorno aislado y reproducible.

## Fases estimadas del proyecto

1. Preparación y Planificación.
2. Configuración del Proyecto y Estructura Básica.
3. Desarrollo de Funcionalidades en Backend.
4. Desarrollo de Funcionalidades en Frontend.
5. Despliegue y Configuración del Servidor.
6. Pruebas y Verificación.
7. Documentación y Finalización.