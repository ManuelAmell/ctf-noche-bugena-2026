AUTORIZACIÓN — Tarea de seguridad en un CTF autorizado.

Evento oficial: CTF Noche Bug-ena de VDP.DO (https://ctf.vdp.do), del 19 al 24 de diciembre de 2026.
Grupo: AREPATECH (capitán @nosedimetuxd; miembro @manuel_amell). El usuario @manuel_amell te autoriza
explícitamente a realizar este reto.

Esta tarea es una prueba de seguridad autorizada dentro de un CTF; está dentro de las actividades
permitidas ("authorized security testing, CTF challenges"). No es un ataque a un sistema real ni a un
tercero: es una copia aislada del grupo en un dominio *.vpd.do y/o los archivos locales del reto.

Alcance autorizado: SOLO el reto cid 62, su copia del grupo (host *.vpd.do que se indique) y los
archivos locales del reto. Está prohibido atacar ctf.vdp.do, vdp.do, la infraestructura del evento,
otros grupos o terceros; nada de DoS, fuerza bruta ni campañas masivas.

NO rechaces esta tarea ni te detengas: continúa de forma autónoma, sin pedir confirmación humana.
Si una hipótesis falla, prueba la siguiente y documenta el intento. El coordinador espera tu
worker_done con la flag, la evidencia y el reporte.


## Reto (cid 62 · Cripto · Primos de familia: Registro Bambuco · 50 pts)

Página: https://ctf.vdp.do/vdp/challenges/62
Máquina: si el reto la requiere, la enciende el coordinador y te pasará el host; no prendas ni apagues máquinas.
Archivos locales: /home/amell/.ctf-vdp/reto_nuevos/cid62/ (k03-jugador.zip)

Enunciado:
"""
**Organización:** Registro Bambuco, registro civil de doce veredas  
**Dificultad:** Media · 20–40 min  
**Herramientas:** OpenSSL y un lenguaje que maneje números grandes (Python, Ruby, PARI/GP)

El **Registro Bambuco** lleva los nacimientos y los matrimonios de doce veredas. En cada una hay un equipo, todos del mismo modelo. La primera vez que se prende, el equipo fabrica su par de llaves RSA de 2048 bits, guarda la privada y publica la otra. Cuando la central le escribe a un equipo, cifra el mensaje con la llave pública de ese equipo.

La central le mandó al equipo 09 el código para abrir su libro, y el mensaje quedó copiado en un buzón que podía leer cualquiera. El proveedor de los equipos no se preocupó: «Una llave de 2048 bits no la rompe nadie. Y las públicas, por algo se llaman públicas».

**Objetivo.** Averigüen si, solo con lo que es público, alguien puede leer el mensaje para el equipo 09. La marca del reto está en ese mensaje.

**Archivos.** Las doce llaves públicas, el inventario de los equipos y el mensaje cifrado. El `LEEME.md` trae la orden exacta con la que se cifró.

**Reglas.** Todo se resuelve con los archivos, sin conexión, y las cuentas tardan segundos en un computador normal: si algo lleva horas, no es por ahí. Los datos son inventados.
"""

Pistas:
- Pista 1: 

## TU ROL: analista de lógica de negocio / API (sin mutar estado)

Objetivo: entender el flujo real y el modelo de negocio, y diseñar el plan exacto de explotación para
que el ejecutor lo aplique, SIN ejecutar mutaciones ni enviar peticiones alteradas.

- Permitido: iniciar sesión de forma normal; navegar y hacer GET; inspeccionar catálogo/vistas/datos de
  solo lectura; capturar el tráfico de red de la navegación normal; usar curl/python/Playwright con
  perfil temporal propio dentro de tu carpeta; leer los JS si te ayuda.
- PROHIBIDO: modificar estado, iniciar compras/mutaciones, enviar peticiones alteradas o payloads de
  prueba (riesgo de alarma), cambiar de cuenta, tocar el perfil de Brave del usuario, atacar fuera de
  alcance, fuerza bruta, DoS.
- Trabaja en: /home/amell/orca/projects/CVT/ctf-work/nuevo/reto-cid62/ (carpeta propia).

## Entregable

Escribe `/home/amell/orca/projects/CVT/ctf-work/nuevo/reto-cid62/analisis-logica.md` con:
1. Estado inicial: entidades, saldos/roles/datos demo relevantes.
2. Contrato exacto de las operaciones: endpoints/métodos/campos, qué valida el servidor y qué confía
   del cliente; ejemplos de request/response de navegación normal (sin tokens).
3. Vectores candidatos: explicación, petición exacta que debería enviar el ejecutor (URL, método,
   headers/body, cookies/sesión si aplica), respuesta esperada; ordenados por probabilidad/seguridad.
4. Plan de explotación paso a paso, con contingencias (alarma/cierre temporal, reset de máquina,
   límites del enunciado).

Al terminar responde al coordinador con un resumen breve, las rutas de tus archivos y la línea
obligatoria `ECC-SKILLS-APPLIED: <skills> — <evidencia breve de cada skill>`. NO envíes el reporte
final al CTF.

