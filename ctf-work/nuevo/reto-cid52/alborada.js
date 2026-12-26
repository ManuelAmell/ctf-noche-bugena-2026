// Cuentas atrás y aviso de envío. El plazo de verdad lo lleva el servidor.
(() => {
  const texto = (s) => (s >= 60 ? `${Math.floor(s / 60)} min ${String(s % 60).padStart(2, "0")} s` : `${s} s`);
  for (const el of document.querySelectorAll("[data-cuenta]")) {
    const fin = performance.now() + Number(el.dataset.cuenta) * 1000;
    const reloj = setInterval(() => {
      const s = Math.max(0, Math.ceil((fin - performance.now()) / 1000));
      el.textContent = texto(s);
      if (s > 0) return;
      clearInterval(reloj);
      if (el.dataset.alFinal === "recargar") setTimeout(() => location.reload(), 1000);
      if (el.dataset.alFinal === "vencer") {
        document.getElementById("vencida").hidden = false;
        document.getElementById("grabacion").pause();
        document.querySelector("#respuestas button").disabled = true;
      }
    }, 500);
  }
  for (const f of document.querySelectorAll("form[data-envio]")) {
    f.addEventListener("submit", () => {
      const b = f.querySelector("button");
      b.disabled = true;
      b.textContent = f.dataset.envio;
    });
  }
  // Al volver con «Atrás», el botón vuelve a servir.
  addEventListener("pageshow", (e) => { if (e.persisted) location.reload(); });
  // Una muestra a la vez.
  const audios = [...document.querySelectorAll("audio")];
  for (const a of audios) a.addEventListener("play", () => audios.forEach((o) => o !== a && o.pause()));
})();
