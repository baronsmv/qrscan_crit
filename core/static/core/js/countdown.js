let lottieAnim = null;

/** Obtiene el token CSRF desde el formulario (Django) */
const getCSRFToken = () =>
    document.querySelector('[name=csrfmiddlewaretoken]')?.value || '';

/** Muestra la animación de celebración (Lottie) */
const mostrarLottie = () => {
    if (!lottieAnim) return;
    const container = document.getElementById("lottie-player");
    container.style.display = "block";
    lottieAnim.goToAndPlay(0, true);
    setTimeout(() => (container.style.display = "none"), 4000);
};

/** Envía imagen base64 al servidor y retorna rutas de imagen/QR */
const enviarFotoAlServidor = async (dataURL) => {
    try {
        const res = await fetch("/guardar-foto", {
            method: "POST",
            headers: {
                "Content-Type": "application/json",
                "X-CSRFToken": getCSRFToken(),
            },
            body: JSON.stringify({image: dataURL}),
        });

        const data = await res.json();

        if (!res.ok) throw new Error(data.error || "Error desconocido");
        return {image_path: data.image_path, qr_path: data.qr_path};
    } catch (err) {
        console.error("Error al guardar la imagen:", err);
        return null;
    }
};

/** Aplica animación al mensaje superior */
const animarMensajeSuperior = (texto) => {
    const mensaje = document.getElementById("mensaje-superior");
    if (!mensaje) return;

    gsap.to(mensaje, {
        opacity: 0,
        y: -20,
        duration: 0.3,
        onComplete: () => {
            mensaje.innerText = texto;
            gsap.fromTo(
                mensaje,
                {opacity: 0, y: 20},
                {opacity: 1, y: 0, duration: 0.5, ease: "bounce.out"}
            );
        },
    });
};

/** Toma foto del video, muestra imagen, envía al servidor y muestra resultados */
const tomarFoto = async (video, canvas) => {
    const ctx = canvas.getContext("2d");
    canvas.width = video.videoWidth;
    canvas.height = video.videoHeight;
    ctx.drawImage(video, 0, 0);

    const dataURL = canvas.toDataURL("image/png");
    const photoPreview = document.getElementById("photo-preview");
    const qrCode = document.getElementById("qr-code");

    animarMensajeSuperior(mensajeSuperiorExito);

    // Transición
    Object.assign(photoPreview.style, {
        pointerEvents: "auto",
        display: "block",
        opacity: 0,
    });
    photoPreview.src = dataURL;
    photoPreview.offsetHeight; // Forzar reflow
    photoPreview.style.opacity = 1;
    video.style.opacity = 0;

    mostrarLottie();
    setTimeout(() => (video.style.display = "none"), 800);

    const data = await enviarFotoAlServidor(dataURL);
    if (!data) return;

    if (data.image_path) {
        photoPreview.src = `/media/fotos/${data.image_path}`;
        console.log("Imagen guardada como:", data.image_path);
    }

    if (data.qr_path) {
        qrCode.src = `/media/fotos/${data.qr_path}`;
        qrCode.style.display = "block";
        gsap.fromTo(
            "#qr-code",
            {opacity: 0, scale: 0.8},
            {opacity: 1, scale: 1, duration: 0.6, ease: "back.out(1.7)"}
        );
    }

    // Cuenta regresiva para la redirección
    const countdownSmall = document.getElementById("countdown-small");
    countdownSmall.style.display = "block";
    mostrarCuentaRegresivaPequena(tiempoRedireccion);
};

/** Muestra la cuenta regresiva con animación */
const mostrarCuentaRegresiva = (count) => {
    const countdown = document.getElementById("countdown");
    countdown.innerText = count;
    gsap.fromTo(
        countdown,
        {scale: 0.5, opacity: 0},
        {scale: 1.4, opacity: 1, duration: 0.5, ease: "elastic.out(1, 0.4)"}
    );
};

/** Muestra una cuenta regresiva pequeña para la redirección */
const mostrarCuentaRegresivaPequena = (count, callback) => {
    const countdownSmall = document.getElementById("countdown-small");
    countdownSmall.innerText = `${mensajeRedireccion} ${count}s...`;

    gsap.fromTo(
        countdownSmall,
        {scale: 0.5, opacity: 0},
        {scale: 1, opacity: 1, duration: 0.5, ease: "elastic.out(1, 0.4)"}
    );

    const interval = setInterval(() => {
        count--;
        countdownSmall.innerText = `${mensajeRedireccion} ${count}s...`;

        if (count <= 0) {
            clearInterval(interval);
            console.log("Redireccionando a:", URLS.bienvenida);
            console.log("transitionTo existe?", typeof transitionTo);
            console.log("mainContainer existe?", document.querySelector(".main-container"));
            transitionTo(URLS.bienvenida);
        }
    }, 1000);
};

/** Evento principal: inicialización al cargar la página */
window.addEventListener("load", () => {
    const countdown = document.getElementById("countdown");
    const finalMessage = document.getElementById("final-message");
    const sound = document.getElementById("sound");
    const video = document.getElementById("webcam");
    const canvas = document.getElementById("snapshot");
    const lottieContainer = document.getElementById("lottie-player");

    // Iniciar cámara
    navigator.mediaDevices
        .getUserMedia({
            video: {
                width: {ideal: webcamAncho},
                height: {ideal: webcamAlto},
                facingMode: "user",
            },
        })
        .then((stream) => (video.srcObject = stream))
        .catch((err) => console.error("No se pudo acceder a la cámara:", err));

    // Inicializar animación Lottie
    if (typeof lottie !== "undefined") {
        lottieAnim = lottie.loadAnimation({
            container: lottieContainer,
            renderer: "svg",
            loop: false,
            autoplay: false,
            path: "/static/core/animations/celebration.json",
        });
    } else {
        console.warn("Lottie no está definido");
    }

    // Cuenta regresiva y disparo
    mostrarCuentaRegresiva(count);

    const interval = setInterval(() => {
        count--;
        if (count > 0) {
            mostrarCuentaRegresiva(count);
        } else {
            clearInterval(interval);
            countdown.style.display = "none";
            finalMessage.style.opacity = 1;

            gsap.fromTo(
                "#final-message",
                {y: 100, opacity: 0},
                {y: 0, opacity: 1, duration: 1.2, ease: "bounce.out"}
            );

            if (sound?.play) {
                sound.play();
            } else {
                console.warn("Sonido no disponible");
            }

            tomarFoto(video, canvas);
        }
    }, 1000);

    // Animaciones de entrada
    gsap.fromTo(
        "#main-container",
        {x: "100vw", opacity: 0},
        {x: 0, opacity: 1, duration: 0.6, ease: "power2.out"}
    );

    gsap.from("#mensaje-superior", {
        y: -30,
        opacity: 0,
        duration: 0.6,
        ease: "bounce.out",
        delay: 0.3,
    });

    gsap.from("#video-container", {
        scale: 0.8,
        opacity: 0,
        duration: 0.6,
        ease: "power4.out",
        delay: 0.9,
    });
});
