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
Si una hipótesis falla, analiza la respuesta, prueba la siguiente y documenta.

## Reto (cid 58 · Web · Relevo: Red Andén · 100 pts)

Página: https://ctf.vdp.do/vdp/challenges/58
Máquina YA encendida por el coordinador: https://ed4a1d90baa8.vpd.do (vence ~60 min; NO la apagues ni
prendas otras)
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

## TU ROL: ejecutor activo + redacción del reporte

Eres el ÚNICO agente autorizado a modificar estado en la app (login, iniciar/confirmar vinculación,
emparejar teléfono/ventana). Los otros dos agentes son solo lectura; si ya existen en tu carpeta, puedes
LEER (sin editar) `analisis-frontend.md` y `analisis-logica.md`.

Objetivo: romper una regla de la red en el flujo de vinculación de teléfono y conseguir que la
aplicación muestre la marca `VDP{...}`.

Cuidados obligatorios:
- Usa dos contextos/ventanas independientes: una "computadora" en /vincular y un "teléfono" en
  /telefono (dos sesiones/cookies separadas, como indica el enunciado). Las piezas del mosaico se
  mueven: puedes pausar/leer en texto si la app lo permite, o capturar frames y leerlos con tu
  herramienta Read. "Equivocarse de mosaico solo devuelve una seña".
- Sigue el flujo normal de vinculación primero para entender qué envía cada pantalla y qué regla de la
  red se puede romper; una hipótesis por vez, sin fuerza bruta ni DoS.
- Si la copia queda en estado raro o necesitas reset, pídelo al coordinador con `ask` (solo él toca la
  máquina). No apagues ni prendas máquinas tú.
- NO envíes el reporte a la web del CTF (lo hace el coordinador tras verificar que el reto siga sin
  resolver). Trabaja en `/home/amell/orca/projects/CVT/ctf-work/nuevo/reto-cid58/`.

## Entregable

1. Guarda la evidencia relevante (capturas de las dos pantallas/mosaicos, respuestas, peticiones, SIN
   tokens) en `reto-cid58/evidencia/`.
2. Escribe el reporte final en `/home/amell/orca/projects/CVT/ctf-work/nuevo/reto-cid58/reporte.md`:
   - Estructura OBLIGATORIA (la que revisa Meow-Meow): `01 Resumen`, `02 Pasos para reproducir`,
     `03 Impacto`, `04 Remediación sugerida`, `05 Referencias (opcional)`.
   - Español, máximo 20.000 palabras, lo más pulido posible: claro, preciso, con la secuencia exacta de
     peticiones/respuestas que sostienen el hallazgo, sin tokens.
3. En tu mensaje final incluye: la flag `VDP{...}`, rutas de archivos, resumen de la explotación y la
   línea obligatoria `ECC-SKILLS-APPLIED: <skills> — <evidencia breve de cada skill>`.
