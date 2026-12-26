# PLAN — Recta final 24 dic 2026 · CTF Noche Bug-ena · grupo AREPATECH

> Coordinador: Claude Code (Opus 5). Run de Orca: `run_e90e6eff313c`.
> Escrito 24 dic ~08:15 (hora Colombia). Objetivo: **los 10 retos nuevos enviados y aceptados antes de las 10:00**.

## 0. Estado verificado (no heredado de docs, comprobado hoy)

| Comprobación | Resultado |
|---|---|
| Retos publicados / resueltos | **92 / 92** (0 sin resolver, max cid 97) |
| Sesión y cookies (`vdp_cookies.json`) | **válidas** (API 200 + Playwright carga `/vdp/reports`) |
| Último reporte aceptado | 24 dic 00:19 · «La leí tres veces: Editorial Sanjuanero» · Excelente 100 % |
| En revisión | 0 |
| Orca `run-create` | OK → `run_e90e6eff313c` |
| Worker **opencode** (`deepseek-v4.1-flash-free`) | **OK** (smoke test `worker_done`) |
| Worker **claude** (`claude-opus-4-8`) | **OK** (smoke test `worker_done`) |
| Worker **codex** (admitido `gpt-6.1-terra`, effort low) | **OK** (smoke test `worker_done`) |
| Bug Orca del 23 dic (`terminal_create`) | **no reproduce** |
| Timer viejo `ctf-arepatech-watch.timer` (lanzaba `codex exec`) | **disabled/inactive** — se queda así |

## 1. Ventana y reglas del lote final

- **10 retos**, uno cada 5 min, **9:00 → 9:45**. Muestran «1 pts»; el valor real está fijado y oculto
  hasta el ranking de las **10:00**. → **No priorizar por el puntaje visible.**
- Cuenta todo reporte **enviado antes de las 10:00** que acabe aceptado, aunque el veredicto llegue después.
- Cierre del evento: **15:00**.
- Alcance duro: solo `*.vpd.do` del grupo + ficheros del reto. Nada contra `ctf.vdp.do`/`vdp.do`/infra/otros grupos. Sin DoS ni fuerza bruta.
- **Antes de cada envío**: comprobar `/vdp/reports` y la página del reto → si Daniel (@nosedimetuxd) ya lo envió, **no duplicar**.
- Máx. **3 máquinas** encendidas a la vez, 60 min cada una.

## 2. Arquitectura de la guardia — coste de cuota por capa

| Capa | Quién | Modelo | Cuota |
|---|---|---|---|
| **Detección** (cada 5 s) | `~/.ctf-vdp/watch24.py` | ninguno — Python/urllib puro | **0** |
| **Despertador** | `~/.ctf-vdp/waker.sh` | ninguno — bash, sale al aparecer alerta | **0** |
| **Descarga de detalle/ficheros** | `fetch_new.fetch_detail` (dentro del watcher) | ninguno | **0** |
| **Triage + recon estático** (`front`) | worker **opencode** | `deepseek-v4.1-flash-free` | **gratis** |
| **Segunda opinión / desborde** | worker **codex** | `gpt-6.1-terra` effort low | barata |
| **Visión/OCR** si hace falta | `claude -p` | `claude-haiku-5-5` | barata |
| **Explotación activa** (`ejecutor`) | worker **claude** | `claude-opus-4-8` | cara — **solo aquí** |
| **Coordinación, reporte, envío** | esta sesión (Opus 5) | — | la mínima: no hago polling |

Regla: **ningún LLM hace polling.** El watcher corre en segundo plano sin modelo y solo se gasta cuota
cuando ya hay un reto concreto encima de la mesa.

## 3. Flujo por reto (objetivo ≤ 8 min desde publicación hasta envío)

```
watch24.py detecta (≤5 s) ─► detalle + ficheros ya en ~/.ctf-vdp/reto_nuevos/cid<N>/
   │
   ├─ waker.sh sale ─► me despierta (coste 0)
   │
   ├─ TRIAGE (yo, ~30 s): categoría · ¿necesita máquina? · ¿offline con ficheros?
   │
   ├─ Si necesita máquina: python3 start_machine.py <cid>  (vigilar el tope de 3)
   │
   ├─ LANZAMIENTO en paralelo:
   │     front    → opencode  (gratis, solo lectura): recon, endpoints, código estático
   │     ejecutor → claude-opus-4-8 (activo): explotación + flag + borrador de reporte
   │     [desborde] codex / agy: 2.ª opinión o un reto extra si hay 3+ en vuelo
   │     + yo ataco en paralelo con curl/python/Playwright (los offline suelen caer aquí primero)
   │
   ├─ SUPERVISIÓN cada 30–60 s: orchestration check --wait (approvals, preguntas, worker_done)
   │
   ├─ Flag encontrada ─► reporte.md (01 Resumen · 02 Pasos · 03 Impacto · 04 Remediación · 05 Referencias),
   │                      español, sin tokens/cookies
   │
   ├─ ANTI-DUPLICADO: releer /vdp/reports + página del reto
   │
   ├─ python3 submit_report.py <cid> '<flag>' <md>   (cola Playwright serializada)
   └─ al aceptar: python3 submit_flag.py <cid> '<score_flag>' ─► verificar «Resuelto»
```

## 4. Estrategia de la ventana 9:00–9:45

Llegan cada 5 min y el margen del último es de solo 15 min → **no se atacan en serie**, se encadenan:

1. **9:00–9:45**: por cada reto que cae, lanzo su par `opencode front` + `claude ejecutor` y sigo.
   Hasta **3–4 retos en vuelo** a la vez; si se acumulan más, el 4.º/5.º va a codex/agy.
2. **Prioridad** (instrucción vigente): de mayor a menor número, últimos primero. Como el valor está
   oculto, **todos pesan igual** → el criterio real es *el que tenga flag primero, se envía primero*.
3. **Los offline (Reversing/Cripto/Código/Forense/Móvil) los ataco yo directamente** mientras los
   workers trabajan: históricamente caen en minutos y no esperan a Orca.
4. **Cola de envío serializada**: `submit_report.py` usa el mismo `pw-profile`, así que **un envío a la
   vez**. Redacto el reporte en cuanto hay flag y encolo; no espero el veredicto para atacar el siguiente.
5. **9:45–10:00**: congelo exploración nueva y vacío la cola de envíos. Todo lo que tenga flag se manda
   aunque el reporte sea el mínimo correcto; lo pulido no sirve si llega a las 10:01.
6. **10:00**: `ctf_table.py --force` + ranking → tabla del día + resumen por categoría.

## 5. Plan de contingencia

| Fallo | Respuesta |
|---|---|
| Cookies caducan (401) | `python3 ~/.ctf-vdp/dump_vdp.py` (refresca desde Brave) y reintentar |
| `worker-start` falla (bug del 23 dic) | No reintentar en bucle. Fallback: subagentes propios + ataque directo en el coordinador |
| Un agente sin cuota | Cadena fija: **Claude → Codex → agy → coordinador → opencode**; antes de cambiar, `notas-relevo.md` en disco |
| Tope de 3 máquinas | Apagar/soltar la del reto ya enviado antes de encender la siguiente |
| Alarma del reto (intentos fallidos) | Parar ese reto, pasar al siguiente, volver después |
| Daniel ya lo envió | No duplicar: parar workers, anotar y seguir |

## 6. Artefactos listos antes de las 9:00

- [x] `~/.ctf-vdp/watch24.py` — watcher continuo, sin LLM, no sale al detectar (no se pierde el siguiente reto)
- [x] `~/.ctf-vdp/waker.sh` — despertador de coste cero
- [x] Run de Orca `run_e90e6eff313c` creado y los 3 agentes validados con smoke test
- [x] Helpers verificados: `fetch_new.py`, `submit_report.py`, `submit_flag.py`, `start_machine.py`, `prep_reto.py`
- [x] Sesión Playwright viva contra `/vdp/reports`
