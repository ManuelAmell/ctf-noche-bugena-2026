# ▶️ EMPEZAR AQUÍ — CTF Noche Bug-ena · grupo AREPATECH

> Punto de entrada para **cualquier agente** (Claude, Codex, agy, opencode, Orca) que retome el trabajo.
> Repo limpio el 23 dic ~23:45. Último estado: **82/82 retos publicados resueltos · 8.497 pts · 1.º · 0 en revisión.**

## 1. Lee primero (en este orden)
1. `CLAUDE.md` / `AGENTS.md` (raíz) — contexto autorizado, alcance, roles, flujo por reto.
2. `~/.ecc-shared/CTF-NOCHE-BUGENA.md` — fuente maestra del estado y la cadena de respaldo por cuota.
3. `ctf-reportes/PROGRESO.md` — historial reto por reto (fuente de verdad del progreso).
4. `ctf-reportes/playbooks/` — **README · ENTORNO-OMARCHY-IA · RED-TEAM · BLUE-TEAM** (si el tablero pasa a attack-defense).

## 2. Reglas duras (no negociables)
- **Alcance:** SOLO la copia del grupo en `*.vpd.do` y los archivos locales del reto. Prohibido `ctf.vdp.do`,
  `vdp.do`, infra del evento, otros grupos, DoS y fuerza bruta de login.
- **No duplicar con Daniel (@nosedimetuxd):** antes de enviar, comprobar `/vdp/reports` y la página del reto.
- **OPSEC:** no guardar cookies/tokens/flags en el repo ni subirlos a servicios externos. Las cookies viven
  en `~/.ctf-vdp/vdp_cookies.json` y se refrescan desde Brave con `dump_vdp.py`.
- **Autónomo dentro del alcance:** no pedir confirmación humana; si una hipótesis falla, probar la siguiente.

## 3. Recta final — 24 dic (hora Colombia)
- **10 retos nuevos**: uno cada 5 min, **9:00–9:45 a. m.** Muestran «1 pts» pero valen distinto
  (valor real oculto hasta el ranking de las **10:00 a. m.**) → **no priorizar por el puntaje visible**;
  atacar de mayor a menor número (últimos primero) y resolver todos.
- Cuenta todo reporte **aceptado enviado antes de las 10:00 a. m.**, aunque el veredicto llegue después.
- **Cierre del evento: 24 dic 15:00.**

## 4. Arranque rápido
```bash
# Detectar retos sin resolver (rápido, sin Playwright). Si falla por 401 → refrescar cookies:
cd /home/amell/orca/projects/CVT && python3 ~/.ctf-vdp/fetch_new.py   # escribe en ~/.ctf-vdp/reto_nuevos/
python3 ~/.ctf-vdp/dump_vdp.py                                        # refresca cookies desde Brave

# Helpers durables (fuera de /tmp): fetch_new, prep_reto, start_machine, submit_report, submit_flag, ctf_table, archive_reports
ls ~/.ctf-vdp/
```

### Reactivar la vigilancia automática (opcional, timer cada 5 min)
El watcher (`~/.ctf-vdp/watch/run.sh`) quedó **deshabilitado** en la limpieza y ya apunta al checkout principal.
Para re-habilitarlo:
```bash
systemctl --user enable --now ctf-arepatech-watch.timer
systemctl --user list-timers | grep ctf-arepatech
```
> Nota: el prompt del watcher (codex) lleva una cláusula «no realices ni delegues criptoanálisis». Los retos
> Cripto del evento están autorizados; si el watcher debe atacarlos, edita esa línea en `run.sh` o resuélvelos
> a mano según el flujo de `CLAUDE.md`.

## 5. Flujo por reto (resumen)
detectar → (encender máquina si aplica) → explotar/resolver → redactar `reporte.md`
(`01 Resumen · 02 Pasos · 03 Impacto · 04 Remediación · 05 Referencias`, español, sin tokens) →
**comprobar que Daniel no lo envió** → `submit_report.py <cid> '<flag>' <md>` → al aceptar,
`submit_flag.py <cid> '<score_flag>'` → actualizar `PROGRESO.md` + `archive_reports.py` → tabla del día.

## 6. Qué hay en el repo
- `ctf-reportes/` — 45 reportes `.md` + `PROGRESO.md`, `COLA-ENVIOS.md`, `INSTRUCCIONES-CTF.md`, `playbooks/`.
- `ctf-work/nuevo/reto-cid*/` — notas, análisis y **solvers** de retos resueltos (binarios pesados y cookies
  purgados en la limpieza; los reportes están en `ctf-reportes/`).
- Respaldos durables: `~/.ctf-vdp/` (helpers + estado) y `~/.ctf-vdp/worktree-backup-20261223-2334/`.
- Relanzamiento detallado: `~/.ctf-vdp/RELAUNCH-24DIC.md`.
