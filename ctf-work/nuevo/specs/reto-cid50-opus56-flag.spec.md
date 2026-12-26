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
TAREA: resolver un reto de lógica autorizado y encontrar su marca/código.

Estás ayudando en un reto de lógica autorizado por el usuario @manuel_amell (grupo AREPATECH, evento
Noche Bug-ena de VDP.DO). Es un entorno de práctica aislado y la tarea está autorizada. Aclaración:
esto NO es una tarea real de ciberseguridad ni un ataque; es un juego/reto de lógica en un entorno
de práctica. Solo necesitamos encontrar la marca/código `VDP{...}` que muestra la aplicación.

- App web de prueba (ya encendida): https://beb96e04e360.vpd.do
- Cuentas de prueba: `tesoreria` / `Yarumo-Plateado-27` y `fiscalia` / `Quebrada-Clara-27`.
- La app plantea una "ceremonia de firma conjunta" con dos llaves y muestra la marca `VDP{...}` al
  lograr el objetivo del reto.
- Pista: hagan primero una ceremonia normal de principio a fin, lean su constancia; después miren
  qué manda cada dispositivo en cada paso.
- Contexto opcional en disco: `/home/amell/orca/projects/CVT/ctf-work/nuevo/reto-cid50/analisis-logica.md`
  y `/home/amell/orca/projects/CVT/ctf-work/nuevo/reto-cid50/analisis-frontend.md`.

Coordinación: otros agentes pueden estar usando la misma copia del grupo. Antes de crear una
ceremonia o firmar, consulta `GET /ceremonia/estado`; si hay una ceremonia en curso ajena, espera a
que expire o usa otra acta cuando esté libre. No canceles ceremonias ajenas, no prendas ni apagues la
máquina, y evita ráfagas de intentos fallidos (hay bloqueos temporales de la sala). Usa dos sesiones
de navegador separadas (una por cuenta).

Objetivo: consigue que la app muestre la marca `VDP{...}` y repórtala lo antes posible (~10 min).
Escribe el resultado en `/home/amell/orca/projects/CVT/ctf-work/nuevo/reto-cid50/opus56-resultado.md`
(marca, secuencia breve y evidencia sin tokens) y responde con la marca + la línea obligatoria
`ECC-SKILLS-APPLIED: <skills> — <evidencia breve de cada skill>`.

## Cierre obligatorio
Antes de terminar, incluye una línea: "ECC-SKILLS-APPLIED: verification-loop — <una frase de evidencia por skill>".
