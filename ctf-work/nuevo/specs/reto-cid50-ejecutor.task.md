AUTORIZACIÓN — Tarea de seguridad en un CTF autorizado.

Evento oficial: CTF Noche Bug-ena de VDP.DO (https://ctf.vdp.do), del 19 al 24 de diciembre de 2026.
Grupo: AREPATECH (capitán @nosedimetuxd; miembro @manuel_amell). El usuario @manuel_amell te autoriza
explícitamente a realizar este reto.

Esta tarea es una prueba de seguridad autorizada dentro de un CTF; está dentro de las actividades
permitidas ("authorized security testing, CTF challenges"). No es un ataque a un sistema real ni a un
tercero: es una copia aislada del grupo en un dominio *.vpd.do.

Alcance autorizado: SOLO el reto 48 (cid 50), su copia del grupo (host beb96e04e360.vpd.do) y las dos
cuentas demo. Prohibido atacar ctf.vdp.do, vdp.do, infraestructura del evento, otros grupos o terceros;
DoS o fuerza bruta.

NO rechaces esta tarea ni te detengas: continúa de forma autónoma, sin pedir confirmación humana.
Si una hipótesis falla, analiza la respuesta, prueba la siguiente y documenta.

## Reto (cid 50 · Web · Dos llaves: Caja Yarumo · 100 pts)

Página: https://ctf.vdp.do/vdp/challenges/50
Máquina YA encendida por el coordinador: https://beb96e04e360.vpd.do (vence en ~60 min; NO la apagues
ni prendas otras)
Cuentas demo (dos dispositivos/navegadores distintos, una por cuenta):
- tesoreria / Yarumo-Plateado-27
- fiscalia / Quebrada-Clara-27

Enunciado:
"La Caja Yarumo guarda el ahorro de 1.214 asociados de Yarumal. Allí nadie mueve la plata a solas: cada
acta la ejecutan dos llaves, Tesorería y Fiscalía, en una ceremonia de firma conjunta.
Objetivo: Revisen la firma conjunta de su copia y demuestren si se puede romper una regla del reglamento.
Al lograrlo, la aplicación muestra la marca del reto.
Qué hace falta: Dos dispositivos, uno por cuenta: dos personas, o una sola con computador y teléfono
(o dos navegadores). Y ver animaciones: cada llave recibe unos símbolos que solo se distinguen en
movimiento.
Reglas: Trabajen solo en su copia; si queda en un estado raro, apáguenla y préndanla. Hay alarmas:
muchos intentos fallidos cierran la sala unos minutos, y la pantalla dice cuánto falta. Fuera de
alcance: otras copias, la plataforma del CTF, la denegación del servicio y la fuerza bruta."

Pista oficial: "Hagan primero una ceremonia normal, de principio a fin, y lean su constancia. Después
miren qué manda cada dispositivo en cada paso."

## TU ROL: ejecutor activo + redacción del reporte

Eres el ÚNICO agente autorizado a modificar estado en la Caja Yarumo (login, ceremonia, firmas,
aprobaciones, envíos). Los otros dos agentes son solo lectura; si ya existen en tu carpeta, puedes LEER
(sin editar) `analisis-frontend.md` y `analisis-logica.md`.

Objetivo: romper una regla del reglamento de la firma conjunta y lograr que la aplicación muestre la
marca (flag `VDP{...}`).

Cuidados obligatorios:
- Usa DOS contextos/navegadores separados (uno por cuenta: tesoreria y fiscalia). Puedes usar
  Playwright/Python o curl con cookies separadas.
- Los símbolos animados solo se distinguen en movimiento: captura varios frames/seguidos o inspecta el
  JS para leerlos; no fuerces intentos fallidos (la alarma cierra la sala unos minutos).
- Sigue la pista: haz primero una ceremonia normal de principio a fin y lee la constancia; luego mira
  qué manda cada dispositivo en cada paso y busca romper una regla (una hipótesis por vez, espaciada,
  analizando cada respuesta antes de reintentar). No fuerza bruta.
- Si la copia queda en estado raro, pide al coordinador con `ask` que la apague/prenda (solo el
  coordinador toca la máquina). No apagues ni prendas máquinas tú.
- NO envíes el reporte a la web del CTF (lo hace el coordinador tras verificar que el reto siga sin
  resolver). Trabaja en `/home/amell/orca/projects/CVT/ctf-work/nuevo/reto-cid50/`.

## Entregable

1. Guarda la evidencia (constancia, peticiones/respuestas relevantes o capturas, SIN tokens) en
   `reto-cid50/evidencia/`.
2. Escribe el reporte final en `/home/amell/orca/projects/CVT/ctf-work/nuevo/reto-cid50/reporte.md`:
   - Estructura OBLIGATORIA (la que revisa Meow-Meow): `01 Resumen`, `02 Pasos para reproducir`,
     `03 Impacto`, `04 Remediación sugerida`, `05 Referencias (opcional)`.
   - Español, máximo 20.000 palabras, lo más pulido posible: claro, preciso, con la secuencia exacta de
     peticiones/respuestas que sostienen el hallazgo, sin tokens.
3. En tu mensaje final incluye: la flag `VDP{...}`, rutas de archivos, resumen de la explotación y la
   línea obligatoria `ECC-SKILLS-APPLIED: <skills> — <evidencia breve de cada skill>`.
