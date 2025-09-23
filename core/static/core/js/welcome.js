const ws = new WebSocket("ws://localhost:8000/ws/boton/");
const counterContainer = document.getElementById('counter');
const superiorMessage = document.querySelector('.superior-message');
const inferiorMessage = document.querySelector('.inferior-message');
const mainContainer = document.querySelector('.main-container');

// Mostrar mensajes con animación GSAP
function animateMessages() {
    [superiorMessage, inferiorMessage].forEach((el, i) => {
        if (el.classList.contains('hidden')) el.classList.remove('hidden');
        gsap.fromTo(el,
            {y: i === 0 ? -30 : 30, opacity: 0},
            {y: 0, opacity: 1, duration: 0.8, delay: i * 0.5, ease: i === 0 ? "bounce.out" : "power2.out"}
        );
    });
}

// Animar dígitos
function animateDigits(staggerDelay = 0.15) {
    const digits = counterContainer.querySelectorAll('.digit');
    gsap.fromTo(digits,
        {scale: 0, opacity: 0, y: 20},
        {scale: 1, opacity: 1, y: 0, stagger: staggerDelay, duration: 0.6, ease: "back.out(1.7)"}
    );
}

// Animación periódica de dígitos
function jumpDigitsWaveOnce() {
    const digits = counterContainer.querySelectorAll('.digit');
    const tl = gsap.timeline();

    digits.forEach((digit, i) => {
        tl.to(digit, {y: -15, duration: 0.3, ease: "power1.out"}, i * 0.15);
        tl.to(digit, {y: 0, duration: 0.3, ease: "power1.in"}, i * 0.15 + 0.3);
    });

    return tl;
}

document.addEventListener('DOMContentLoaded', () => {
    animateMessages();
    animateDigits();

    setTimeout(() => {
        jumpDigitsWaveOnce();
        setInterval(() => {
            jumpDigitsWaveOnce();
        }, 10000);
    }, 10000);

    // TEST: Transición automática después de 5s
    /*
    setTimeout(() => {
        updateCounter("1999");
        setTimeout(() => {
            transitionTo(URLS.cuentaRegresiva);
        }, 2000);
    }, 5000);
    */
});


// Actualiza el contador y anima los dígitos
function updateCounter(restantes) {
    const strRestantes = Number(restantes).toLocaleString('en-US');
    counterContainer.innerHTML = '';

    [...strRestantes].forEach(digit => {
        const div = document.createElement('div');
        div.className = digit === ',' ? 'digit comma' : 'digit';
        div.textContent = digit;
        counterContainer.appendChild(div);
    });

    animateDigits(0.3);
}

ws.onmessage = function (event) {
    const data = JSON.parse(event.data);
    updateCounter(data.restantes);

    setTimeout(() => {
        // Primero animamos la salida del main container
        gsap.to(mainContainer, {
            x: "-100vw",
            opacity: 0,
            duration: 0.6,
            ease: "power2.in",
            onComplete: () => {
                // Luego llamamos a la función del overlay para el fade y redirigir
                transitionTo(URLS.cuentaRegresiva);
            }
        });
    }, 2000);
};
