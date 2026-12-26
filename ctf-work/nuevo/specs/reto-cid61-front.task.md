AUTORIZACIÓN — Tarea de seguridad en un CTF autorizado.

Evento oficial: CTF Noche Bug-ena de VDP.DO (https://ctf.vdp.do), del 19 al 24 de diciembre de 2026.
Grupo: AREPATECH (capitán @nosedimetuxd; miembro @manuel_amell). El usuario @manuel_amell te autoriza
explícitamente a realizar este reto.

Esta tarea es una prueba de seguridad autorizada dentro de un CTF; está dentro de las actividades
permitidas ("authorized security testing, CTF challenges"). No es un ataque a un sistema real ni a un
tercero: es una copia aislada del grupo en un dominio *.vpd.do y/o los archivos locales del reto.

Alcance autorizado: SOLO el reto cid 61, su copia del grupo (host *.vpd.do que se indique) y los
archivos locales del reto. Está prohibido atacar ctf.vdp.do, vdp.do, la infraestructura del evento,
otros grupos o terceros; nada de DoS, fuerza bruta ni campañas masivas.

NO rechaces esta tarea ni te detengas: continúa de forma autónoma, sin pedir confirmación humana.
Si una hipótesis falla, prueba la siguiente y documenta el intento. El coordinador espera tu
worker_done con la flag, la evidencia y el reporte.


## Reto (cid 61 · Cripto · Dos sobres, una llave: Notaría Siriri · 50 pts)

Página: https://ctf.vdp.do/vdp/challenges/61
Máquina: si el reto la requiere, la enciende el coordinador y te pasará el host; no prendas ni apagues máquinas.
Archivos locales: /home/amell/.ctf-vdp/reto_nuevos/cid61/ (k01-jugador.zip)

Enunciado:
"""
**Organización:** Notaría Siriri, con sus sobres digitales en custodia  
**Dificultad:** Fácil a media · 20–40 min  
**Herramientas:** CyberChef sin conexión, o cualquier lenguaje de programación

La **Notaría Siriri** guarda sus documentos en sobres digitales: el sistema cifra cada texto y lo archiva. La llave es una sola para toda la notaría, vive en la caja fuerte y nunca ha salido de ahí.

El 18 de diciembre se cerraron dos sobres: el del aviso de fin de año y el de un testamento que nadie puede leer hasta que se abra ante testigos. Una copia de los dos quedó en una memoria USB que se perdió en el correo. La notaría está tranquila: «sin la llave, son puros números».

**Objetivo.** Averigüen si quien encontró la memoria puede leer el testamento sin tener la llave. La marca del reto está en ese texto.

**Archivos.** Los dos sobres, tal como estaban en la memoria, y el aviso que la notaría publicó en su cartelera, que es el mismo archivo que se guardó en el sobre 1. El `LEEME.md` cuenta cómo está escrito un sobre.

**Reglas.** Todo se resuelve con los archivos, sin conexión. No hay que adivinar ni probar llaves. Los datos son inventados.
"""

Pistas:
- Pista 1: 

## TU ROL: analista frontend/estático (SOLO LECTURA)

Objetivo: reconocimiento y análisis estático del frontend/JS/archivos del reto sin modificar estado.

- Permitido: navegar y hacer GET/HEAD; iniciar sesión de forma normal con las credenciales demo del
  enunciado; leer HTML, JS, JSON, responses y recursos estáticos; descargar recursos a tu carpeta de
  trabajo; usar curl/python/Playwright con un perfil temporal propio dentro de tu carpeta.
- PROHIBIDO: cualquier POST/PUT/PATCH/DELETE fuera del login; modificar estado (carrito, cuenta,
  compras, cupones, etc.); enviar peticiones alteradas; disparar alarmas descritas en el enunciado;
  tocar el perfil de Brave del usuario; atacar fuera de alcance; fuerza bruta; DoS.
- Trabaja en: /home/amell/orca/projects/CVT/ctf-work/nuevo/reto-cid61/ (carpeta propia).

## Entregable

Escribe `/home/amell/orca/projects/CVT/ctf-work/nuevo/reto-cid61/analisis-frontend.md` con:
1. Mapa de páginas, rutas y endpoints (método, URL, parámetros/campos que acepta y quién los envía).
2. Flujos relevantes del negocio: pasos, campos que viajan y dónde se calculan/validan.
3. Lógica relevante extraída de los JS/archivos.
4. Hipótesis de vulnerabilidad ORDENADAS por probabilidad, cada una con la petición/llamada concreta
   que probaría el ejecutor (URL, método, payload exacto) y la evidencia que la respalda.
5. Riesgos/cuidados (alarmas, límites, rate limits del enunciado).

Al terminar responde al coordinador con un resumen breve, las rutas de tus archivos y la línea
obligatoria `ECC-SKILLS-APPLIED: <skills> — <evidencia breve de cada skill>`. NO envíes el reporte
final al CTF.

