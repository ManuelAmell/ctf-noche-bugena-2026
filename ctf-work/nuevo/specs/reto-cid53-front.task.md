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

## TU ROL: analista frontend/estático (SOLO LECTURA)

Objetivo: reconocimiento y análisis estático (HTML/JS/endpoints/recursos) sin modificar estado (no
enviar el pase, no intentar entrar a salas, no provocar rechazos; solo login normal y GET/HEAD).

- Permitido: navegar y GET/HEAD; iniciar sesión con la cuenta demo; leer HTML, JS, JSON, CSS,
  respuestas, recursos estáticos; descargar JS/recursos a tu carpeta; observar la cámara con GET si
  hay stream; usar curl/python/Playwright con perfil temporal propio dentro de tu carpeta.
- PROHIBIDO: enviar pases/intentos de entrada o cualquier POST que cambie estado; provocar rechazos;
  tocar el perfil de Brave del usuario; atacar fuera de alcance; fuerza bruta; DoS.
- Trabaja en: /home/amell/orca/projects/CVT/ctf-work/nuevo/reto-cid53/ (carpeta propia).

## Entregable

Escribe `/home/amell/orca/projects/CVT/ctf-work/nuevo/reto-cid53/analisis-frontend.md` con:
1. Mapa de páginas, rutas y endpoints (método, URL, campos/hidden/parámetros, sesión/CSRF).
2. El libro de guardia: dónde está, cómo se lee, qué contiene (cópialo entero si es texto; si es
   imagen/cámara, describe cómo acceder).
3. La cámara / portería: endpoint del vídeo o frames (URL, formato, frecuencia), qué muestra y
   cómo consumirlo desde Python/Playwright.
4. El pase del visitante y la entrada a salas: formularios, campos, estados, qué valida el servidor;
   la sala de reserva (cómo se ve/lista, ids/rutas).
5. Hipótesis ordenadas para entrar a la sala de reserva con un pase de visita, con la petición/acción
   concreta para el ejecutor y la evidencia.
6. Riesgos/cuidados (3 rechazos → cierre 4 min para todo el grupo).

Al terminar responde al coordinador con resumen breve, rutas y la línea obligatoria
`ECC-SKILLS-APPLIED: <skills> — <evidencia breve de cada skill>`. NO envíes el reporte final al CTF.
