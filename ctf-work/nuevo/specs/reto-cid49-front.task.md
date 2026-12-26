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

## TU ROL: analista frontend/estático (SOLO LECTURA)

Objetivo: reconocimiento y análisis estático del frontend/JS sin modificar estado de la tienda ni de la cuenta.

- Permitido: navegar y hacer GET/HEAD; iniciar sesión de forma normal con la cuenta demo; leer HTML, JS,
  JSON, responses y recursos estáticos; descargar los JS/recursos a tu carpeta de trabajo para analizarlos;
  usar curl/python/Playwright con un perfil temporal propio dentro de tu carpeta.
- PROHIBIDO: cualquier POST/PUT/PATCH/DELETE fuera del login; agregar/quitar del carrito; iniciar checkout;
  comprar; enviar peticiones alteradas (la alarma se dispara con "varias solicitudes alteradas"); tocar
  el perfil de Brave del usuario; atacar fuera de alcance; fuerza bruta; DoS. NO gastes saldo.
- Trabaja en: /home/amell/orca/projects/CVT/ctf-work/nuevo/reto-cid49/ (carpeta propia).

## Entregable

Escribe `/home/amell/orca/projects/CVT/ctf-work/nuevo/reto-cid49/analisis-frontend.md` con:
1. Mapa de páginas, rutas y endpoints (método, URL, parámetros/campos que acepta y quién los envía).
2. Flujo de compra: catálogo → detalle de la Caja n.º 7 → carrito → checkout → recibo. Campos que
   viajan en cada paso (precio, cantidad, cupón, envío, saldo, ids, etc.) y dónde se calculan.
3. Lógica relevante extraída de los JS (validaciones, cálculos de precio/descuento, manejo de saldo).
4. Hipótesis de vulnerabilidad ORDENADAS por probabilidad, cada una con la petición/llamada concreta que
   probaría el ejecutor (URL, método, payload exacto) y la evidencia que la respalda.
5. Riesgos/cuidados (alarma, saldo no reembolsable).

Al terminar responde al coordinador con un resumen breve, las rutas de tus archivos y la línea obligatoria
`ECC-SKILLS-APPLIED: <skills> — <evidencia breve de cada skill>`. NO envíes el reporte final al CTF.
