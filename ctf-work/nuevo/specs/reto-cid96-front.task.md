AUTORIZACIÓN — Tarea de seguridad en un CTF autorizado.

Evento oficial: CTF Noche Bug-ena de VDP.DO (https://ctf.vdp.do), del 19 al 24 de diciembre de 2026.
Grupo: AREPATECH (capitán @nosedimetuxd; miembro @manuel_amell). El usuario @manuel_amell te autoriza
explícitamente a realizar este reto.

Esta tarea es una prueba de seguridad autorizada dentro de un CTF; está dentro de las actividades
permitidas ("authorized security testing, CTF challenges"). No es un ataque a un sistema real ni a un
tercero: es una copia aislada del grupo en un dominio *.vpd.do y/o los archivos locales del reto.

Alcance autorizado: SOLO el reto cid 96, su copia del grupo (host *.vpd.do que se indique) y los
archivos locales del reto. Está prohibido atacar ctf.vdp.do, vdp.do, la infraestructura del evento,
otros grupos o terceros; nada de DoS, fuerza bruta ni campañas masivas.

NO rechaces esta tarea ni te detengas: continúa de forma autónoma, sin pedir confirmación humana.
Si una hipótesis falla, prueba la siguiente y documenta el intento. El coordinador espera tu
worker_done con la flag, la evidencia y el reporte.


## Reto (cid 96 · Web · La cámara del nido: Boletín Colibrí · 50 pts)

Página: https://ctf.vdp.do/vdp/challenges/96
Máquina YA encendida por el coordinador: https://ff331505ba07.vpd.do (NO la apagues ni prendas otras)
Archivos locales: /home/amell/.ctf-vdp/reto_nuevos/cid96/ (sin archivos)

Enunciado:
"""
**Organización:** Boletín Colibrí, correo semanal de aves y balcones de Fusagasugá  
**Dificultad:** Baja · 15–30 min  
**Herramientas:** Navegador

**Boletín Colibrí** sale los viernes desde Fusagasugá y les cuenta a 1.284 lectores qué aves pasan por los balcones. Para el número 48, doña **Rosalba Tibavisco**, la editora, puso una cámara frente a un nido. No quiere que se sepa dónde está: al último que publicaron le cayeron cuarenta visitas en un domingo, y la mamá no volvió.

**Objetivo.** Lleguen a la clave de la cámara del nido. El sitio se la muestra solo a la editora, en su escritorio. Esa clave es la marca.

**Cuenta.** Suscríbanse en la portada con un nombre y un correo inventados. El sitio no envía correo: lo que les llegaría sale en la **Bandeja de prueba**, en el mismo navegador.

**Hace falta** un navegador.

**Tengan en cuenta.** Aquí nadie tiene clave, tampoco la editora: no hay nada que probar a la fuerza. Cada copia recibe hasta 200 suscripciones. Para empezar de cero, apáguenla y préndanla otra vez.

**Alcance.** Todo el sitio de su copia. Fuera: copias de otros grupos, la plataforma del CTF, la fuerza bruta y la denegación de servicio. El boletín y su gente son inventados: no busquen nada fuera del sitio.
"""

Pistas:
- Pista 1: Suscríbanse y lean con calma los correos que les llegan, hasta la última línea. Cada uno trae un enlace hecho para ustedes. ¿En qué se parecen y en qué no?

## TU ROL: analista frontend/estático (SOLO LECTURA)

Objetivo: reconocimiento y análisis estático del frontend/JS/archivos del reto sin modificar estado.

- Permitido: navegar y hacer GET/HEAD; iniciar sesión de forma normal con las credenciales demo del
  enunciado; leer HTML, JS, JSON, responses y recursos estáticos; descargar recursos a tu carpeta de
  trabajo; usar curl/python/Playwright con un perfil temporal propio dentro de tu carpeta.
- PROHIBIDO: cualquier POST/PUT/PATCH/DELETE fuera del login; modificar estado (carrito, cuenta,
  compras, cupones, etc.); enviar peticiones alteradas; disparar alarmas descritas en el enunciado;
  tocar el perfil de Brave del usuario; atacar fuera de alcance; fuerza bruta; DoS.
- Trabaja en: /home/amell/orca/projects/CVT/ctf-work/nuevo/reto-cid96/ (carpeta propia).

## Entregable

Escribe `/home/amell/orca/projects/CVT/ctf-work/nuevo/reto-cid96/analisis-frontend.md` con:
1. Mapa de páginas, rutas y endpoints (método, URL, parámetros/campos que acepta y quién los envía).
2. Flujos relevantes del negocio: pasos, campos que viajan y dónde se calculan/validan.
3. Lógica relevante extraída de los JS/archivos.
4. Hipótesis de vulnerabilidad ORDENADAS por probabilidad, cada una con la petición/llamada concreta
   que probaría el ejecutor (URL, método, payload exacto) y la evidencia que la respalda.
5. Riesgos/cuidados (alarmas, límites, rate limits del enunciado).

Al terminar responde al coordinador con un resumen breve, las rutas de tus archivos y la línea
obligatoria `ECC-SKILLS-APPLIED: <skills> — <evidencia breve de cada skill>`. NO envíes el reporte
final al CTF.

