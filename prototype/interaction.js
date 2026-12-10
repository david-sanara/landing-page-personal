'use strict';
const portrait = document.querySelector('[data-portrait]');
const motion = window.matchMedia('(hover: hover) and (pointer: fine) and (prefers-reduced-motion: no-preference)');
if (portrait) {
  const reset = () => portrait.removeAttribute('data-active');
  portrait.addEventListener('pointermove', (event) => {
    if (!motion.matches || event.pointerType !== 'mouse') return;
    const rect = portrait.getBoundingClientRect();
    if (!rect.width || !rect.height) return;
    portrait.style.setProperty('--px', Math.max(0, Math.min(100, (event.clientX - rect.left) / rect.width * 100)) + '%');
    portrait.style.setProperty('--py', Math.max(0, Math.min(100, (event.clientY - rect.top) / rect.height * 100)) + '%');
    portrait.setAttribute('data-active', '');
  });
  portrait.addEventListener('pointerleave', reset);
  portrait.addEventListener('pointercancel', reset);
  motion.addEventListener('change', reset);
}
