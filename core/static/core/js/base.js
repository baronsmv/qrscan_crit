function transitionTo(url) {
    const overlay = document.querySelector('.transition-overlay');
    const mainContainer = document.querySelector('.main-container');

    gsap.to(overlay, {
        opacity: 0,
        duration: 0.8,
        pointerEvents: 'none',
        ease: "power2.out"
    });

    // Anima la salida del contenido
    gsap.to(mainContainer, {
        x: "-100vw",
        opacity: 0,
        duration: 0.6,
        ease: "power2.in",
        onComplete: () => {
            // Luego muestra overlay
            gsap.to(overlay, {
                opacity: 1,
                duration: 0.6,
                pointerEvents: 'all',
                onComplete: () => {
                    window.location.href = url;
                }
            });
        }
    });
}

document.addEventListener('DOMContentLoaded', () => {
    const overlay = document.querySelector('.transition-overlay');
    gsap.to(overlay, {
        opacity: 0,
        duration: 0.6,
        pointerEvents: 'none'
    });
});
