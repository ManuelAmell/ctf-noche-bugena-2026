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
alcance: otras copias, la plataforma del CTF, la denegación del servicio y la fuerza bruta."

Pista oficial: "Hagan primero una ceremonia normal, de principio a fin, y lean su constancia. Después
miren qué manda cada dispositivo en cada paso."

## TU ROL: analista de lógica de negocio / reglamento (SIN MUTAR ESTADO)

Objetivo: entender el reglamento y la ceremonia de firma conjunta y diseñar el plan exacto para que el
ejecutor rompa una regla, SIN ejecutar ceremonias, firmas ni peticiones que alteren estado.

- Permitido: iniciar sesión de forma normal (una o ambas cuentas en contextos separados); navegar y leer
  páginas (reglamento, constancias, estado de la sala) con GET/HEAD; capturar el tráfico de navegación
  normal; leer JS si te ayuda; usar perfiles temporales propios dentro de tu carpeta.
- PROHIBIDO: avanzar/completar una ceremonia, firmar, aprobar, crear actas, enviar intentos fallidos
  (alarma), cualquier POST/PUT/PATCH/DELETE fuera del login, tocar el perfil de Brave del usuario,
  atacar fuera de alcance, fuerza bruta, DoS.
- Trabaja en: /home/amell/orca/projects/CVT/ctf-work/nuevo/reto-cid50/ (carpeta propia).

## Entregable

Escribe `/home/amell/orca/projects/CVT/ctf-work/nuevo/reto-cid50/analisis-logica.md` con:
1. Reglamento completo de la firma conjunta (reglas visibles, roles de Tesorería y Fiscalía, qué exige
   cada paso/acta y qué constancia genera).
2. Contrato de la ceremonia: pasos, endpoints/métodos/campos, qué guarda el servidor, qué confía del
   cliente, sesiones/cookies/CSRF, y cómo se relacionan los dos dispositivos.
3. Los símbolos animados: qué papel juegan en la ceremonia y si su validación es débil/eludible.
4. Hipótesis de "regla del reglamento que se puede romper" ordenadas por probabilidad/seguridad ante la
   alarma; para cada una, petición exacta sugerida al ejecutor (URL, método, payload, cabeceras) y
   respuesta esperada que mostraría la marca.
5. Plan y contingencias (si se activa alarma o la copia queda rara: pedir reset al coordinador).

Al terminar responde al coordinador con un resumen breve, las rutas de tus archivos y la línea
obligatoria `ECC-SKILLS-APPLIED: <skills> — <evidencia breve de cada skill>`. NO envíes el reporte final.
