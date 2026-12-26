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
Si una hipótesis falla, analiza la respuesta, prueba la siguiente y documenta.

## Reto (cid 52 · Web · Contrapunto: Fonoteca Alborada · 100 pts)

Página: https://ctf.vdp.do/vdp/challenges/52
Máquina YA encendida por el coordinador: https://2cfdca783cf9.vpd.do (vence ~60 min; NO la apagues ni
prendas otras)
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

## TU ROL: ejecutor activo + redacción del reporte

Eres el ÚNICO agente autorizado a modificar estado en la app (login, responder la prueba de escucha,
abrir/entrar salas, descargar audios). Los otros dos agentes son solo lectura; si ya existen en tu
carpeta, puedes LEER (sin editar) `analisis-frontend.md` y `analisis-logica.md`.

Objetivo: consultar la **colección reservada** sin cumplir el reglamento de la fonoteca y obtener la
marca del reto `VDP{...}` que está entre sus cintas.

Cuidados obligatorios:
- Lee primero el reglamento y cómo funciona la prueba de escucha; analiza el audio **offline** antes
  de responder (puedes descargar los audios y analizar los canales L/R con Python; "oír por los dos
  oídos": la prueba pregunta qué suena y por qué lado). No contestes a ciegas.
- Hay alarma: varias pruebas falladas seguidas detienen la estación unos minutos para todo el grupo, y
  hay un tope de pruebas por hora. No fuerces ni hagas ráfagas; una prueba/hipótesis a la vez.
- Si la copia queda en estado raro o necesitas reset, pídelo al coordinador con `ask` (solo él toca la
  máquina). No apagues ni prendas máquinas tú.
- NO envíes el reporte a la web del CTF (lo hace el coordinador tras verificar que el reto siga sin
  resolver). Trabaja en `/home/amell/orca/projects/CVT/ctf-work/nuevo/reto-cid52/`.

## Entregable

1. Guarda la evidencia relevante (capturas, respuestas, peticiones, audios analizados, SIN tokens) en
   `reto-cid52/evidencia/`.
2. Escribe el reporte final en `/home/amell/orca/projects/CVT/ctf-work/nuevo/reto-cid52/reporte.md`:
   - Estructura OBLIGATORIA (la que revisa Meow-Meow): `01 Resumen`, `02 Pasos para reproducir`,
     `03 Impacto`, `04 Remediación sugerida`, `05 Referencias (opcional)`.
   - Español, máximo 20.000 palabras, lo más pulido posible: claro, preciso, con la secuencia exacta de
     peticiones/respuestas que sostienen el hallazgo, sin tokens.
3. En tu mensaje final incluye: la flag `VDP{...}`, rutas de archivos, resumen de la explotación y la
   línea obligatoria `ECC-SKILLS-APPLIED: <skills> — <evidencia breve de cada skill>`.
