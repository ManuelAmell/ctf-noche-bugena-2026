// Mercado Totumo
document.querySelectorAll("select[data-autoenvio]").forEach((s) => {
  s.addEventListener("change", () => s.form.submit());
});

const reloj = document.querySelector("[data-faltan]");
if (reloj) {
  const fin = Date.now() + Number(reloj.dataset.faltan) * 1000;
  const paso = setInterval(() => {
    const s = Math.max(0, Math.ceil((fin - Date.now()) / 1000));
    reloj.textContent = `${Math.floor(s / 60)}:${String(s % 60).padStart(2, "0")}`;
    if (s === 0) {
      clearInterval(paso);
      setTimeout(() => location.replace("/"), 1200);
    }
  }, 1000);
}

// ?depurar=1 pinta el borde de cada línea del carrito.
if (new URLSearchParams(location.search).has("depurar")) {
  document.documentElement.dataset.depurar = "1";
}
