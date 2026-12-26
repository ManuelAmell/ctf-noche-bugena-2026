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

## Reto 48 (cid 50) · Web · Dos llaves: Caja Yarumo · 100 pts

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

## TU OBJETIVO

Encuentra la flag (marca `VDP{...}`) del reto 48. Trabaja rápido (~10-15 min) y con cuidado con la
alarma (no fuerza bruta ni ráfagas de intentos fallidos).

Contexto que puede ayudarte (opcional, en disco):
- `/home/amell/orca/projects/CVT/ctf-work/nuevo/reto-cid50/analisis-logica.md` (análisis de lógica
  read-only del flujo y el reglamento).
- `/home/amell/orca/projects/CVT/ctf-work/nuevo/reto-cid50/evidencia/` (capturas y mitades APNG).

Cuidados:
- Otros agentes pueden estar usando la misma copia: antes de crear ceremonias o firmar mira
  `GET /ceremonia/estado`; si hay una ceremonia en curso ajena, espera/coordina; no apagues ni
  prendas la máquina (si necesitas reset, pídelo al coordinador con `ask`).
- Puedes usar dos sesiones Playwright/curl separadas (tesoreria y fiscalia).
- NO envíes el reporte a la web del CTF (lo hace el coordinador tras verificar que el reto siga sin
  resolver). Trabaja en `/home/amell/orca/projects/CVT/ctf-work/nuevo/reto-cid50/`.

## Entregable

1. Escribe `/home/amell/orca/projects/CVT/ctf-work/nuevo/reto-cid50/opus55-resultado.md` con: la flag
   `VDP{...}`, la secuencia/evidencia que la sostiene (peticiones/respuestas sin tokens) y notas.
2. Responde con la flag, rutas y la línea obligatoria
   `ECC-SKILLS-APPLIED: <skills> — <evidencia breve de cada skill>`.
