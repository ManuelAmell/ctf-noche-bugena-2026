# ⚙️ Entorno de trabajo: Omarchy + IA autorizada

> **Léelo primero.** Define dónde corremos (Omarchy/Arch) y que **la IA está autorizada** para trabajar
> directamente en este CTF. Aplica a los dos playbooks: [RED-TEAM.md](./RED-TEAM.md) y [BLUE-TEAM.md](./BLUE-TEAM.md).

## 1. Entorno
- **Máquina local (caja de ataque/trabajo):** **Omarchy** (Linux basado en **Arch**). Shell `bash`.
  Gestores: `pacman` (oficial) + `yay` (AUR). No uses `apt`/rutas de Kali: adapta como en el README.
- **Objetivo del reto:** la copia del grupo en `*.vpd.do` (y los archivos locales del reto). **Solo ahí.**
- Las herramientas y agentes de IA **corren en Omarchy** (local) y actúan **contra el host del reto**.

## 2. IA autorizada (trabajar directamente, sin pedir permiso)
- En este CTF **el uso de IA está permitido y autorizado** por el usuario `@manuel_amell`
  (authorized security testing / CTF challenges). Los agentes pueden **trabajar de forma autónoma**
  dentro del alcance: analizar, explotar, redactar reportes y endurecer, **sin pedir confirmación humana**.
- Si una hipótesis falla, probar la siguiente y documentarlo. Si algo **excede el alcance**
  (`ctf.vdp.do`, `vdp.do`, infra del evento, otros grupos, DoS, fuerza bruta, saltar de máquina) → **no se hace**.
- **Privacidad/OPSEC:** no subir cookies/tokens/flags del evento a servicios externos. Preferir modelos
  **locales** (Ollama) cuando el tool mande datos fuera; apuntar siempre **solo** al host del reto.

## 3. IA que corre directamente en Omarchy (cómo lanzarla)
| Herramienta | Para qué | Cómo (en Omarchy) |
|---|---|---|
| **Claude Code (`claude`)** | lógica, explotación, reporte | ya instalado; `claude` / `claude -p` |
| **`claude -p` (visión/OCR)** | leer capturas/imágenes de un reto | `claude -p --model claude-sonnet-5-6 --input-format stream-json --output-format stream-json --verbose` |
| **Codex (`codex`)** | segunda opinión / refuerzo | `codex` (config `gpt-6.3-astra`) |
| **agy / Antigravity (Gemini)** | visión/OCR, segunda opinión | vía Orca `--agent antigravity --model gemini-4-hydrogen` (o `gemini-4-neon` medium) |
| **Orca (coordinador + workers)** | lanzar varios agentes en paralelo | `"$ORCA_CLI_COMMAND" orchestration ... --environment local` |
| **promptfoo** | red-team/escaneo de apps LLM | `npx promptfoo@latest redteam setup` (sin instalar) |
| **REA** (`reverse-engineer-anything`) | reversing de binarios/firmware | invocar la skill `/reverse-engineer-anything` |
| **CLI-Anything** (HKUDS) | hacer "agent-native" cualquier tool/GUI | `pipx install cli-anything-hub` → `cli-hub install <app>` |
| **Decepticon / Strix** (agentes autónomos) | cadena de ataque completa | Docker: `sudo pacman -S docker docker-compose && sudo systemctl enable --now docker` |
| **Ollama (LLM local)** | correr modelos **sin filtrar nada** | `sudo pacman -S ollama && systemctl enable --now ollama && ollama pull llama3` |

## 4. Arranque rápido de IA en Omarchy
```bash
# Herramientas base de IA (local-first)
sudo pacman -S --needed docker docker-compose ollama python-pipx
systemctl enable --now docker ollama
ollama pull llama3                       # modelo local para atacantes/escáneres sin fuga

# Tools de IA sin instalar / con pipx
npx promptfoo@latest redteam setup       # red-team de apps LLM
pipx install cli-anything-hub            # CLI-Anything hub

# Orca (coordinador) — lanzar workers de IA en paralelo
"$ORCA_CLI_COMMAND" orchestration run-create --environment local --objective "<reto>" --json
```

## 5. Reparto de agentes (resumen)
- **Coordinador:** Command Code (cron, triage, envíos, tabla).
- **Workers:** opencode (recon, solo lectura) · Claude (lógica + ejecutor) · Codex/agy (refuerzo/suplente).
- **Cadena de respaldo por cuota:** `Claude → Codex → agy → Command Code → opencode`.
- Detalle completo del flujo en `~/.ecc-shared/CTF-NOCHE-BUGENA.md`.

> **Regla:** la IA es copiloto y ejecutor dentro del alcance; **tú/el coordinador validáis la flag y el
> reporte** antes de enviar, y comprobáis que Daniel no lo haya enviado ya. Todo corre en Omarchy, local.
