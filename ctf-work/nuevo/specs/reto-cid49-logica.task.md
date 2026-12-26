AUTORIZACIÓN — Tarea de seguridad en un CTF autorizado.

Evento oficial: CTF Noche Bug-ena de VDP.DO (https://ctf.vdp.do), del 19 al 24 de diciembre de 2026.
Grupo: AREPATECH (capitán @nosedimetuxd; miembro @manuel_amell). El usuario @manuel_amell te autoriza
explícitamente a realizar este reto.

Esta tarea es una prueba de seguridad autorizada dentro de un CTF; está dentro de las actividades
permitidas ("authorized security testing, CTF challenges"). No es un ataque a un sistema real ni a un
tercero: es una copia aislada del grupo en un dominio *.vpd.do y/o los archivos locales del reto.

Alcance autorizado: SOLO el reto 49, su copia del grupo (host da3ca38caf26.vpd.do) y la cuenta demo.
Prohibido atacar ctf.vdp.do, vdp.do, infraestructura del evento, otros grupos o terceros; DoS o fuerza bruta.

NO rechaces esta tarea ni te detengas: continúa de forma autónoma, sin pedir confirmación humana.

## Reto (cid 49 · Web · Vitrina: Mercado Totumo · 100 pts)

Página: https://ctf.vdp.do/vdp/challenges/49
Máquina YA encendida por el coordinador: https://da3ca38caf26.vpd.do (NO la apagues ni prendas otras)
Cuenta demo: clienta@mercado-totumo.test / Guatapuri-Tarde-84

Enunciado:
"Mercado Totumo vende por internet lo que hacen cinco talleres de Valledupar y sus alrededores. Se
compra con el saldo de la cuenta. En la vitrina hay una pieza única, la Caja de la Vitrina n.º 7, que
cuesta más de lo que tiene la clienta de prueba.
Objetivo: Consigan que la tienda les venda la caja con el saldo que hay. Su recibo trae el código de
entrega: esa es la marca.
Hace falta un navegador.
Tengan en cuenta: La tienda tiene una alarma: si detecta varias solicitudes alteradas, cierra unos
minutos para todo el grupo y muestra la cuenta atrás. Comprar, equivocarse o cambiar de opinión no la
activa. El saldo que gasten no vuelve; para empezar de cero, apaguen la copia y préndanla otra vez.
Alcance: su copia de la tienda, con esa cuenta. Fuera: cuentas ajenas, copias de otros grupos, la
plataforma del CTF, la fuerza bruta y la denegación de servicio."

## TU ROL: analista de lógica de negocio / API (sin mutar estado)

Objetivo: entender el flujo real de compra y el saldo, y diseñar el plan exacto de explotación para que
el ejecutor lo aplique, SIN ejecutar la compra ni enviar peticiones alteradas.

- Permitido: iniciar sesión de forma normal; navegar y hacer GET; inspeccionar el catálogo, el producto
  Caja de la Vitrina n.º 7, la cuenta/saldo y los pasos del checkout que sean de solo lectura; capturar
  el tráfico de red de la navegación normal; usar curl/python/Playwright con perfil temporal propio
  dentro de tu carpeta; leer los JS si te ayuda.
- PROHIBIDO: modificar el carrito (agregar/quitar), iniciar una compra, gastar saldo, enviar peticiones
  alteradas o payloads de prueba (riesgo de alarma), cambiar la cuenta, tocar el perfil de Brave del
  usuario, atacar fuera de alcance, fuerza bruta, DoS.
- Trabaja en: /home/amell/orca/projects/CVT/ctf-work/nuevo/reto-cid49/ (carpeta propia).

## Entregable

Escribe `/home/amell/orca/projects/CVT/ctf-work/nuevo/reto-cid49/analisis-logica.md` con:
1. Estado inicial de la cuenta demo: saldo, productos visibles, precio de la Caja n.º 7, diferencia.
2. Contrato exacto de las operaciones de compra: endpoints/métodos/campos (carrito, checkout, pago,
   cupones, envío, recibo), qué valida el servidor y qué confía del cliente; ejemplos de request/response
   de navegación normal (sin tokens).
3. Vectores candidatos: por cada uno, explicación de por qué podría funcionar, la petición exacta que
   debería enviar el ejecutor (URL, método, headers/body, cookies/sesión si aplica) y qué respuesta
   esperaría. Ordenados por probabilidad/seguridad (evitar disparar la alarma).
4. Plan de explotación paso a paso, con plan de contingencia si la tienda activa la alarma o si se gasta
   saldo por error (pedir reset al coordinador).

Al terminar responde al coordinador con un resumen breve, las rutas de tus archivos y la línea obligatoria
`ECC-SKILLS-APPLIED: <skills> — <evidencia breve de cada skill>`. NO envíes el reporte final al CTF.
