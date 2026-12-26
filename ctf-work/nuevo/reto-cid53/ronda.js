// La cámara: un cuadro por segundo. Pide el siguiente cuando el anterior ya se ve, y para con la pestaña oculta.
(() => {
  const senal = document.getElementById("senal");
  let foto = document.getElementById("camara"), n = 0, fallos = 0, reloj = 0, ocupada = false;
  const ruta = foto.src;
  async function cuadro() {
    clearTimeout(reloj);
    if (document.hidden || ocupada) return;
    ocupada = true;
    const t0 = performance.now(), nueva = foto.cloneNode(false);
    let limite = 0;
    try {
      nueva.src = `${ruta}?${++n}`;
      await Promise.race([nueva.decode(), new Promise((_, no) => { limite = setTimeout(no, 6000); })]);
      foto.replaceWith(nueva);
      foto = nueva;
      fallos = 0;
    } catch { fallos += 1; }
    clearTimeout(limite);
    const texto = fallos > 2 ? "Sin señal, reintentando" : "En vivo";
    if (senal.textContent !== texto) senal.textContent = texto;
    senal.classList.toggle("sin", fallos > 2);
    ocupada = false;
    reloj = setTimeout(cuadro, Math.max(fallos ? 1000 : 100, 1000 - (performance.now() - t0)));
  }
  document.addEventListener("visibilitychange", cuadro);
  reloj = setTimeout(cuadro, 1000);

  const cierre = document.querySelector("[data-cierre]");
  if (cierre) {
    const cuenta = cierre.querySelector("[data-cuenta]"), fin = performance.now() + cierre.dataset.cierre * 1000;
    const tic = setInterval(() => {
      const s = Math.ceil((fin - performance.now()) / 1000);
      if (s > 0) { cuenta.textContent = `${Math.floor(s / 60)}:${String(s % 60).padStart(2, "0")}`; return; }
      clearInterval(tic);
      cierre.textContent = "Las puertas volvieron a abrir.";
      cierre.className = "notice notice-ok";
      document.querySelectorAll("[data-presentar]").forEach((b) => { b.disabled = false; });
    }, 500);
  }
})();
