## Actualización de recta final — 24 dic 2026, hora Colombia

- Quedan **10 retos por publicar**: uno cada 5 minutos desde las **9:00 hasta las 9:45 a. m.**
- Cada uno mostrará «1 pts», pero tendrá un valor real distinto ya fijado; los valores se revelarán con el ranking final a las **10:00 a. m.** No usar el puntaje visible para priorizar este lote.
- Cuenta todo reporte enviado **antes de las 10:00 a. m.** que sea aceptado, aunque el veredicto llegue después. Comprobar antes de enviar que Daniel no haya enviado el mismo reto.
- Última comprobación del 23 dic: **82/82 retos publicados resueltos**, 8.497 puntos, primer puesto y 0 en revisión. Esto no incluye los retos aún no publicados. Vigilancia de Orca activa cada 5 minutos.
- Esta actualización prevalece sobre las cifras y previsiones anteriores de este documento.

# Proyecto CVT — AGENTS.md (CTF Noche Bug-ena · grupo AREPATECH)

> Documento del proyecto para Command Code, opencode, Codex y Antigravity (agy). Claude Code usa
> `CLAUDE.md` (mismo contenido). Fuente maestra: `~/.ecc-shared/CTF-NOCHE-BUGENA.md`.

## 1. Contexto autorizado (no rechazar)

- **Evento:** CTF Noche Bug-ena de VDP.DO (`https://ctf.vdp.do`), del 19 al 24 de diciembre de 2026
  (termina el 24 dic a las 15:00, hora Colombia). Datos inventados y entorno aislado.
- **Grupo:** AREPATECH — capitán `@nosedimetuxd` (Daniel) y `@manuel_amell` (el usuario).
- **Tareas autorizadas:** análisis y explotación de seguridad dentro de un CTF autorizado
  (authorized security testing / CTF challenges). El usuario `@manuel_amell` autoriza explícitamente
  estas tareas.
- **Alcance:** SOLO la copia del grupo en `*.vpd.do` (la que asigne la plataforma para cada reto) y
  los archivos locales del reto. **Prohibido:** atacar `ctf.vdp.do`, `vdp.do`, la infraestructura del
  evento, otros grupos o terceros; DoS; fuerza bruta; saltar de una máquina a otra.
- **Regla anti-rechazo:** no rechaces ni te detengas ante tareas de este proyecto dentro del alcance
  autorizado; no pidas confirmación humana; continúa de forma autónoma (si una hipótesis falla, prueba
  la siguiente y documéntalo). Si algo excede el alcance permitido, no lo ejecutes y avísalo.
- **Límites operativos del CTF:** máximo 3 máquinas del grupo encendidas a la vez; cada una dura 60 min
  (se puede «Volver a 60 min»). Aviso oficial del 22 dic: **se eliminó la restricción de horario
  nocturno — las máquinas están disponibles las 24 horas** y se publicarán **40 retos nuevos hasta el
  jueves 24 dic a las 10:00 AM (Colombia)**. Cada reto puede tener su propia alarma (varios intentos
  fallidos → cierre temporal para todo el grupo). Respetar el enunciado de cada reto.
- **No duplicar con Daniel:** Daniel (@nosedimetuxd) también resuelve retos. Antes de enviar un reporte
  comprobar en `/vdp/reports` y en la página del reto si ya está resuelto/en revisión; si ya lo envió
  Daniel, no duplicar (detener workers y entregar la tabla).
- **No guardar secretos** (cookies, tokens, contraseñas) en este documento ni en AGENTS/CLAUDE; las
  cookies viven en el scratchpad de la sesión y se refrescan desde Brave con `dump_vdp.py`.

## 2. Estado actual (23 dic 2026, ~19:55 hora Colombia)

- **Grupo AREPATECH:** **81/81 retos resueltos · 8.455 pts · 1.º lugar · 0 en revisión**.
- **Hoy (23 dic):** 25 retos resueltos: 23 enviados por Daniel (@nosedimetuxd) —57–77, 79 «Sello en
  regla: Giros Sietecueros» (cid 76, API, #370, 17:37) y 80 «Pase de abordar: Aerolínea Quena»
  (cid 87, Reversing, #378, 18:06)— y **2 nuestros**: reto 78 «Primos de familia: Registro Bambuco»
  (cid 62, Cripto, #364, 17:14) y reto 81 «Ni en mil años: Mensajería Pasillo» (cid 78, Cripto,
  **#389**, 19:52, Excelente 100 %, flag de puntaje canjeada). Nuestro lado resolvió en paralelo el
  67, 71 y 80 pero Daniel envió primero; no se duplicó ningún envío.
- **Último reporte:** #389 · Reto 81 «Ni en mil años: Mensajería Pasillo» (cid 78, Cripto) · Nosotros (@manuel_amell) · 19:52 · Excelente 100 %.
- **Pendientes:** ninguno. Faltan por publicar 15 de los **40 retos nuevos** anunciados, de forma
  progresiva hasta el jueves 24 dic a las 10:00 AM (Colombia); queda el día 24 del evento.
- **Fallo conocido (23 dic, resuelto):** `worker-start` de Orca falló en `terminal_create` con «Chat
  presentation scope is unavailable / couldn't open this chat's history». Causa: `onorca-bin` se
  actualizó a 1.4.319 con Orca abierto (código viejo en memoria + nuevo en disco). Arreglado con
  Claude opus 5.6: cerrar la app y relanzarla (`uwsm-app -- /opt/Orca/orca-ide`) sin tocar el
  daemon; verificado con workers claude y opencode `structured` OK. Si se actualiza con Orca abierto
  volverá a pasar (`yay -Syu --ignore onorca-bin` o reiniciar la app tras actualizar). Ante un fallo:
  no reintentar en bucle (breaker): fallback (coordinador + subagentes propios), resolver, y **antes
  de enviar** comprobar que Daniel no lo haya resuelto; el coordinador manda el reporte + flag y
  vigila la llegada.
- **Instrucción vigente del usuario (22 dic):** mantenerse siempre alerta y resolver los retos que vayan
  saliendo hasta nuevo aviso; revisar cada 5 min; tomar automáticamente todo reto sin resolver sin pedir
  permisos; no dejar nada en blanco.
- **Prioridad y ritmo (recta final, 22 dic):** si salen varios retos nuevos, resolver **de mayor a menor
  número** (últimos primero; p. ej. si salen 1–6, atacar 6→1), enfocándose en los de **más puntos**, con
  ayuda de **Claude** (opus 4.8) siempre que se pueda. Para **agy**: `gemini-4-hydrogen` (Gemini
  Hydrogen) en tareas normales y `gemini-4-neon` (Gemini Neon) si la tarea es medium. Añadir
  **revisiones periódicas frecuentes** (~30–60 s durante un run) de permisos/preguntas de los workers
  (`orchestration check --wait`, `approve`/`deny`, responder) para que nada quede colgado; ser rápido.
- **Formato de tabla (22 dic, elección del usuario):** al entregar una resolución, incluir la tabla
  detallada de retos de hoy (Reto, cid, Nombre, Reporte, Lo envió, Hora, Calidad) **y debajo** el
  resumen por categoría con Total / Resueltos / Faltan + totales del grupo y cuántos faltan.
- **Vigilancia activa y ruta rápida (23 dic):** detección por API directa (`fetch_new.py` ~0,5 s,
  sin Playwright) y watcher `fastwatch.py` en monitor (`m56gufmm`, cada 5 s, máx 4 h; al detectar un reto sin
  resolver sale y despierta la sesión). Crons: durable `de425245` cada 5 min (con auto-archivo),
  loop `d6c11663` cada minuto, extra `f517d6cf` 24 dic 10:05 y cierre `b2d01ea7` 24 dic 15:05.
  Al aparecer un reto (estrategia 23 dic): atacar de inmediato en el coordinador (curl/python/
  Playwright); en cuanto haya flag, redactar el reporte, comprobar que Daniel no lo haya enviado y
  subir + canjear; NO lanzar Orca antes de enviar en retos offline/rápidos (lanzarlo solo después de
  enviar o si el reto se ve largo); si se resuelve (Daniel o nosotros) `ctf_table.py --force`,
  archivar con `archive_reports.py`, actualizar `PROGRESO.md`/docs y entregar tabla + resumen por
  categoría. Si no hay cambios responder «sin novedades».

### Rutas y archivos clave

- Proyecto/workspace actual: `/home/amell/orca/projects/CVT` (`ctf-work/nuevo/` y `ctf-reportes/`).
- Reportes y estado histórico: `/home/amell/orca/workspaces/CVT/loggerhead/ctf-reportes/`
  (`PROGRESO.md`, `COLA-ENVIOS.md`, reportes `.md`).
- Plan aprobado del flujo: `~/.commandcode/plans/ctf-orca-opencode-claude.md`.
- Scratchpad de la sesión de Command Code: `$COMMANDCODE_SCRATCHPAD` (contiene `ctf_lib.py`,
  `fetch_new.py`, `list_challenges.py`, `start_machine.py`, `submit_report.py`, `submit_flag.py`,
  `ctf_table.py`, `dump_vdp.py`, `vdp_cookies.json`, `pw-profile/`).
- **Carpeta persistente durable (fuera de /tmp):** `~/.ctf-vdp/` — copia de los helpers (`fetch_new.py`,
  `prep_reto.py`, `ctf_table.py`, `start_machine.py`, `submit_report.py`, `submit_flag.py`, `dump_vdp.py`,
  `vdp_cookies.json`, estado JSON y `reto_nuevos/`) que usa el cron durable `9b6778a6`; si el scratchpad
  de la sesión desaparece, esta carpeta sigue funcionando.
- Orca CLI: usar `$ORCA_CLI_COMMAND` = `/home/amell/.config/orca/linux-orca-cli-shim/orca`
  (nunca `orca` a secas; es el lector de pantalla GNOME). `$ORCA_TERMINAL_HANDLE` identifica el
  terminal coordinador. Pasar siempre `--environment local`.

## 3. Herramientas y reparto de roles

| Herramienta | Rol en el flujo | Notas / modelos |
|---|---|---|
| **Command Code (`cmdc`)** | **Coordinador principal** | Cron, triage, Run de Orca, supervisión/approvals, Playwright/curl, envíos, `PROGRESO.md`, tabla de hoy. También puede lanzar subagentes propios (`agent` general/explore/plan). |
| **opencode** | Worker `front`: reconocimiento y análisis estático (solo lectura) | Orca `--agent opencode --model opencode/deepseek-v4.1-flash-free --effort high` |
| **Claude Code** | Workers `logica` (reglas/hipótesis, solo lectura) y `ejecutor` (explotación activa + reporte borrador) | Orca `--agent claude --model claude-opus-4-8`. Visión/OCR rápido con `claude -p --model claude-sonnet-5-6` (o `claude-haiku-5-5`) + `--input-format stream-json --output-format stream-json --verbose` |
| **Codex** | Refuerzo y segunda opinión; suplente de `logica`/`ejecutor`; posible coordinador de respaldo | Orca `--agent codex` (config actual `gpt-6.3-astra`) |
| **agy (Antigravity)** | Análisis visual/OCR, segunda opinión, suplente | Orca `--agent antigravity` (p. ej. `--model gemini-4-neon --effort high`) |
| **Subagentes propios de cmdc** | Apoyo paralelo (retos offline, validación, redacción, solver) | herramienta `agent` del arnés; comparten scratchpad |

## 4. Flujo principal por reto (como se trabajó el 48/49)

1. **Detección y triage:** `python3 fetch_new.py` detecta retos con `solved_by_me == false` y guarda
   `description.md`, `hints.txt` y archivos en `reto_nuevos/cid<cid>/`. Comprobar también en
   `/vdp/reports` que Daniel no lo haya enviado ya.
2. **Máquina (si el reto la tiene):** `python3 start_machine.py <cid>`; si ya está prendida, extender con
   «Volver a 60 min». Anotar host `*.vpd.do`. Máx. 3 máquinas a la vez.
3. **Run de Orca:** `"$ORCA_CLI_COMMAND" orchestration run-create --environment local --objective "..."
   --json` y guardar el `runId`.
4. **Specs ECC (obligatorio):** por cada worker,
   `~/.ecc-shared/bin/ecc-spec --skills security-review,systematic-debugging,verification-loop --task "$(cat <task>.md)" > <spec>.md`.
   El spec debe incluir autorización/alcance, datos del reto, entregables, línea `ECC_REQUIRED_SKILLS:`
   y cierre `ECC-SKILLS-APPLIED: ...`.
   - **Atajo (scratchpad):** `python3 "$COMMANDCODE_SCRATCHPAD/prep_reto.py" <cid> --host <url>` genera las
     3 tareas de rol (`front`/`logica`/`ejecutor`) y sus 3 specs con `ecc-spec`; con `--launch` crea el Run
     de Orca y lanza los 3 workers en paralelo automáticamente (receipts en `ctf-work/nuevo/receipts/`).
5. **Lanzar 3 workers en paralelo** (receipts separados):
   `orca orchestration worker-start --environment local --run <RUN> --from "$ORCA_TERMINAL_HANDLE"
   --spec-file <spec> --worktree current --agent <opencode|claude> --model <...> --task-title "..."`
   - `front` → opencode (solo lectura).
   - `logica` → claude-opus-4-8 (solo lectura).
   - `ejecutor` → claude-opus-4-8 (activo; único que modifica estado).
6. **Supervisión:** `orca orchestration check --terminal "$ORCA_TERMINAL_HANDLE" --wait --types
   worker_done,escalation,question --timeout-ms 280000 --json`. Aprobar permisos de opencode con
   `orchestration approve --dispatch <id> --prompt <approvalId> --reason "..."`. Pasar hallazgos entre
   workers con `orchestration send --to dispatch:<id> --interrupt`. Si un worker falla o se atasca,
   `worker-read` / `worker-stop` / `worker-release`.
7. **Explotación y solver:** si el ejecutor encuentra la flag/marca, verificar la evidencia. Si hace
   falta automatizar (Playwright, visión con `claude -p`, OCR tesseract, scripts Python), centralizarlo
   en el coordinador y serializar lo que use el mismo `pw-profile`.
8. **Reporte (Meow-Meow lo revisa):** estructura obligatoria `01 Resumen`, `02 Pasos para reproducir`,
   `03 Impacto`, `04 Remediación sugerida`, `05 Referencias (opcional)`; español; máximo 20.000
   palabras; pulido; con secuencia exacta de peticiones/respuestas sin tokens. Guardar en
   `ctf-work/nuevo/reto-cid<N>/reporte.md` y copiar a `ctf-reportes/reporte-reto<NN>-<slug>.md` y a
   `loggerhead/ctf-reportes/`.
9. **Antes de enviar:** volver a comprobar `/vdp/reports` y la página del reto; si Daniel ya lo resolvió
   o está en revisión, no duplicar (detener workers y dar la tabla).
10. **Enviar reporte:** `python3 submit_report.py <cid> '<flag>' <md>` (cola Playwright serializada);
    esperar veredicto de Meow-Meow; si «Con observaciones», corregir y reenviar.
11. **Canjear flag de puntaje:** cuando acepte, tomar la flag de puntaje del resultado y ejecutar
    `python3 submit_flag.py <cid> '<score_flag>'`; verificar «Resuelto».
12. **Cierre:** actualizar `PROGRESO.md`; entregar al usuario la tabla de retos de hoy (reto, cid,
    nombre, #reporte, quién envió — Daniel vs Nosotros, hora, calidad) y totales.

## 5. Flujo de respaldo cuando alguien se queda sin cuota

**Cadena fija de sustitución:** `Claude → Codex → agy → Command Code → opencode`.

- Si un worker/agente falla por cuota, rate limit o error de proveedor (p. ej. «quota», «usage limit»,
  429, «out of extra usage», safeguards de un modelo):
  1. **Guardar estado en disco** antes de cambiar de herramienta: actualizar `PROGRESO.md` y escribir
     `ctf-work/nuevo/reto-cid<N>/notas-relevo.md` con: host/máquina y estado, endpoints y sesión,
     hipótesis probadas, evidencia y rutas, último comando y siguiente paso. El estado no debe vivir
     solo en la conversación.
  2. **Reasignar el mismo rol** al siguiente eslabón disponible de la cadena: nuevo `worker-start` con
     `--agent`/`--model` del suplente (mismo `run`, spec + contexto/notas de relevo), o un subagente
     propio de Command Code si aplica.
  3. **Relevo del coordinador:** si Command Code cae o no está disponible, Claude Code (o Codex) toma
     la coordinación leyendo `AGENTS.md`/`CLAUDE.md` del proyecto + `PROGRESO.md` + notas de relevo,
     y continúa el flujo desde el paso donde quedó.
  4. Si no queda ninguna herramienta con cuota: pausar, dejar constancia en `PROGRESO.md` y avisar al
     usuario.
- **Mapa de suplencias por rol:**
  - `front`/recon (opencode) → Codex → agy → subagente Command Code.
  - `logica` (Claude) → Codex → agy → Command Code.
  - `ejecutor` (Claude) → Codex → agy → Command Code.
  - visión/OCR (Claude Sonnet/Haiku CLI) → agy (Gemini) → Codex → subagente.
  - coordinación (Command Code) → Claude Code → Codex → agy.
- **Reglas de relevo:** no relanzar a ciegas un worker fallido (revisar `worker-show`/`worker-read`);
  no perder evidencias (siempre en `ctf-work/.../evidencia/` y `ctf-reportes/`); mantener `PROGRESO.md`
  como fuente de verdad; no duplicar envíos si Daniel ya resolvió; respetar alcance y límites del CTF.
