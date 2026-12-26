# Misión: Terminar el CTF Noche Bug-ena (ctf.vdp.do) usando Brave + Claude in Chrome + Terminal Linux

## Contexto completo (léelo TODO antes de actuar)

El usuario (@manuel_amell, grupo **AREPATECH**) ya tiene **Brave Origin** abierto y logueado en `https://ctf.vdp.do`, con la extensión **Claude in Chrome** conectada (`mcp__claude-in-chrome__*` → `Browser 1`, `isLocal: true`).

### ⚠️ REGLAS CRÍTICAS ANTI-CUELGUE Y DE OPERACIÓN
1. **NUNCA generes strings enormes (como 10 KB de base64 o reportes completos largos) dentro de `javascript_tool`!** Eso fue EXACTAMENTE lo que colgó a Claude Opus 4.8 durante 2–4+ minutos antes.
2. **Cómo rellenar y enviar reportes SIN colgarte:**
   - El formulario `/vdp/challenges/<id>/report` acepta **subir un archivo `.md`** en `<input type="file" id="vdp-file">` (`Con un archivo, el cuadro es opcional`, y además carga su texto automáticamente al textarea!).
   - Usa `mcp__claude-in-chrome__file_upload` apuntando al `.md` guardado en `/home/amell/Downloads/` (o en `/home/amell/orca/workspaces/CVT/loggerhead/ctf-reportes/`).
   - Si `file_upload` rechaza la ruta, alternativa rápida: copia el `.md` al portapapeles con `wl-copy < archivo.md` o levanta un mini servidor local de 1 solo uso (`python3 -m http.server`) o inyecta el texto en bloques cortos (<1500 caracteres) — **NUNCA 10 KB de base64 de golpe**.
3. **USA UNA SOLA PESTAÑA EN BRAVE (no abras pestañas extra innecesarias).** El usuario pidió explícitamente no abrir montones de pestañas: reutiliza tu pestaña de trabajo en Brave (navegando entre URLs en el mismo `tabId`).
4. **No pidas confirmación por cada envío:** el usuario ordenó **"termina todo"**. Envía cada reporte verificado, espera/revisa el veredicto de Meow-Meow y **envía también la flag de puntaje** que entrega cada reporte aceptado! Si Meow-Meow devuelve observaciones, corrige el reporte y reenvíalo.
5. **Reporta avance breve en consola tras cada reto** (para que el supervisor en Orca vea progreso continuo y que no te colgaste).

---

## Reportes ya resueltos y sesiones de ayer/hoy

En `Reportes de mi grupo` (`https://ctf.vdp.do/vdp/reports`) hasta ahora solo está enviado el **Reto 01** (`Turno prestado: Aura Consultorios`, aceptado).

Ya están **100 % resueltos y redactados** (copiados en `ctf-reportes/` y en `~/Downloads/`):

1. **Reto 20 — Móvil · Brisa Wallet (`/vdp/challenges/21`) — 328 pts**
   - Reporte listo:
     - `/home/amell/Downloads/reporte-reto20-brisa-wallet.md`
     - `/home/amell/orca/workspaces/CVT/loggerhead/ctf-reportes/reporte-reto20-brisa-wallet.md`
   - Envía en `https://ctf.vdp.do/vdp/challenges/21/report`, verifica aceptación de Meow-Meow y envía su flag de puntaje.

2. **Reto 23 — Forense · Hilo extraviado (`/vdp/challenges/24`) — 99 pts**
   - Flag verificada: `VDP{h3br4_p4r735_0rd3n_un1d0}`
   - Reporte listo:
     - `/home/amell/Downloads/reporte-reto23-hilo-extraviado.md`
     - `/home/amell/orca/workspaces/CVT/loggerhead/ctf-reportes/reporte-reto23-hilo-extraviado.md`
   - Envía en `https://ctf.vdp.do/vdp/challenges/24/report` (y envía la flag si el reto la pide aparte o al aceptarse).

3. **Sesiones previas de ayer/hoy** (por si necesitas revisar cualquier detalle o descarga previa):
   - `/home/amell/.claude/projects/-home-amell-SARA/6481d67e-51c9-4a37-a0d5-75b1c45895f5.jsonl` (sesión de anoche donde se resolvieron Forense 23 y Brisa Wallet 20 y se listaron los 24 retos)
   - `/home/amell/.claude/projects/-home-amell/9cc91ff6-7c30-4475-8fdc-5b540a4e3b9e.jsonl` (sesión de hoy en la mañana)
   - `/home/amell/.claude/projects/-home-amell-Work/65b0fc11-f1eb-4bf7-a20f-e5aa5d236e71.jsonl`

---

## Plan ordenado para terminar TODOS los retos restantes

### Fase 1 — Enviar los 2 ya resueltos (inmediato)
- [ ] **Reto 20** (`/vdp/challenges/21` · Brisa Wallet · 328 pts) → subir `.md`, enviar, reclamar/enviar flag de puntaje.
- [ ] **Reto 23** (`/vdp/challenges/24` · Forense Hilo extraviado · 99 pts) → subir `.md`, enviar, reclamar/enviar flag `VDP{h3br4_p4r735_0rd3n_un1d0}` / flag de puntaje.

### Fase 2 — Resto de retos OFFLINE (sin límite de máquinas, mayor puntaje!)
Para cada reto: abre su página en Brave, extrae las URLs de descarga con token vía `javascript_tool` corto, descárgalos en terminal con `curl -sSL`, analízalos en local (`jadx`, `unzip`, `python3`, `grep`), guarda el reporte en `/home/amell/Downloads/reporte-retoXX.md`, súbelo con `file_upload`, envía y reclama la flag de puntaje:
- [ ] **Móvil · Reto 21** (`/vdp/challenges/22` · Costa Guía · 368 pts)
- [ ] **Móvil · Reto 22** (`/vdp/challenges/23` · Índigo Archivo · 368 pts)
- [ ] **Código · Reto 07** (`/vdp/challenges/8` · Pliego Documentos · 276 pts)
- [ ] **Código · Reto 08** (`/vdp/challenges/9` · Arco Facturación · 322 pts)
- [ ] **Código · Reto 17** (`/vdp/challenges/18` · Ceiba Gestión · 328 pts)
- [ ] **Código · Reto 18** (`/vdp/challenges/19` · Nube Clara Datos · 328 pts)
- [ ] **Código · Reto 19** (`/vdp/challenges/20` · Faro Accesos · 328 pts)

### Fase 3 — Retos CON MÁQUINA (máximo 3 máquinas encendidas a la vez; apaga las terminadas)
Las máquinas ya están activas (horario abierto desde las 9:00 a. m. Colombia). Empieza por los que no requieren formulario con contraseña (Redes + APIs), y luego Web:
- [ ] **Redes · Reto 24** (`/vdp/challenges/25` · Portería de Señales · 99 pts) — `nmap`/`nc`/python desde terminal.
- [ ] **API · Retos 05, 06, 09, 10, 11, 12** (`/vdp/challenges/6, 7, 10, 11, 12, 13`) — HTTP/GraphQL directo desde terminal con `curl`/`python3`.
- [ ] **Web · Retos 02, 03, 04, 13, 14, 15, 16** (`/vdp/challenges/3, 4, 5, 14, 15, 16, 17`) — puedes inspeccionar y probar contra la máquina del laboratorio desde terminal (`curl`/`python3`) o coordinar con Brave/Claude in Chrome. (Nota: si un reto Web exige crear cuenta desechable de laboratorio y no puedes escribir contraseñas en formularios del navegador, revisa si el endpoint acepta registro por API/HTTP o anótalo para pedirle al usuario solo pegar la clave de prueba `2sLgNiFgj5r7mWwJZhst` al final, sin frenar el resto de retos.)

### Fase 4 — Verificación final
- Revisar `https://ctf.vdp.do/vdp/reports` y `https://ctf.vdp.do/challenges` para confirmar todos los reportes aceptados y todas las flags de puntaje enviadas.
- Si algún reto queda con observaciones de Meow-Meow, corregirlo y reenviarlo.

¡Empieza AHORA mismo por la Fase 1!
