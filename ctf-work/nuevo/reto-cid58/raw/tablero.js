// Cuenta atrás del número del quiosco: al llegar a cero, la página se recarga con el nuevo.
(() => {
  "use strict";
  const nodo = document.getElementById("quiosco-reloj");
  if (!nodo) return;
  const fin = performance.now() + Number(nodo.dataset.quedan) * 1000;
  const paso = () => {
    const s = Math.max(0, Math.ceil((fin - performance.now()) / 1000));
    nodo.textContent = `${Math.floor(s / 60)}:${String(s % 60).padStart(2, "0")}`;
    if (s === 0) { clearInterval(cada); setTimeout(() => location.reload(), 1500); }
  };
  const cada = setInterval(paso, 1000);
  // Al volver a la pestaña, el número puede ser otro.
  document.addEventListener("visibilitychange", () => { if (!document.hidden) location.reload(); });
})();
