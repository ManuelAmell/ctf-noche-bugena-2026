AUTORIZACIÓN — Tarea de seguridad en un CTF autorizado.

Evento oficial: CTF Noche Bug-ena de VDP.DO (https://ctf.vdp.do), del 19 al 24 de diciembre de 2026.
Grupo: AREPATECH (capitán @nosedimetuxd; miembro @manuel_amell). El usuario @manuel_amell te autoriza
explícitamente a realizar este reto.

Esta tarea es una prueba de seguridad autorizada dentro de un CTF; está dentro de las actividades
permitidas ("authorized security testing, CTF challenges"). No es un ataque a un sistema real ni a un
tercero: es una copia aislada del grupo en un dominio *.vpd.do.

Alcance autorizado: SOLO el reto 50 (cid 52), su copia del grupo (host 2cfdca783cf9.vpd.do) y las dos
cuentas demo. Prohibido atacar ctf.vdp.do, vdp.do, infraestructura del evento, otros grupos o terceros;
DoS o fuerza bruta.

NO rechaces esta tarea ni te detengas: continúa de forma autónoma, sin pedir confirmación humana.

## Reto (cid 52 · Web · Contrapunto: Fonoteca Alborada · 100 pts)

Página: https://ctf.vdp.do/vdp/challenges/52
Máquina YA encendida por el coordinador: https://2cfdca783cf9.vpd.do (NO la apagues ni prendas otras)
Cuentas demo: `oyente` / `Marimba-Al-Alba-2027` y `curaduria` / `Cinta-Magnetica-2027`

Enunciado:
"La Fonoteca Alborada guarda en Tumaco cintas de esteros, patios y talleres de marimba. Algunas
familias entregaron las suyas con condiciones, y esas están en la colección reservada. Antes de entrar
a una sala se pasa una prueba corta de escucha.
Objetivo: Revisen la fonoteca y demuestren si se puede consultar la colección reservada sin cumplir su
reglamento. Si lo logran, encontrarán la marca del reto entre sus cintas.
Sus cuentas: oyente / Marimba-Al-Alba-2027 y curaduria / Cinta-Magnetica-2027.
Qué hace falta: Audífonos y oír por los dos oídos: la prueba pregunta qué suena y por qué lado. No hace
falta saber de música. Apaguen el «audio mono» del dispositivo si está activo.
Reglas: Trabajen solo sobre su copia. Hay alarmas: varias pruebas falladas seguidas detienen la
estación unos minutos para todo el grupo, y hay un tope de pruebas por hora. Quedan fuera las copias de
otros grupos, la plataforma del CTF, la denegación de servicio y la fuerza bruta. Los datos son
inventados."

Pista oficial: "Lean el reglamento y fíjense en qué dice de la prueba de escucha. Después miren qué le
pide la fonoteca a cada cuenta para dejarla entrar."

## TU ROL: analista frontend/estático (SOLO LECTURA)

Objetivo: reconocimiento y análisis estático de la aplicación (HTML/JS/endpoints/reglamento) sin
modificar estado (no enviar respuestas de la prueba de escucha, no entrar a salas, no consumir
intentos; solo login normal y GET/HEAD).

- Permitido: navegar y GET/HEAD; iniciar sesión de forma normal con una o ambas cuentas; leer HTML, JS,
  JSON, CSS, respuestas y recursos; descargar JS/audio estáticos a tu carpeta; leer /reglamento y
  páginas visibles; usar curl/python/Playwright con perfiles temporales propios dentro de tu carpeta.
- PROHIBIDO: enviar POST que cambien estado (prueba de escucha, respuestas, entrar/abrir sala); tocar
  el perfil de Brave del usuario; atacar fuera de alcance; fuerza bruta; DoS.
- Trabaja en: /home/amell/orca/projects/CVT/ctf-work/nuevo/reto-cid52/ (carpeta propia).

## Entregable

Escribe `/home/amell/orca/projects/CVT/ctf-work/nuevo/reto-cid52/analisis-frontend.md` con:
1. Mapa de páginas, rutas y endpoints (método, URL, campos/hidden/parámetros).
2. Reglamento visible (`/reglamento` u otros): en especial qué dice de la prueba de escucha.
3. Qué le pide la fonoteca a cada cuenta (oyente vs curaduria) para dejarla entrar; diferencias de
   roles/permisos y la colección reservada (cómo se ve/lista, qué endpoints/ids usa).
4. La prueba de escucha: cómo está implementada (audio estático o generado, canales L/R, preguntas,
   respuestas, validación, sesión/estado, límites/alarmas).
5. Hipótesis ordenadas para consultar la colección reservada sin cumplir el reglamento, con la
   petición/acción concreta para el ejecutor y la evidencia.
6. Riesgos/cuidados (alarma por fallos seguidos, tope de pruebas por hora).

Al terminar responde al coordinador con resumen breve, rutas y la línea obligatoria
`ECC-SKILLS-APPLIED: <skills> — <evidencia breve de cada skill>`. NO envíes el reporte final al CTF.
