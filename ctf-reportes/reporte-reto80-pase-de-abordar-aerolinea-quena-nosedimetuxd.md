# Reto cid 87 · Reversing · «Pase de abordar: Aerolínea Quena» (50 pts)

- **Evento:** CTF Noche Bug-ena de VDP.DO · Grupo AREPATECH
- **Categoría:** Reversing · offline (`lector.html` + `lector.wasm`)
- **Regla rota:** la sala de tripulación exige un pase único que la tableta valida sin conexión; el
  lector pasó a WebAssembly, pero seguía siendo inspeccionable: el pase está embebido y es reversible.
- **Marca / flag:** `VDP{lote8_v01_7gtstisq2wrzho}`
- **Nota:** resuelto en paralelo por nuestro lado; Daniel (@nosedimetuxd) envió el reporte **#378** a
  las 18:06 (Excelente 100 %). No se envió duplicado.

---

## 01 Resumen

`lector.html` embebe `lector.wasm` (base64) y, al pulsar «Abrir», pasa el texto introducido (UTF-8,
trim, máx. 200 bytes) a la memoria wasm y llama a `revisar(len)`. La pestaña «fuentes» del navegador
(o `base64 -d` sobre el bloque del HTML) muestra el módulo completo.

El módulo wasm exporta `memory` (1 página) y una única función `revisar(i32) -> i32` que:

1. Exige `len == 29` (si no, devuelve 0).
2. Recorre los 29 bytes de entrada y acumula un XOR con la tabla de 29 bytes guardada en memoria en
   el offset `0x100` (segmento de datos):
   `acc |= (rol8(x[i], 3) ^ ((7*i + 45) & 0xff)) ^ esperado[i]`
   donde `rol8(x,3) = (x<<3 | x>>5) & 0xff`.
3. Devuelve `1` si y solo si `acc == 0`.

Por tanto, byte a byte:

```
entrada[i] = ror8(esperado[i] ^ ((7*i + 45) & 0xff), 3)
```

Aplicando la inversa a los 29 bytes de la tabla se obtiene el pase:

`VDP{lote8_v01_7gtstisq2wrzho}`

Verificado ejecutando el wasm real con Node: `revisar(29)` devuelve **1**.

## 02 Pasos para reproducir

> Todo con los archivos de `v01-jugador.zip`, sin conexión.

### 1) Extraer el wasm del HTML

```sh
# el bloque base64 está en el <script> de lector.html (const archivo = Uint8Array.from(atob(`...`)))
# o se usa directamente el archivo suelto lector.wasm
```

### 2) Revisar la tabla de datos y la lógica de `revisar`

El segmento de datos (section `0x0b`) define 29 bytes en el offset `0x100`:

```
9f 16 b9 99 2a 2b f4 75 a4 96 c0 fb 08 72 36 ad 3e 3f 08 f9 22 4b 56 75 46 0f a0 91 1a
```

Al desensamblar la función (o mirar las instrucciones en las fuentes de la consola) se lee:

```
if (arg0 != 29) return 0;
let acc = 0, i = 0;
loop:
  x = load8_u(0 + i);              // input[i]
  r = (x << 3) | (x >> 5);          // rol8(x, 3)
  acc |= ((r ^ (7*i + 45)) & 0xff) ^ load8_u(0x100 + i);
  i += 1;
  if (i < 29) br loop;
return acc == 0;                    // 1 si el pase coincide
```

### 3) Invertir y obtener el pase

```python
exp = bytes.fromhex("9f16b9992a2bf475a496c0fb087236ad3e3f08f9224b5675460fa0911a")
out = bytearray()
for i, e in enumerate(exp):
    t = e ^ ((7 * i + 45) & 0xff)
    out.append(((t >> 3) | (t << 5)) & 0xff)   # ror8(t, 3)
print(bytes(out).decode())   # VDP{lote8_v01_7gtstisq2wrzho}
```

### 4) Validar contra el wasm real

```js
const inst = new WebAssembly.Instance(new WebAssembly.Module(require('fs').readFileSync('lector.wasm')));
const b = Buffer.from('VDP{lote8_v01_7gtstisq2wrzho}', 'utf8');
new Uint8Array(inst.exports.memory.buffer).set(b, 0);
console.log(inst.exports.revisar(b.length));   // 1 -> "Pase aceptado"
```

## 03 Impacto

- **El pase de tripulación queda expuesto a cualquiera que guarde la página:** WebAssembly es código
  del cliente; el binario, la tabla de datos y la función de comparación son lectura pública. La
  «compilación» no aporta confidencialidad (solo oscuridad trivial).
- **Acceso no autorizado a la sala reservada:** el pase es único para toda la tripulación; quien lo
  recupere abre la puerta sin credenciales personales, y el secreto está embebido en todas las
  copias del lector (cualquier tableta/firmware filtrado lo contiene).
- **Robo de credenciales estático:** un atacante con el HTML guardado no necesita la tableta ni
  conexión; el propio lector sirve de oráculo/referencia para invertir la comprobación.
- **Riesgo secundario:** si el pase se reutiliza en otros sistemas internos, su filtración permite
  escalar accesos dentro de la aerolínea.

## 04 Remediación sugerida

- **No usar secretos estáticos embebidos en cliente:** ningún pase o clave compartida debe vivir en
  HTML/WASM/JS; todo lo que el cliente puede ejecutar es inspeccionable. La validación de acceso debe
  vivir en servidor o en hardware seguro.
- **Si la tableta debe trabajar sin conexión:** usar **credenciales por dispositivo/persona** con
  criptografía asimétrica (la tableta guarda solo la clave pública; cada tripulante presenta una
  firma de un solo uso o un dispositivo seguro/TPM), o un esquema **challenge-response** con nonce y
  almacenamiento seguro (SE/Keystore), nunca un pase compartido verificable offline en claro.
- **Ofuscación no es seguridad:** WebAssembly no protege secretos; si se usa para tamper-resistance,
  combinar con medidas reales (attestation, firma del binario, cifrado con clave en hardware).
- **Rotar el pase actual** y auditar accesos; asumir la sala comprometida.
- **Detección y límites:** registrar intentos fallidos/uso anómalo en la puerta, limitar intentos por
  ventana temporal y alertar; no permitir que el mismo pase abra desde ubicaciones/horarios raros.

## 05 Referencias

- CWE-798: Use of Hard-coded Credentials.
- CWE-656: Reliance on Security Through Obscurity.
- Especificación WebAssembly: formato binario, secciones de código/datos y la instrucción de carga
  `i32.load8_u`.
- OWASP: Credential Storage Cheat Sheet / Client-Side Storage.
