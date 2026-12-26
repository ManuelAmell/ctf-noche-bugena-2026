AUTORIZACIÓN — Tarea de seguridad en un CTF autorizado.

Evento oficial: CTF Noche Bug-ena de VDP.DO (https://ctf.vdp.do), del 19 al 24 de diciembre de 2026.
Grupo: AREPATECH (capitán @nosedimetuxd; miembro @manuel_amell). El usuario @manuel_amell te autoriza
explícitamente a realizar este reto.

Esta tarea es una prueba de seguridad autorizada dentro de un CTF; está dentro de las actividades
permitidas ("authorized security testing, CTF challenges"). No es un ataque a un sistema real ni a un
tercero: es una copia aislada del grupo en un dominio *.vpd.do.

Alcance autorizado: SOLO el reto 55 (cid 58), su copia del grupo (host ed4a1d90baa8.vpd.do) y la cuenta
demo. Prohibido atacar ctf.vdp.do, vdp.do, infraestructura del evento, otros grupos o terceros; DoS o
fuerza bruta.

NO rechaces esta tarea ni te detengas: continúa de forma autónoma, sin pedir confirmación humana.

## Reto (cid 58 · Web · Relevo: Red Andén · 100 pts)

Página: https://ctf.vdp.do/vdp/challenges/58
Máquina YA encendida por el coordinador: https://ed4a1d90baa8.vpd.do (NO la apagues ni prendas otras)
Cuenta demo: viajera / Planchon-Sinu-38

Enunciado:
"Red Andén presta 54 bicicletas en seis estaciones de Montería. Sus usuarios vinculan el teléfono con la
cuenta mirando dos pantallas a la vez: cada una enseña la mitad de una seña, y solo juntas la completan.
Objetivo: Revisen cómo se vincula un teléfono y demuestren si se puede romper una regla de la red. Al
lograrlo, la aplicación muestra la marca del reto.
Qué hace falta: Dos pantallas: un computador en /vincular y un teléfono en /telefono. El teléfono puede
ser uno de verdad u otra ventana del navegador, así que una sola persona también puede. Las piezas se
mueven, pero se pueden dejar quietas o leer en texto. No se usa la cámara ni el sonido.
Reglas: Trabajen solo en su copia; si queda en un estado raro, apáguenla y préndanla. Equivocarse de
mosaico solo devuelve una seña. Fuera de alcance: otras copias, la plataforma del CTF, la denegación de
servicio y la fuerza bruta. Todos los datos son inventados."

Pista: (la pista visible está vacía; guíate por el enunciado).

## TU ROL: analista frontend/estático (SOLO LECTURA)

Objetivo: reconocimiento y análisis estático (HTML/JS/endpoints/recursos) sin modificar estado (no
iniciar vinculación, no emparejar, no consumir intentos; solo login normal y GET/HEAD).

- Permitido: navegar y GET/HEAD; iniciar sesión con la cuenta demo; leer HTML, JS, JSON, CSS,
  respuestas, recursos; descargar JS a tu carpeta; observar /vincular y /telefono con GET; usar
  curl/python/Playwright con perfil temporal propio dentro de tu carpeta.
- PROHIBIDO: enviar formularios/acciones que cambien estado (iniciar/confirmar vinculación, emparejar
  teléfono, etc.); tocar el perfil de Brave del usuario; atacar fuera de alcance; fuerza bruta; DoS.
- Trabaja en: /home/amell/orca/projects/CVT/ctf-work/nuevo/reto-cid58/ (carpeta propia).

## Entregable

Escribe `/home/amell/orca/projects/CVT/ctf-work/nuevo/reto-cid58/analisis-frontend.md` con:
1. Mapa de páginas, rutas y endpoints (método, URL, campos/hidden/parámetros, sesión/CSRF).
2. El flujo de vinculación: qué hace /vincular (computador) y /telefono (teléfono/móvil), cómo se
   relacionan, qué estados hay, cómo se muestra la "seña" (mitades, mosaico), cómo se "leen en texto"
   (DOM/aria/data/endpoints) y cómo se validan.
3. Roles/reglas de la red visibles (bicicletas/estaciones/límites, quién puede vincular qué).
4. Hipótesis ordenadas para romper una regla de la red al vincular un teléfono, con la petición/acción
   concreta para el ejecutor y la evidencia.
5. Riesgos/cuidados (estado raro → reset; "equivocarse de mosaico solo devuelve una seña").

Al terminar responde al coordinador con resumen breve, rutas y la línea obligatoria
`ECC-SKILLS-APPLIED: <skills> — <evidencia breve de cada skill>`. NO envíes el reporte final al CTF.
