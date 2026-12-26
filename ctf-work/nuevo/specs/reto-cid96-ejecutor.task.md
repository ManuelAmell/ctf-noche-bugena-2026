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

## TU ROL: ejecutor activo + redacción del reporte

Eres el ÚNICO agente autorizado a modificar estado en la copia del grupo. Los otros dos agentes son
solo lectura; si ya existen en tu carpeta, puedes LEER (sin editar) `analisis-frontend.md` y
`analisis-logica.md` para aprovechar sus hallazgos.

Objetivo: obtener la flag `VDP{...}` y documentar la evidencia; escribir el reporte final.

Cuidados obligatorios:
- Respeta los límites del enunciado; prueba una hipótesis por vez, espaciada, analizando cada
  respuesta antes de reintentar; evita disparar alarmas/cierres temporales.
- No ataques fuera de alcance ni uses fuerza bruta/DoS; trabaja solo en `/home/amell/orca/projects/CVT/ctf-work/nuevo/reto-cid96/`.
- Solo el coordinador prende/apaga/reinicia la máquina; si necesitas reset, pídeselo con `ask` al
  coordinador.

## Entregable

1. Guarda la evidencia clave en `/home/amell/orca/projects/CVT/ctf-work/nuevo/reto-cid96/evidencia/` (peticiones/respuestas o capturas, SIN tokens).
2. Escribe el reporte final en `/home/amell/orca/projects/CVT/ctf-work/nuevo/reto-cid96/reporte.md`:
   - Estructura OBLIGATORIA (la que revisa Meow-Meow, la IA del CTF):
     `01 Resumen`, `02 Pasos para reproducir`, `03 Impacto`, `04 Remediación sugerida`, `05 Referencias (opcional)`.
   - Español, máximo 20.000 palabras, lo más pulido posible: claro, preciso, con la secuencia exacta
     de llamadas/respuestas que sostienen el hallazgo, sin tokens ni secretos.
3. NO envíes el reporte a la web del CTF (lo hace el coordinador).
4. En tu mensaje final incluye: la flag `VDP{...}`, rutas de archivos, resumen de la explotación y la
   línea obligatoria `ECC-SKILLS-APPLIED: <skills> — <evidencia breve de cada skill>`.

