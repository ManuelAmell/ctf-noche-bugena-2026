// Pulso: pide la ronda, la pinta y manda dónde se tocó. La consigna y la respuesta solo existen en el servidor.
for (const caja of document.querySelectorAll("[data-pulso]")) {
  const q = (s) => caja.querySelector(s);
  const { csrf, iniciar, alGanar } = caja.dataset;
  const ms = Number(caja.dataset.segundos) * 1000;
  const lienzo = q("canvas"), pincel = lienzo.getContext("2d");
  const barra = q(".pulso__barra i"), marca = q(".pulso__toque"), cuenta = q(".pulso__cuenta"), aviso = q(".pulso__aviso");
  const ruta = iniciar ? "/pulso" : "/pulso/practica";
  const duerme = (t) => new Promise((r) => setTimeout(r, t));
  let parar = false, buenas = 0, van = 0;

  const enviar = (url, cuerpo) => fetch(url, {
    method: "POST", headers: { "X-CSRF-Token": csrf, "Content-Type": "application/json", Accept: "application/json" },
    body: JSON.stringify(cuerpo ?? {}),
  });
  const leer = async (r) => { const d = await r.json(); if (!r.ok) throw Object.assign(new Error(d.error?.detalle ?? d.error), d); return d; };

  function volver(texto, espera = 0) {
    q(".pulso__juego").hidden = true;
    q(".pulso__inicio").hidden = false;
    const boton = q("[data-empezar]");
    aviso.hidden = false;
    const fin = performance.now() + espera * 1000;
    const pinta = () => {
      const s = Math.ceil((fin - performance.now()) / 1000);
      boton.hidden = s > 0;
      aviso.textContent = s > 0 ? `${texto} Podrás empezar otro en ${s >= 60 ? `${Math.floor(s / 60)} min ` : ""}${s % 60} s.` : texto;
      if (s > 0) setTimeout(pinta, 500);
    };
    pinta();
  }

  // Espera un toque o a que se acabe el tiempo; devuelve {x, y} de 0 a 1, o null.
  const toque = () => new Promise((listo) => {
    const anima = barra.animate([{ transform: "scaleX(1)" }, { transform: "scaleX(0)" }], { duration: ms, fill: "forwards" });
    const fin = (v) => { clearTimeout(reloj); anima.pause(); lienzo.onpointerdown = null; listo(v); };
    const reloj = setTimeout(() => fin(null), ms);
    lienzo.onpointerdown = (e) => {
      const r = lienzo.getBoundingClientRect();
      marca.style.left = `${e.clientX - r.left}px`;
      marca.style.top = `${e.clientY - r.top}px`;
      marca.hidden = false;
      fin({ x: (e.clientX - r.left) / r.width, y: (e.clientY - r.top) / r.height });
    };
  });

  async function jugar() {
    parar = false; buenas = van = 0;
    aviso.hidden = true;
    q(".pulso__inicio").hidden = true;
    q(".pulso__juego").hidden = false;
    pincel.clearRect(0, 0, 720, 860);
    q("[data-ronda]").textContent = "Prepárate";
    q("[data-fallos]").textContent = "";
    q(".pulso__juego").scrollIntoView({ block: "start" });
    let e = iniciar ? await leer(await enviar(iniciar)) : null;
    cuenta.hidden = false;
    for (const n of [3, 2, 1]) { cuenta.textContent = n; await duerme(700); }
    while (!parar) {
      const r = await enviar(`${ruta}/ronda`);
      if (!r.ok) await leer(r);
      const imagen = await createImageBitmap(await r.blob());
      if (parar) break;
      cuenta.hidden = marca.hidden = true;
      pincel.drawImage(imagen, 0, 0);
      const ronda = Number(r.headers.get("X-Ronda"));
      if (iniciar) {
        q("[data-ronda]").textContent = `${ronda} de ${e.rondas}`;
        q("[data-fallos]").textContent = `Fallos: ${e.fallos} de ${e.permitidos}`;
      } else q("[data-ronda]").textContent = van ? `${buenas} de ${van} bien` : "Práctica";
      const t = await toque();
      if (parar) break;
      const d = await leer(await enviar(`${ruta}/toque`, { ronda, x: t?.x ?? -1, y: t?.y ?? -1 }));
      if (!iniciar) { van++; buenas += d.acierto; }
      else {
        e = d;
        if (e.estado === "ganada") return alGanar ? location.assign(alGanar) : location.reload();
        if (e.estado === "perdida") return volver(`Control no superado: ${e.fallos} fallos.`);
      }
      await duerme(200);
    }
    volver(van ? `Práctica terminada: ${buenas} de ${van} bien.` : "Práctica terminada.");
  }

  const empezar = () => jugar().catch((err) => volver(err.error ? err.message : "Se cortó la conexión. Vuelve a intentarlo.", err.espera ?? 0));
  q("[data-empezar]").addEventListener("click", empezar);
  q("[data-parar]")?.addEventListener("click", () => { parar = true; volver(`Práctica terminada: ${buenas} de ${van} bien.`); });
  if (Number(caja.dataset.espera)) volver("Se hicieron muchos controles seguidos.", Number(caja.dataset.espera));
}
