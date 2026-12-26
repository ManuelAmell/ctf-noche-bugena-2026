# Reto 80 · REVERSING · «Pase de abordar: Aerolínea Quena» (41 pts) — Reporte #378

- **Evento:** CTF Noche Bug-ena de VDP.DO · Grupo AREPATECH
- **Reto / cid:** 80 / 87 (REVERSING, 41 pts)
- **Reporte:** #378 · REPORTE ACEPTADO · EXCELENTE (100 %)
- **Enviado por:** Daniel (@nosedimetuxd) · 23 dic 2026, 18:06:55 GMT-5
- **Estado:** Resuelto por el grupo (puntos canjeados)

> **Veredicto de Meow-Meow:** Buen trabajo: el reporte llega al hallazgo, explica la comprobación que hace el módulo, la tabla de bytes y cómo se deshace la cuenta con pasos que cualquiera puede repetir, y la remediación con pases individuales firmados y clave pública en el lector es concreta y válida sin conexión. Como mejora, no presenten el bloqueo de las herramientas del navegador ni el hash con sal como si fueran equivalentes al arreglo principal: son parches parciales y conviene dejarlos como medidas de apoyo, con la firma por persona como solución de fondo.

---
# Recuperación de pase de abordar por lógica reversible y secreto embebido en WebAssembly (`lector.html` / `lector.wasm`) — Aerolínea Quena

**Flag / Pase de tripulación:** `VDP{lote8_v01_7gtstisq2wrzho}`

## Resumen

La página de acceso sin conexión de la sala de tripulación de Aerolínea Quena (`lector.html`) valida el pase de abordar íntegramente en el lado del cliente mediante un módulo **WebAssembly** (`lector.wasm`, 163 bytes, incrustado en Base64 en `lector.html`). Aunque la aerolínea asumió que compilar la comprobación a WebAssembly ocultaba el secreto (*«Son puros números»*), el módulo exporta la función `revisar(len)` y almacena los 29 bytes esperados directamente en su segmento de datos (`0x100`).

La función `revisar(len)` aplica a cada byte `c` en la posición `i` una transformación aritmética y de bits completamente reversible (`(((c << 3) | (c >> 5)) ^ (7 * i + 45)) & 0xff`) y la compara contra los 29 bytes en memoria `0x100 + i`. Invirtiendo la operación sobre esos 29 bytes, cualquier persona que guarde `lector.html` o `lector.wasm` recupera inmediatamente el pase compartido `VDP{lote8_v01_7gtstisq2wrzho}`.

---

## Pasos para reproducir

### 1. Extraer e inspeccionar el módulo WebAssembly (`lector.wasm`)

En `lector.html` (líneas 42–47), el archivo `lector.wasm` (163 bytes) está codificado en Base64 y se instancia con `WebAssembly.Instance`, exponiendo `memory` y `revisar(len)`:

- **Comportamiento normal (pase incorrecto):** Al escribir un texto cualquiera de 29 caracteres (por ejemplo `VDP{otra_cosa_12345678901234}`), `lector.revisar(29)` devuelve `0` y la página muestra `Ese pase no abre esta puerta.`
- **Estructura de `lector.wasm` (163 bytes):**
  - **Segmento de datos (`offset 0x100`, 29 bytes):**
    ```text
    9f 16 b9 99 2a 2b f4 75 a4 96 c0 fb 08 72 36 ad 3e 3f 08 f9 22 4b 56 75 46 0f a0 91 1a
    ```

  - **Función `revisar(len)`:**
    1. Comprueba `len == 29` (`i32.const 29; i32.ne`); si no coincide, retorna `0`.
    2. Para cada índice `i` de `0` a `28`:
      - Lee `c = mem[i]` (`i32.load8_u`).
      - Calcula `t = (((c << 3) | (c >> 5)) ^ (7 * i + 45)) & 0xff` (rotación a la izquierda de 3 bits en 8 bits, seguida de `XOR` con `7 * i + 45`).
      - Acumula `diff |= t ^ mem[0x100 + i]`.

    3. Al finalizar el ciclo, retorna `diff == 0` (`i32.eqz`), es decir `1` si todos los bytes coinciden.

### 2. Invertir la transformación y verificar con el módulo real

Dado que `XOR` y la rotación de bits son operaciones invertibles byte a byte, para cada byte `e = mem[0x100 + i]`:

```text
r = (e ^ (7 * i + 45)) & 0xff
c = ((r >> 3) | (r << 5)) & 0xff
```

Ejecutando la inversión en Python y validando directamente contra `lector.wasm` en Node.js:

```bash
python3 -c "
expected = bytes.fromhex('9f16b9992a2bf475a496c0fb087236ad3e3f08f9224b5675460fa0911a')
flag = ''.join(chr((((e ^ (7*i+45)) & 0xff) >> 3 | ((e ^ (7*i+45)) & 0xff) << 5) & 0xff) for i, e in enumerate(expected))
print(flag)
"
```

```bash
node -e "
const fs = require('fs');
const inst = new WebAssembly.Instance(new WebAssembly.Module(fs.readFileSync('lector.wasm'))).exports;
const test = (s) => {
  const b = new TextEncoder().encode(s);
  new Uint8Array(inst.memory.buffer).set(b, 0);
  return inst.revisar(b.length);
};
console.log('wrong:', test('VDP{otra_cosa_12345678901234}'));
console.log('correct:', test('VDP{lote8_v01_7gtstisq2wrzho}'));
"
```

**Salida observada:**

```text
VDP{lote8_v01_7gtstisq2wrzho}
wrong: 0
correct: 1
```

Al introducir `VDP{lote8_v01_7gtstisq2wrzho}` en `lector.html`, `lector.revisar(29)` devuelve `1` y muestra `Pase aceptado. La puerta está abierta.`

---

## Impacto

- **Acceso físico no autorizado a la sala de tripulación:** cualquier persona con acceso momentáneo a la tableta de la puerta (o a una copia de `lector.html`) puede extraer el pase maestro único en segundos sin conexión ni fuerza bruta.
- **Secreto único y compartido:** al ser un pase idéntico para toda la tripulación y sin expiración, una vez extraído sigue funcionando indefinidamente para cualquiera hasta que se actualice manualmente la tableta.
- **Confianza errónea en WebAssembly como mecanismo de ocultación:** compilar lógica de validación al cliente en `.wasm` no impide la inspección ni la ingeniería inversa.

---

## Remediación sugerida

### Corrección de la causa raíz

1. **Eliminar el secreto compartido y la validación reversible en el cliente:**
  - Nunca almacenar un pase maestro único ni transformaciones reversibles dentro de código distribuido al cliente (`lector.html` / `lector.wasm`).

2. **Validación sin conexión mediante credenciales individuales firmadas asimétricamente:**
  - Emitir a cada miembro de la tripulación un pase individual (por ejemplo, un QR o token firmado con **Ed25519** o **ECDSA** por el servidor central de la aerolínea, con fecha de expiración e identificador de tripulante).
  - La tableta en modo sin conexión solo necesita almacenar la **clave pública** de la aerolínea para verificar la firma digital; aunque alguien inspeccione el WebAssembly, no podrá forjar pases ni extraer claves privadas.

3. **Alternativa si solo existe un PIN/pase local en la tableta:** almacenar únicamente un **hash lento con sal** (por ejemplo, Argon2id) o delegar la verificación en un elemento seguro (*hardware security module* / lector físico de tarjetas) y proteger el navegador en modo kiosco bloqueando la descarga de la página y las herramientas de desarrollo.

### Controles adicionales de defensa en profundidad

1. **Rotación inmediata del pase actual:** invalidar `VDP{lote8_v01_7gtstisq2wrzho}` y migrar a credenciales por persona con registro local de accesos para auditoría.

---

## Referencias

- **CWE-602:** *Client-Side Enforcement of Server-Side Security*
- **CWE-798:** *Use of Hard-coded Credentials*
- **CWE-656:** *Reliance on Security Through Obscurity*
