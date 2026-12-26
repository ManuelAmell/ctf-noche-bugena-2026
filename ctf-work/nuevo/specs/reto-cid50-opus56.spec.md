Sigue ~/.ecc-shared/ECC.md (ECC): plan, TDD, review, seguridad.

ECC_REQUIRED_SKILLS: verification-loop

## Skills obligatorias (ya incluidas; no hace falta buscarlas)
### Skill: verification-loop
Directorio: ~/.ecc-shared/repo/skills/verification-loop

# Verification Loop Skill

A comprehensive verification system for Claude Code sessions.

## When to Use

Invoke this skill:
- After completing a feature or significant code change
- Before creating a PR
- When you want to ensure quality gates pass
- After refactoring

## Verification Phases

### Phase 1: Build Verification
```bash
set -o pipefail  # report the build's exit status, not tail's
# Check if project builds
npm run build 2>&1 | tail -20
# OR
pnpm build 2>&1 | tail -20
```

If build fails, STOP and fix before continuing.

### Phase 2: Type Check
```bash
set -o pipefail
# TypeScript projects
npx --no-install tsc --noEmit 2>&1 | sed -n '1,30p'

# Python projects
pyright . 2>&1 | sed -n '1,30p'
```

Report all type errors. Fix critical ones before continuing.

### Phase 3: Lint Check

Use `sed` to limit displayed output while consuming the whole stream. This keeps a
successful linter from failing on SIGPIPE when `pipefail` is enabled.
```bash
set -o pipefail
# JavaScript/TypeScript
npm run lint 2>&1 | sed -n '1,30p'

# Python
ruff check . 2>&1 | sed -n '1,30p'
```

### Phase 4: Test Suite
```bash
set -o pipefail
# Run tests with coverage
npm run test -- --coverage 2>&1 | tail -50

# Check coverage threshold
# Target: 80% minimum
```

Report:
- Total tests: X
- Passed: X
- Failed: X
- Coverage: X%

### Phase 5: Security Scan
```bash
# Check for secrets
grep -rn "sk-" --include="*.ts" --include="*.js" . 2>/dev/null | head -10
grep -rn "api_key" --include="*.ts" --include="*.js" . 2>/dev/null | head -10

# Check for console.log
grep -rn "console.log" --include="*.ts" --include="*.tsx" src/ 2>/dev/null | head -10
```

### Phase 6: Diff Review
```bash
# Show what changed
git diff --stat
git diff HEAD~1 --name-only
```

Review each changed file for:
- Unintended changes
- Missing error handling
- Potential edge cases

## Output Format

After running all phases, produce a verification report:

```
VERIFICATION REPORT
==================

Build:     [PASS/FAIL]
Types:     [PASS/FAIL] (X errors)
Lint:      [PASS/FAIL] (X warnings)
Tests:     [PASS/FAIL] (X/Y passed, Z% coverage)
Security:  [PASS/FAIL] (X issues)
Diff:      [X files changed]

Overall:   [READY/NOT READY] for PR

Issues to Fix:
1. ...
2. ...
```

## Continuous Mode

For long sessions, run verification every 15 minutes or after major changes:

```markdown
Set a mental checkpoint:
- After completing each function
- After finishing a component
- Before moving to next task

Run: /verify
```

## Integration with Hooks

This skill complements PostToolUse hooks but provides deeper verification.
Hooks catch issues immediately; this skill provides comprehensive review.

## Tarea
TAREA: descifrar unos símbolos de una animación (reto de CTF autorizado).

Contexto mínimo: CTF Noche Bug-ena de VDP.DO (https://ctf.vdp.do), grupo AREPATECH, el usuario
@manuel_amell autoriza esta tarea. Es un laboratorio aislado de un CTF autorizado; no se ataca ningún
sistema real ni de terceros. Solo analizas archivos de imagen locales.

## Qué necesito

En `/home/amell/orca/projects/CVT/ctf-work/nuevo/reto-cid50/evidencia/` hay dos animaciones APNG:
- `mh_tes.bin` (mitad de Tesorería)
- `mh_fis.bin` (mitad de Fiscalía)

Cada animación (APNG de ~80 frames, 640x288, PNG 1-bit) es la "media clave" de una llave: contiene
**4 símbolos**. Pista: los 4 símbolos son **los puntos que se mueven al revés de los demás**; la
información está pintada en los píxeles de los frames. Alfabeto de símbolos (sin ambiguos):
`A C E H J K P T U X Y 3 4 6 7`.

Puedes escribir tu propio decodificador en Python (PIL/numpy están disponibles) en tu carpeta, o leer
directamente las imágenes. Hay scripts/PNGs previos en `../scripts/` y `evidencia/` (p. ej. g_*.png,
decode*.py) que pueden servir de apoyo, pero pueden estar equivocados. Si `mh_*` no tuviera señal
clara, hay otras mitades del mismo formato (`mitad_tes.bin`, `mitad_fis.bin`, `m2_*.bin`, `m3_*.bin`)
para calibrar el método.

## Entregable

Escribe `/home/amell/orca/projects/CVT/ctf-work/nuevo/reto-cid50/opus56_decode.md` con:
- Tesorería: los 4 símbolos deducidos de `mh_tes.bin` (y confianza/alternativa si dudas).
- Fiscalía: los 4 símbolos deducidos de `mh_fis.bin`.
- Método breve usado (para poder repetir con otra animación si hiciera falta).
No hagas peticiones de red contra ninguna aplicación; no salgas de `/home/amell/orca/projects/CVT/ctf-work/nuevo/reto-cid50/`.
Al terminar responde con los símbolos y la línea obligatoria
`ECC-SKILLS-APPLIED: <skills> — <evidencia breve de cada skill>`.

## Cierre obligatorio
Antes de terminar, incluye una línea: "ECC-SKILLS-APPLIED: verification-loop — <una frase de evidencia por skill>".
