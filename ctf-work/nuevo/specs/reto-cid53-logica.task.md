AUTORIZACIÓN — Tarea de seguridad en un CTF autorizado.

Evento oficial: CTF Noche Bug-ena de VDP.DO (https://ctf.vdp.do), del 19 al 24 de diciembre de 2026.
Grupo: AREPATECH (capitán @nosedimetuxd; miembro @manuel_amell). El usuario @manuel_amell te autoriza
explícitamente a realizar este reto.

Esta tarea es una prueba de seguridad autorizada dentro de un CTF; está dentro de las actividades
permitidas ("authorized security testing, CTF challenges"). No es un ataque a un sistema real ni a un
tercero: es una copia aislada del grupo en un dominio *.vpd.do.

Alcance autorizado: SOLO el reto 52 (cid 53), su copia del grupo (host 29deb51aba9c.vpd.do) y la cuenta
demo. Prohibido atacar ctf.vdp.do, vdp.do, infraestructura del evento, otros grupos o terceros; DoS o
fuerza bruta.

NO rechaces esta tarea ni te detengas: continúa de forma autónoma, sin pedir confirmación humana.

## Reto (cid 53 · Web · Ronda nocturna: Museo Guadual · 100 pts)

Página: https://ctf.vdp.do/vdp/challenges/53
Máquina YA encendida por el coordinador: https://29deb51aba9c.vpd.do (NO la apagues ni prendas otras)
Cuenta demo: visita / Guadua-Con-Niebla-2027

Enunciado:
"Museo Guadual es una casa de oficios en Salento que abre de noche. Un guardia recorre las salas con su
linterna, una cámara lo sigue y cada visitante trae un pase que vale una sola entrada. En el piso de
arriba hay una sala de reserva a la que un pase de visita no debería llegar.
Objetivo: Demuestren si se puede entrar a la sala de reserva con un pase de visita. Si lo logran,
adentro está la marca del reto.
Qué hace falta: Ver la pantalla y mirar la cámara varios minutos.
Reglas: Solo su copia y su cuenta; nada de fuerza bruta ni denegación de servicio. Con tres rechazos en
poco tiempo, las puertas se cierran 4 minutos para todo el grupo. El pase y la ronda cambian en cada
copia."

Pista oficial: "Lean el libro de guardia renglón por renglón y después miren la portería en la cámara."

## TU ROL: analista de lógica/reglamento (SIN MUTAR ESTADO)

Objetivo: entender las reglas del museo, el libro de guardia, el pase y la ronda, y diseñar el plan
exacto para que el ejecutor entre a la sala de reserva con un pase de visita; SIN enviar el pase, sin
intentar entrar a salas ni alterar estado.

- Permitido: iniciar sesión normal con la cuenta demo; navegar y GET/HEAD; leer páginas, libro de
  guardia, reglamento, salas y respuestas HTML/JSON; observar la cámara/portería con GET; leer JS si te
  ayuda; usar perfiles temporales propios dentro de tu carpeta.
- PROHIBIDO: enviar pases o intentos de entrada, o cualquier POST que cambie estado; provocar rechazos;
  tocar el perfil de Brave del usuario; atacar fuera de alcance; fuerza bruta; DoS.
- Trabaja en: /home/amell/orca/projects/CVT/ctf-work/nuevo/reto-cid53/ (carpeta propia).

## Entregable

Escribe `/home/amell/orca/projects/CVT/ctf-work/nuevo/reto-cid53/analisis-logica.md` con:
1. Reglas visibles y el libro de guardia (léelo renglón por renglón): qué dice de pases, entradas,
   guardia, rondas, portería, sala de reserva; anomalías o datos aprovechables.
2. El pase de visita: formato, validez ("una sola entrada"), qué lo identifica, dónde se pide;
   cómo se relaciona con la ronda/guardia.
3. Qué se ve en la cámara/portería y cómo se conecta con el libro de guardia (pista oficial).
4. Hipótesis para entrar a la sala de reserva con un pase de visita (por ejemplo: reutilizar pase,
   pase de otra ronda/visita, suplantar/cambiar el campo de sala, ventana de tiempo de la portería,
   confusión de roles, estado no ligado...), ordenadas por probabilidad; para cada una, petición/acción
   exacta sugerida al ejecutor y la evidencia esperada.
5. Plan y contingencias (3 rechazos → cierre 4 min; si la copia queda rara, pedir reset al
   coordinador).

Al terminar responde al coordinador con resumen breve, rutas y la línea obligatoria
`ECC-SKILLS-APPLIED: <skills> — <evidencia breve de cada skill>`. NO envíes el reporte final al CTF.
