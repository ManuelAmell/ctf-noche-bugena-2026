// Sala de firma: pregunta el estado cada segundo y pinta las cuentas atrás. Los plazos los lleva el servidor;
// aquí solo se dibuja lo que queda, descontando medio viaje de red.
(() => {
  "use strict";
  const sala = document.getElementById("sala");
  if (!sala) return;
  const $ = (id) => document.getElementById(id);
  const id = sala.dataset.ceremonia, fase = sala.dataset.fase;
  const boton = document.querySelector("#form-firma button");
  let fin = {}, estado = null, fallos = 0, enviando = false, saliendo = false, vistas = null;

  const falta = (clave) => Math.max(0, (fin[clave] ?? 0) - performance.now());
  const reloj = (ms) => { const s = Math.ceil(ms / 1000); return `${Math.floor(s / 60)}:${String(s % 60).padStart(2, "0")}`; };
  const pon = (nodo, texto) => { if (nodo && nodo.textContent !== texto) nodo.textContent = texto; };
  const ir = (url) => { if (!saliendo) { saliendo = true; location.assign(url); } };

  function pintar() {
    if (!estado) return;
    pon($("reloj"), reloj(falta("quedan")));
    $("cerrada").hidden = falta("cerrada") <= 0;
    pon($("cerrada-n"), reloj(falta("cerrada")));
    if (fase === "clave") {
      const boton = document.querySelector("#form-clave button");
      if (estado.yo_lista) boton.disabled = true;
      pon($("aviso"), estado.yo_lista ? "Tu clave está verificada. Falta la otra llave." :
        estado.otra_lista ? "La otra llave ya verificó la clave. Faltas tú." : "");
    }
    if (fase === "firma") {
      const margen = Math.ceil(falta("margen") / 1000), senal = Math.ceil(falta("senal") / 1000);
      const caja = $("firma"), modo = estado.primera === "otra" ? "ya" : estado.primera === "yo" ? "puesta" : senal > 0 ? "senal" : "libre";
      if (caja.dataset.modo !== modo) caja.dataset.modo = modo;
      if (modo === "ya") { pon($("texto"), "La otra llave ya firmó. ¡Firma ahora!"); pon($("numero"), String(margen)); }
      else if (modo === "puesta") { pon($("texto"), "Tu firma está puesta. Falta la otra."); pon($("numero"), String(margen)); }
      else if (modo === "senal") { pon($("texto"), estado.vencidas ? "Se pasaron los 5 segundos. Firmen juntas al llegar a cero." : "Firmen juntas al llegar a cero."); pon($("numero"), String(senal)); }
      else { pon($("texto"), "Firmen ahora, las dos."); pon($("numero"), "¡Ya!"); }
      boton.disabled = enviando || modo === "puesta" || modo === "senal";
    }
  }

  async function preguntar() {
    const t0 = performance.now();
    try {
      const r = await fetch(sala.dataset.estado, { headers: { Accept: "application/json" }, cache: "no-store", signal: AbortSignal.timeout(6000) });
      if (r.status === 401) return ir("/ingresar");
      if (!r.ok) throw new Error(r.status);
      const e = await r.json(), t = performance.now(), viaje = Math.min((t - t0) / 2, 1000);
      fallos = 0;
      $("red").hidden = true;
      if ((e.ceremonia ?? "") !== id || e.fase !== fase) return ir("/ceremonia");
      estado = e;
      for (const k of ["quedan", "margen", "senal", "cerrada"]) {
        const n = t - viaje + (e[`${k}_ms`] ?? 0);
        // Las cuentas no dan saltos: solo se corrigen si el servidor dice algo que se aparta más de 0,3 s.
        if (fin[k] === undefined || Math.abs(fin[k] - n) > 300) fin[k] = n;
      }
      if (vistas !== null && e.vencidas > vistas) pon($("error"), "");
      vistas = e.vencidas ?? 0;
      pintar();
    } catch {
      if (++fallos >= 3) $("red").hidden = false;
    }
  }
  async function vuelta() { await preguntar(); if (!saliendo) setTimeout(vuelta, 1000); }

  async function enviar(form) {
    const r = await fetch(form.action, { method: "POST", headers: { Accept: "application/json", "X-CSRF-Token": sala.dataset.csrf }, body: new URLSearchParams(new FormData(form)) });
    let datos = {};
    try { datos = await r.json(); } catch { /* sin cuerpo */ }
    if (!r.ok) { const e = datos.error; throw new Error(typeof e === "string" ? e : e?.detalle ?? "No se pudo enviar. Inténtalo otra vez."); }
    return datos;
  }

  $("form-clave")?.addEventListener("submit", async (ev) => {
    ev.preventDefault();
    const b = ev.target.querySelector("button");
    b.disabled = true;
    pon($("error"), "");
    try { await enviar(ev.target); } catch (e) { pon($("error"), e.message); b.disabled = false; }
    preguntar();
  });
  $("form-firma")?.addEventListener("submit", async (ev) => {
    ev.preventDefault();
    if (enviando) return;
    enviando = true;
    boton.disabled = true;
    pon($("error"), "");
    try { const r = await enviar(ev.target); if (r.terminada) return ir("/ceremonia"); } catch (e) { pon($("error"), e.message); }
    enviando = false;
    preguntar();
  });
  $("ocultar")?.addEventListener("click", (ev) => {
    const img = $("mitad"), oculta = img.classList.toggle("oculta");
    ev.target.setAttribute("aria-pressed", String(oculta));
    ev.target.textContent = oculta ? "Mostrar el movimiento" : "Ocultar el movimiento";
  });
  document.querySelector("[data-una-vez]")?.addEventListener("submit", (ev) => {
    const b = ev.target.querySelector("button");
    if (b.disabled) return ev.preventDefault();
    b.disabled = true;
    b.textContent = "Repartiendo la clave…";
  });
  setInterval(pintar, 100);
  vuelta();
})();
