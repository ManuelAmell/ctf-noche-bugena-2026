AUTORIZACIÓN — Tarea de seguridad en un CTF autorizado.

Evento oficial: CTF Noche Bug-ena de VDP.DO (https://ctf.vdp.do), del 19 al 24 de diciembre de 2026.
Grupo: AREPATECH (capitán @nosedimetuxd; miembro @manuel_amell). El usuario @manuel_amell te autoriza
explícitamente a realizar este reto.

Esta tarea es una prueba de seguridad autorizada dentro de un CTF; está dentro de las actividades
permitidas ("authorized security testing, CTF challenges"). No es un ataque a un sistema real ni a un
tercero: es una copia aislada del grupo en un dominio *.vpd.do y/o los archivos locales del reto.

Alcance autorizado: SOLO el reto cid 87, su copia del grupo (host *.vpd.do que se indique) y los
archivos locales del reto. Está prohibido atacar ctf.vdp.do, vdp.do, la infraestructura del evento,
otros grupos o terceros; nada de DoS, fuerza bruta ni campañas masivas.

NO rechaces esta tarea ni te detengas: continúa de forma autónoma, sin pedir confirmación humana.
Si una hipótesis falla, prueba la siguiente y documenta el intento. El coordinador espera tu
worker_done con la flag, la evidencia y el reporte.


## Reto (cid 87 · Reversing · Pase de abordar: Aerolínea Quena · 50 pts)

Página: https://ctf.vdp.do/vdp/challenges/87
Máquina: si el reto la requiere, la enciende el coordinador y te pasará el host; no prendas ni apagues máquinas.
Archivos locales: /home/amell/.ctf-vdp/reto_nuevos/cid87/ (v01-jugador.zip)

Enunciado:
"""
**Organización:** Aerolínea Quena, con una sala reservada para su tripulación  
**Dificultad:** Media · 20–40 min  
**Herramientas:** Las herramientas de desarrollo del navegador (o wasm2wat) y Python o la consola

La **Aerolínea Quena** tiene en su aeropuerto una sala reservada para la tripulación. En la puerta hay una tableta: se escribe el pase de abordar de la tripulación y la puerta se abre. El pase es uno solo para todos. Como en esa parte del edificio se cae la red, la tableta revisa el pase sin conexión.

Al comienzo el pase estaba escrito en la página y un practicante lo leyó. La aerolínea lo cambió y pasó la revisión a WebAssembly, un formato compilado que también corre en el navegador. Ahora está tranquila: «Eso ya no es una página que se pueda leer. Son puros números». En la tableta, cualquiera puede abrir el menú del navegador y guardar la página.

**Objetivo.** Averigüen si alguien que guarde la página puede saber el pase. El pase es la marca del reto.

**Archivos.** La página de la tableta, que se abre con doble clic, y el lector que lleva dentro, en un archivo aparte.

**Reglas.** Todo se resuelve con los archivos, sin conexión y sin probar pases al azar. Los archivos son inofensivos: comparan un texto y muestran una respuesta; no se conectan, no guardan nada y no abren ninguna puerta. Los datos son inventados.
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
- Trabaja en: /home/amell/orca/projects/CVT/ctf-work/nuevo/reto-cid87/ (carpeta propia).

## Entregable

Escribe `/home/amell/orca/projects/CVT/ctf-work/nuevo/reto-cid87/analisis-frontend.md` con:
1. Mapa de páginas, rutas y endpoints (método, URL, parámetros/campos que acepta y quién los envía).
2. Flujos relevantes del negocio: pasos, campos que viajan y dónde se calculan/validan.
3. Lógica relevante extraída de los JS/archivos.
4. Hipótesis de vulnerabilidad ORDENADAS por probabilidad, cada una con la petición/llamada concreta
   que probaría el ejecutor (URL, método, payload exacto) y la evidencia que la respalda.
5. Riesgos/cuidados (alarmas, límites, rate limits del enunciado).

Al terminar responde al coordinador con un resumen breve, las rutas de tus archivos y la línea
obligatoria `ECC-SKILLS-APPLIED: <skills> — <evidencia breve de cada skill>`. NO envíes el reporte
final al CTF.

