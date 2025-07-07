const ws = new WebSocket("ws://localhost:8000/ws/boton/");
const counterContainer = document.getElementById('counter');
const superiorMessage = document.querySelector('.superior-message');
const inferiorMessage = document.querySelector('.inferior-message');

// Mostrar mensajes (quita clase hidden y anima con GSAP)
function animateMessages() {
  [superiorMessage, inferiorMessage].forEach((el, i) => {
    if (el.classList.contains('hidden')) el.classList.remove('hidden');
    gsap.fromTo(el,
      { y: i === 0 ? -30 : 30, opacity: 0 },
      { y: 0, opacity: 1, duration: 0.8, delay: i * 0.5, ease: i === 0 ? "bounce.out" : "power2.out" }
    );
  });
}

// Animar dígitos iniciales o nuevos
function animateDigits(staggerDelay = 0.15) {
  const digits = counterContainer.querySelectorAll('.digit');
  gsap.fromTo(digits,
    { scale: 0, opacity: 0, y: 20 },
    { scale: 1, opacity: 1, y: 0, stagger: staggerDelay, duration: 0.6, ease: "back.out(1.7)" }
  );
}

// Animación periódica de dígitos
function jumpDigitsWaveOnce() {
  const digits = counterContainer.querySelectorAll('.digit');
  const tl = gsap.timeline();

  digits.forEach((digit, i) => {
    tl.to(digit, { y: -15, duration: 0.3, ease: "power1.out" }, i * 0.15);
    tl.to(digit, { y: 0, duration: 0.3, ease: "power1.in" }, i * 0.15 + 0.3);
  });

  return tl;
}

// Al cargar DOM
document.addEventListener('DOMContentLoaded', () => {
  animateMessages();
  animateDigits();

  setTimeout(() => {
    jumpDigitsWaveOnce();
    setInterval(() => {
      jumpDigitsWaveOnce();
    }, 10000);
  }, 10000);
});

// Actualiza contador y anima
function updateCounter(restantes) {
  const strRestantes = restantes.toString().padStart(3, '0');
  counterContainer.innerHTML = '';

  [...strRestantes].forEach(digit => {
    const div = document.createElement('div');
    div.className = digit === ',' ? 'digit comma' : 'digit';
    div.textContent = digit;
    counterContainer.appendChild(div);
  });

  animateDigits(0.3);
}

// WebSocket recibe mensaje
ws.onmessage = function(event) {
  const data = JSON.parse(event.data);
  updateCounter(data.restantes);

  setTimeout(() => {
    gsap.to(".main-container", {
      x: "-100vw",
      opacity: 0,
      duration: 0.6,
      ease: "power2.in",
      onComplete: () => {
        window.location.href = "{% url 'cuenta_regresiva' %}";
      }
    });
  }, 2000);
};
