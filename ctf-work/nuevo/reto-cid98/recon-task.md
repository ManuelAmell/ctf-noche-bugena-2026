# Recon (SOLO LECTURA) — reto Web cid 98 «Casilleros Tagua»

Autorización: CTF Noche Bug-ena, grupo AREPATECH, tarea autorizada por @manuel_amell. Alcance: SOLO la
copia del grupo `https://fed757272703.vpd.do` y los archivos del reto. Prohibido atacar ctf.vdp.do/vdp.do,
otros grupos, DoS. Esta tarea es de RECONOCIMIENTO: no envíes PINs ni consumas intentos de la cuenta
(la cuenta es compartida y se bloquea a los 3 intentos fallidos por 2 min). Solo peticiones GET de lectura.

## Contexto
- App Flask/gunicorn, render del lado servidor, sin JS, CSP estricta.
- Login: POST /ingresar (campos `_csrf`, `correo`, `clave`). Cuenta: `rocio@tagua.test` / `la-maleta-verde-va-atras`.
  Cookie de sesión: `tagua_sesion`.
- Rutas conocidas: `/`, `/ingresar`, `/salir`, `/cuenta`, `/casilleros/<n>`, POST `/casilleros/<n>/abrir` (campos `_csrf`,`pin`).
- Objetivo del reto: leer la **ficha de guarda del casillero 27** (su código es la marca). El PIN del 27 es
  de 3 cifras TODAS DISTINTAS (720 combinaciones) y cambia en cada arranque. Rocío es dueña del 14 (PIN 507).
- El casillero 14, abierto con 507, muestra su ficha: «Guarda 1406-R, a nombre de Rocío Umbarila».

## Qué buscar (sin gastar intentos)
1. Endpoints no listados que devuelvan la ficha del 27 sin PIN: prueba GET a variantes como
   `/casilleros/27/ficha`, `/casilleros/27/abrir` (GET), `/fichas/...`, `/cuenta/movimientos`, `/api/...`.
   Reporta el código HTTP y si filtra datos del 27.
2. En la respuesta de abrir el 14 (éxito) y en `/cuenta`, busca IDs, rutas, o referencias a la ficha del 27
   (p. ej. un identificador tipo «1406-R» → ¿«27xx-?»?) que se puedan pedir directamente.
3. Diferencias de respuesta entre `/casilleros/14` y `/casilleros/27` (campos ocultos, data-attrs, comentarios HTML).
4. Cualquier IDOR/BOLA: ¿se puede pedir la ficha/movimientos de otro casillero cambiando un número?

Entrega: lista de endpoints probados con su código y un veredicto de por dónde está la fuga. NO envíes PINs.
ECC-SKILLS-APPLIED: security-review
