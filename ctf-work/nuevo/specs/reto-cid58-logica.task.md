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

## TU ROL: analista de lógica/reglas (SIN MUTAR ESTADO)

Objetivo: entender las reglas de Red Andén y el flujo de vinculación de teléfono, y diseñar el plan
exacto para que el ejecutor rompa una regla de la red; SIN iniciar vinculación, sin emparejar teléfono
ni alterar estado.

- Permitido: iniciar sesión normal con la cuenta demo; navegar y GET/HEAD; leer páginas, reglamento,
  estaciones/bicicletas, estados de vinculación y respuestas HTML/JSON; leer JS si te ayuda; usar
  perfiles temporales propios dentro de tu carpeta.
- PROHIBIDO: enviar formularios/acciones que cambien estado (iniciar/emparejar/confirmar vinculación),
  tocar el perfil de Brave del usuario, atacar fuera de alcance, fuerza bruta, DoS.
- Trabaja en: /home/amell/orca/projects/CVT/ctf-work/nuevo/reto-cid58/ (carpeta propia).

## Entregable

Escribe `/home/amell/orca/projects/CVT/ctf-work/nuevo/reto-cid58/analisis-logica.md` con:
1. Reglas visibles de Red Andén (estaciones, bicicletas, límites, vinculación teléfono↔cuenta, qué
   significa "romper una regla de la red").
2. Contrato del flujo de vinculación: pasos, endpoints/métodos/campos/sesión/CSRF, qué viaja entre
   /vincular y /telefono, cómo se genera/valida la seña, estados y errores ("equivocarse de mosaico
   solo devuelve una seña").
3. Hipótesis para romper una regla de la red al vincular (por ejemplo: vincular el teléfono a otra
   cuenta/sin consentimiento, reutilizar señas, emparejar dos teléfonos, saltarse la confirmación,
   confusión de sesión/dispositivo, límites de cuentas...), ordenadas por probabilidad; para cada una,
   petición/acción exacta sugerida al ejecutor y la respuesta/estado que mostraría la marca.
4. Plan y contingencias (si la copia queda rara, pedir reset al coordinador).

Al terminar responde al coordinador con resumen breve, rutas y la línea obligatoria
`ECC-SKILLS-APPLIED: <skills> — <evidencia breve de cada skill>`. NO envíes el reporte final al CTF.
