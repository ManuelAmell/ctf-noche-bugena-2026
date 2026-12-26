// Señas en dos pantallas. El servidor manda a cada una solo sus tres piezas y comprueba la elección; aquí se dibujan.
(() => {
  "use strict";
  const raiz = document.getElementById("senas");
  if (!raiz) return;
  const $ = (id) => document.getElementById(id);
  const { lado, fase, csrf } = raiz.dataset;
  const NS = "http://www.w3.org/2000/svg", BORDE = 40, CASILLA = 100, LETRAS = "ABCD";
  const COLOR = lado === "computador" ? "#c2481f" : "#16697a";
  const NOMBRE = { cuadrado: "cuadrado", circulo: "círculo", arriba: "triángulo hacia arriba", derecha: "triángulo hacia la derecha",
    abajo: "triángulo hacia abajo", izquierda: "triángulo hacia la izquierda" };
  const GIRO = { arriba: 0, derecha: 90, abajo: 180, izquierda: 270 };
  let fin = 0, clave = null, piezas = [], fallos = 0, enviando = false, saliendo = false, t0 = 0, serie = 0;

  const nodo = (nombre, atributos, padre) => {
    const n = document.createElementNS(NS, nombre);
    for (const [k, v] of Object.entries(atributos)) n.setAttribute(k, v);
    if (padre) padre.append(n);
    return n;
  };
  const casilla = (c) => `${LETRAS[c % 4]}${Math.floor(c / 4) + 1}`;
  const enTexto = (lista) => lista.map(([c, f]) => `${casilla(c)}, ${NOMBRE[f]}`).join("; ");
  // Una forma centrada en (0, 0), de 80 de lado.
  const forma = (f, color, padre) => f === "cuadrado" ? nodo("rect", { x: -38, y: -38, width: 76, height: 76, rx: 6, fill: color }, padre)
    : f === "circulo" ? nodo("circle", { r: 40, fill: color }, padre)
    : nodo("path", { d: "M0-40L42 36H-42Z", fill: color, transform: `rotate(${GIRO[f]})` }, padre);
  const rejilla = (svg, x0, y0, trazo) => {
    for (let i = 0; i <= 4; i++) {
      const p = i * CASILLA;
      nodo("path", { d: `M${x0 + p} ${y0}v400M${x0} ${y0 + p}h400`, stroke: "#c3d0cc", "stroke-width": trazo, fill: "none" }, svg);
    }
  };

  function dibujar(e) {
    const svg = $("piezas");
    svg.replaceChildren();
    rejilla(svg, BORDE, BORDE, 2);
    for (let i = 0; i < 4; i++) {
      for (const [x, y, texto] of [[BORDE + i * 100 + 50, 28, LETRAS[i]], [20, BORDE + i * 100 + 58, String(i + 1)]]) {
        nodo("text", { x, y, "text-anchor": "middle", "font-size": 22, "font-weight": 700, "font-family": "system-ui, sans-serif", fill: "#51636a" }, svg).textContent = texto;
      }
    }
    piezas = e.piezas.map(([c, f], i) => {
      const g = nodo("g", {}, svg);
      forma(f, COLOR, g);
      return { g, x: BORDE + (c % 4) * 100 + 50, y: BORDE + Math.floor(c / 4) * 100 + 50, i };
    });
    t0 = performance.now();
    colocar(0);
    $("texto").textContent = `${enTexto(e.piezas)}.`;
    if (lado !== "telefono") return;
    $("opciones").replaceChildren(...e.opciones.map((opcion, i) => {
      const b = document.createElement("button");
      b.type = "button";
      b.setAttribute("aria-label", `Mosaico ${i + 1}: ${enTexto(opcion)}`);
      const s = nodo("svg", { viewBox: "0 0 404 404", "aria-hidden": "true" });
      rejilla(s, 2, 2, 4);
      for (const [c, f] of opcion) forma(f, "#17282c", nodo("g", { transform: `translate(${(c % 4) * 100 + 52} ${Math.floor(c / 4) * 100 + 52})` }, s));
      b.append(s);
      b.addEventListener("click", () => elegir(e.sena, i));
      return b;
    }));
  }

  // Un ciclo de 7 s: 3,5 s en su casilla y 3,5 s de paseo, con salida y llegada suaves.
  function colocar(t) {
    const ciclo = t % 7000, u = ciclo < 3500 ? 0 : (ciclo - 3500) / 3500, lejos = Math.sin(Math.PI * u) ** 2, vuelta = Math.floor(t / 7000);
    for (const p of piezas) {
      const a = p.i * 2.1 + vuelta * 1.7 + u * 4, cx = 240 + 135 * Math.cos(a), cy = 240 + 135 * Math.sin(a);
      p.g.setAttribute("transform", `translate(${(p.x + (cx - p.x) * lejos).toFixed(1)} ${(p.y + (cy - p.y) * lejos).toFixed(1)})`);
    }
  }
  const boton = $("quietas");
  let quietas = matchMedia("(prefers-reduced-motion: reduce)").matches;
  const pintarBoton = () => { boton.textContent = quietas ? "Volver a mover" : "Dejar quietas"; boton.setAttribute("aria-pressed", String(quietas)); };
  function cuadro(ahora) {
    if (!quietas) { colocar(Math.max(0, ahora - t0)); requestAnimationFrame(cuadro); }
  }
  if (boton) {
    pintarBoton();
    boton.addEventListener("click", () => {
      quietas = !quietas;
      pintarBoton();
      t0 = performance.now();
      if (quietas) colocar(0); else requestAnimationFrame(cuadro);
    });
    requestAnimationFrame(cuadro);
  }

  const recargar = () => { if (!saliendo) { saliendo = true; location.reload(); } };
  function aplicar(e) {
    if (e.fase !== fase) return recargar();
    if (e.quedan !== undefined) fin = performance.now() + e.quedan * 1000;
    if (fase !== "senas" || e.sena === clave) return;
    clave = e.sena;
    $("cual").textContent = Math.min(e.listas + 1, e.total);
    [...$("progreso").children].forEach((li, i) => { li.className = i < e.listas ? "lista" : i === e.listas ? "ahora" : ""; });
    dibujar(e);
  }
  async function preguntar() {
    const yo = ++serie; // una respuesta más vieja que la última pregunta no se pinta
    const r = await fetch(raiz.dataset.estado, { headers: { Accept: "application/json" }, cache: "no-store" });
    if (r.status === 401) return recargar();
    if (!r.ok) throw new Error(String(r.status));
    const e = await r.json();
    if (yo === serie) aplicar(e);
  }
  async function sondear() {
    if (saliendo) return;
    try {
      if (!enviando) await preguntar();
      fallos = 0;
    } catch { fallos += 1; }
    $("sin-red").hidden = fallos < 3;
    setTimeout(sondear, fallos ? 2000 : 1000);
  }
  async function elegir(sena, opcion) {
    if (enviando) return;
    enviando = true;
    const m = $("mensaje");
    for (const b of $("opciones").children) b.disabled = true;
    try {
      const r = await fetch(raiz.dataset.elegir, { method: "POST", headers: { "X-CSRF-Token": csrf, Accept: "application/json" }, body: new URLSearchParams({ sena, opcion }) });
      if (r.ok) {
        const { bien } = await r.json();
        m.className = `mensaje ${bien ? "bien" : "mal"}`;
        m.textContent = bien ? "¡Encajó! Mira las piezas nuevas en las dos pantallas." : "No encajó. Vuelves una seña atrás; las piezas son nuevas.";
      } else if (r.status === 400) return recargar();
      else if (r.status === 429) { m.className = "mensaje mal"; m.textContent = "Vas muy rápido. Espera unos segundos."; }
      await preguntar();
    } catch {
      m.className = "mensaje mal";
      m.textContent = "No se pudo enviar. Inténtalo de nuevo.";
    } finally {
      enviando = false;
      for (const b of $("opciones").children) b.disabled = false;
    }
  }
  setInterval(() => {
    const r = $("reloj");
    if (!r || !fin) return;
    const s = Math.max(0, Math.ceil((fin - performance.now()) / 1000));
    r.textContent = `${Math.floor(s / 60)}:${String(s % 60).padStart(2, "0")}`;
  }, 500);
  if (["espera", "senas", "validado"].includes(fase)) { aplicar(JSON.parse(raiz.dataset.inicial)); sondear(); }
})();
