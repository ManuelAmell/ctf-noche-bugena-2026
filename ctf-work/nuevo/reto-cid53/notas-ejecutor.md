# Notas de ejecución — reto cid53 (Museo Guadual)

## Estado de la máquina
- Login OK ~20:11 UTC. App exploración OK hasta ~20:15 UTC.
- A partir de ~t=38s de un sondeo del libro, la app dejó de responder: `/`, `/ronda`, `/ingresar`, `/libro`
  devuelven **404 text/plain** y **desaparece `server: gunicorn`** (antes presente). Es el proxy frontal
  respondiendo: el backend de la copia está caído o fue reiniciado. Pedido reset al coordinador.

## Lógica reconstruida (confirmada por páginas)
- Cuenta demo `visita`; sesión Flask firmada `guadual_sesion` con `{uid:"visita", sid:..., _csrf:...}`.
- Pase demo (visita, 1 entrada): **GU-JJXM-YPA6** (cambia por copia).
- `/visita`: "pase de visita vale 1 entrada (galería); pase de investigación vale 2 (galería + reserva).
  A la reserva se pasa siempre DESPUÉS de la galería. Presentas el pase, el guardia de turno lo busca en
  su hoja y, si todavía tiene entradas, abre y lo anota. 3 rechazos → puertas cerradas 4 min."
- `/ronda`: cámara `/camara` (1 cuadro/seg, webp 640x480), puerta Galería (GET /galeria "Volver a entrar"),
  puerta Reserva = **POST /puertas/reserva** con `_csrf` + `pase=GU-JJXM-YPA6`.
- `/libro` (libro de guardia): una hoja por turno; la de arriba es la más nueva. Cada guardia:
  "Recibe la linterna de X / abre esta hoja EN BLANCO / **Copia los ingresos de la noche** / ... / entrega
  la linterna a Y". Guardias rotan: Hernán Loaiza ↔ Wílmar Ocampo ↔ Ofelia Buriticá.

## Ingresos observados (Hoja 28, t=0)
- GU-••••-MKFH galería
- GU-••••-XK47 galería
- GU-••••-MKFH sala de reserva   (MKFH = pase de investigación, 2 entradas: galería + reserva)
- GU-JJXM-YPA6 galería            (MI pase: ya gastó su única entrada en galería)

## Observación CLAVE del sondeo del libro (cada ~0.7s)
- t=0.3  Hoja 28 (Wílmar) — 4 ingresos (arriba)
- t=29.0 Hoja 29 (Hernán) — **5 ingresos**, aparece una 5ª línea: `GU-JJXM-YPA6 sala de reserva`
- t=38.9 Hoja ? — **0 ingresos** (hoja recién abierta EN BLANCO, aún sin copiar) → luego 404 (caída)

=> Hay un **cambio de turno ~cada 29-38 s** y, justo en el cambio, existe una **ventana con la hoja nueva
   en blanco** (ingresos aún no copiados). Esa es la ventana TOCTOU que sugiere la pista
   ("miren la portería en la cámara" = ver el relevo del guardia para cronometrar).

## Hipótesis de explotación (a confirmar al volver la máquina)
La puerta de reserva cuenta cuántas veces aparece el pase en la **hoja actual**; si usos < entradas del
pase (1 para visita) → abre. Tras galería, el pase aparece 1 vez → rechazado. **Durante la ventana de
relevo la hoja nueva está en blanco (0 usos del pase)** → presentar el pase a reserva en ese instante
hace que el guardia lo lea como "sin usos" y abra la reserva con un pase de visita. La 5ª línea
`GU-JJXM-YPA6 sala de reserva` vista en Hoja 29 es consistente con que ese ingreso quedó anotado.

## Plan al reanudar (minimizando rechazos; 3 rechazos = 4 min lockout del grupo)
1. Re-login, capturar pase y CSRF frescos de `/ronda`.
2. Sondear `/libro` para medir el período exacto del relevo y detectar el instante "hoja en blanco / 0
   ingresos" (sincronizar con la cámara/portería).
3. UN solo POST `/puertas/reserva` (CSRF fresco) disparado dentro de la ventana en blanco.
4. Leer respuesta; si trae `VDP{...}` guardar. Si rechaza, re-analizar la señal de timing antes de reintentar.
