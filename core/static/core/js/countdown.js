/**
 * Obtiene el token CSRF desde el formulario, requerido por Django.
 */
function getCSRFToken() {
  const tokenInput = document.querySelector('[name=csrfmiddlewaretoken]');
  return tokenInput ? tokenInput.value : '';
}

/**
 * Muestra la animación dado por Lottie.
 */
function mostrarLottie() {
  if (!lottieAnim) return;
  const lottieContainer = document.getElementById("lottie-player");
  lottieContainer.style.display = "block";
  lottieAnim.goToAndPlay(0, true);
  setTimeout(() => {
    lottieContainer.style.display = "none";
  }, 4000);
}


/**
 * Envía una imagen base64 al servidor Django para guardarla.
 * @param {string} dataURL - La imagen en formato base64.
 * @returns {Promise<string>} - Nombre de archivo guardado en el servidor.
 */
async function enviarFotoAlServidor(dataURL) {
  try {
    const response = await fetch("/guardar-foto/", {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        "X-CSRFToken": getCSRFToken(),
      },
      body: JSON.stringify({ image: dataURL })
    });

    const data = await response.json();

    if (!response.ok) {
      throw new Error(data.error || "Error desconocido");
    }

    return {
      "image_path": data.image_path,
      "qr_path": data.qr_path,
    };
  } catch (error) {
    console.error("Error al guardar la imagen:", error);
    return null;
  }
}

/**
 * Toma una foto desde el elemento <video>, la muestra en <img>,
 * aplica transiciones y la envía al servidor.
 * @param {HTMLVideoElement} video
 * @param {HTMLCanvasElement} canvas
 */
async function tomarFoto(video, canvas) {
  const context = canvas.getContext("2d");
  canvas.width = video.videoWidth;
  canvas.height = video.videoHeight;
  context.drawImage(video, 0, 0, canvas.width, canvas.height);
  const dataURL = canvas.toDataURL("image/png");

  const photoPreview = document.getElementById("photo-preview");
  const qrCode = document.getElementById("qr-code");

  // Cambiar mensaje superior
  const mensajeSuperior = document.getElementById("mensaje-superior");
  if (mensajeSuperior) {
    // Animación de salida
    gsap.to(mensajeSuperior, {
      opacity: 0,
      y: -20,
      duration: 0.3,
      onComplete: () => {
        // Cambiar el texto
        mensajeSuperior.innerText = "📸 ¡Aquí está tu foto!";

        // Animación de entrada
        gsap.fromTo(mensajeSuperior,
          { opacity: 0, y: 20 },
          { opacity: 1, y: 0, duration: 0.5, ease: "bounce.out" }
        );
      }
    });
  }


  // Transición de video a imagen
  photoPreview.src = dataURL;
  photoPreview.style.pointerEvents = "auto";
  photoPreview.style.opacity = 0;
  photoPreview.style.display = "block";
  photoPreview.offsetHeight; // Fuerza reflow
  photoPreview.style.opacity = 1;
  video.style.opacity = 0;

  mostrarLottie();

  setTimeout(() => {
    video.style.display = "none";
  }, 800);

  // Guardar imagen en el servidor y actualizar vista si se guarda correctamente
  const data = await enviarFotoAlServidor(dataURL);
  if (data.image_path) {
    photoPreview.src = `/media/fotos/${data.image_path}`;
    console.log("Imagen guardada como:", data.image_path);
  }
  if (data.qr_path) {
    qrCode.src = `/media/fotos/${data.qr_path}`;
    qrCode.style.display = "block";
    gsap.fromTo("#qr-code",
      { opacity: 0, scale: 0.8 },
      { opacity: 1, scale: 1, duration: 0.6, ease: "back.out(1.7)" }
    );
  }
}

/**
 * Muestra el número restante con animación.
 * @param {number} count
 */
function mostrarCuentaRegresiva(count) {
  const countdown = document.getElementById('countdown');
  countdown.innerText = count;
  gsap.fromTo("#countdown",
    { scale: 0.5, opacity: 0 },
    { scale: 1.4, opacity: 1, duration: 0.5, ease: "elastic.out(1, 0.4)" }
  );
}

let lottieAnim = null;

/**
 * Inicializa cámara, cuenta regresiva, animaciones y eventos.
 */
window.addEventListener("load", () => {
  const countdown = document.getElementById('countdown');
  const finalMessage = document.getElementById('final-message');
  const sound = document.getElementById('sound');
  const lottieContainer = document.getElementById('lottie-player');
  const video = document.getElementById("webcam");
  const canvas = document.getElementById("snapshot");

  // Inicia la cámara
  navigator.mediaDevices.getUserMedia({
    video: {
      width: { ideal: 1920 },
      height: { ideal: 1080 },
      facingMode: "user"  // o "environment" para cámara trasera en móviles
    }
  })
  .then(stream => {
    video.srcObject = stream;
  })
  .catch(err => console.error("No se pudo acceder a la cámara:", err));

  // Inicializa animación Lottie si está disponible
  if (typeof lottie !== "undefined") {
    lottieAnim = lottie.loadAnimation({
      container: lottieContainer,
      renderer: 'svg',
      loop: false,
      autoplay: false,
      path: '/static/core/animations/celebration.json',
    });
  } else {
    console.warn("Lottie no está definido");
  }

  mostrarCuentaRegresiva(count);

  // Inicia la cuenta regresiva
  const interval = setInterval(() => {
    count--;

    if (count > 0) {
      mostrarCuentaRegresiva(count);
    } else {
      clearInterval(interval);
      countdown.style.display = "none";
      finalMessage.style.opacity = 1;

      // Mensaje final con animación
      gsap.fromTo("#final-message",
        { y: 100, opacity: 0 },
        { y: 0, opacity: 1, duration: 1.2, ease: "bounce.out" }
      );

      // Celebración
      // confetti({ particleCount: 200, spread: 100, origin: { y: 0.6 } });
      if (sound && typeof sound.play === 'function') {
        sound.play();
      } else {
        console.warn("Elemento audio 'sound' no encontrado o no es reproducible");
      }

      // Toma la foto
      tomarFoto(video, canvas);
    }
  }, 1000);

  // Transición de entrada desde la derecha
  gsap.fromTo("#main-container",
    { x: "100vw", opacity: 0 },
    { x: 0, opacity: 1, duration: 0.6, ease: "power2.out" }
  );

  // Animar elementos individuales
  gsap.from("#mensaje-superior", {
    y: -30,
    opacity: 0,
    duration: 0.6,
    ease: "bounce.out",
    delay: 0.3
  });

  gsap.from("#video-container", {
    scale: 0.8,
    opacity: 0,
    duration: 0.6,
    ease: "power4.out",
    delay: 0.9
  });
});
