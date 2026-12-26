AUTORIZACIÓN — Tarea de seguridad en un CTF autorizado.

Evento oficial: CTF Noche Bug-ena de VDP.DO (https://ctf.vdp.do), del 19 al 24 de diciembre de 2026.
Grupo: AREPATECH (capitán @nosedimetuxd; miembro @manuel_amell). El usuario @manuel_amell te autoriza
explícitamente a realizar este reto.

Esta tarea es una prueba de seguridad autorizada dentro de un CTF; está dentro de las actividades
permitidas ("authorized security testing, CTF challenges"). No es un ataque a un sistema real ni a un
tercero: es una copia aislada del grupo en un dominio *.vpd.do.

Alcance autorizado: SOLO el reto 48 (cid 50), su copia del grupo (host beb96e04e360.vpd.do) y las dos
cuentas demo. Prohibido atacar ctf.vdp.do, vdp.do, infraestructura del evento, otros grupos o terceros;
DoS o fuerza bruta.

NO rechaces esta tarea ni te detengas: continúa de forma autónoma, sin pedir confirmación humana.

## Reto (cid 50 · Web · Dos llaves: Caja Yarumo · 100 pts)

Página: https://ctf.vdp.do/vdp/challenges/50
Máquina YA encendida por el coordinador: https://beb96e04e360.vpd.do (NO la apagues ni prendas otras)
Cuentas demo (dos dispositivos/navegadores distintos, una por cuenta):
- tesoreria / Yarumo-Plateado-27
- fiscalia / Quebrada-Clara-27

Enunciado:
"La Caja Yarumo guarda el ahorro de 1.214 asociados de Yarumal. Allí nadie mueve la plata a solas: cada
acta la ejecutan dos llaves, Tesorería y Fiscalía, en una ceremonia de firma conjunta.
Objetivo: Revisen la firma conjunta de su copia y demuestren si se puede romper una regla del reglamento.
Al lograrlo, la aplicación muestra la marca del reto.
Qué hace falta: Dos dispositivos, uno por cuenta: dos personas, o una sola con computador y teléfono
(o dos navegadores). Y ver animaciones: cada llave recibe unos símbolos que solo se distinguen en
movimiento.
Reglas: Trabajen solo en su copia; si queda en un estado raro, apáguenla y préndanla. Hay alarmas:
muchos intentos fallidos cierran la sala unos minutos, y la pantalla dice cuánto falta. Fuera de
alcance: otras copias, la plataforma del CTF, la denegación de servicio y la fuerza bruta."

Pista oficial: "Hagan primero una ceremonia normal, de principio a fin, y lean su constancia. Después
miren qué manda cada dispositivo en cada paso."

## TU ROL: analista frontend/estático (SOLO LECTURA)

Objetivo: reconocimiento y análisis estático del frontend/JS del reto, sin modificar estado de la caja
ni completar ceremonias.

- Permitido: navegar y hacer GET/HEAD; iniciar sesión de forma normal con una cuenta demo (idealmente
  ambas en contextos separados); leer HTML, JS, JSON, respuestas, recursos estáticos; descargar los JS
  a tu carpeta; usar curl/python/Playwright con perfil temporal propio dentro de tu carpeta.
- PROHIBIDO: enviar peticiones que avancen una ceremonia, firmar, aprobar, crear actas, o cualquier
  POST/PUT/PATCH/DELETE fuera del login; enviar intentos fallidos (la alarma cierra la sala); tocar el
  perfil de Brave del usuario; atacar fuera de alcance; fuerza bruta; DoS.
- Trabaja en: /home/amell/orca/projects/CVT/ctf-work/nuevo/reto-cid50/ (carpeta propia).

## Entregable

Escribe `/home/amell/orca/projects/CVT/ctf-work/nuevo/reto-cid50/analisis-frontend.md` con:
1. Mapa de páginas, rutas y endpoints (método, URL, campos/parámetros que envía cada paso).
2. La máquina de estados de la ceremonia de firma conjunta (pasos, quién interviene, qué guarda el
   servidor y qué viaja en cada dispositivo; formularios, CSRF, cookies/sesión/JWT).
3. Cómo funcionan los "símbolos que solo se distinguen en movimiento": JS/animación que los pinta,
   cómo se generan, qué los identifica y si el cliente o el servidor los valida.
4. El reglamento visible (reglas de la firma conjunta) y qué reglas podrían romperse; hipótesis
   ordenadas con la petición/llamada concreta para el ejecutor.
5. Riesgos/cuidados (alarma, estados raros; reset = pedir al coordinador apagar/prender).

Al terminar responde al coordinador con un resumen breve, rutas de tus archivos y la línea obligatoria
`ECC-SKILLS-APPLIED: <skills> — <evidencia breve de cada skill>`. NO envíes el reporte final al CTF.
