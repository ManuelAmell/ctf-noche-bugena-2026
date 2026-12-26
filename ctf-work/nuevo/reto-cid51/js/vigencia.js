// Cuenta atrás para firmar. Quien decide es siempre el servidor.
for (const caja of document.querySelectorAll("[data-restan]")) {
  const fin = performance.now() + Number(caja.dataset.restan) * 1000;
  const reloj = setInterval(() => {
    const quedan = Math.max(0, Math.ceil((fin - performance.now()) / 1000));
    caja.querySelector("[data-cifra]").textContent = `${quedan} s`;
    caja.querySelector("progress").value = quedan;
    if (quedan > 0) return;
    clearInterval(reloj);
    caja.querySelector("[data-vigente]").hidden = true;
    caja.querySelector("[data-vencido]").hidden = false;
  }, 250);
}
