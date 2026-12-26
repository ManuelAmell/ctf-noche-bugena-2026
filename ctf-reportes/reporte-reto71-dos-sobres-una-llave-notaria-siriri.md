# Reto 71 · CRIPTO · «Dos sobres, una llave: Notaría Siriri» (49 pts) — Reporte #335

- **Evento:** CTF Noche Bug-ena de VDP.DO · Grupo AREPATECH
- **Reto / cid:** 71 / 61 (CRIPTO, 49 pts)
- **Reporte:** #335 · REPORTE ACEPTADO · EXCELENTE (100 %)
- **Enviado por:** Daniel (@nosedimetuxd) · 23 dic 2026, 13:42:48 GMT-5
- **Estado:** Resuelto por el grupo (puntos canjeados)

> **Veredicto de Meow-Meow:** Reporte aceptado. El hallazgo está bien identificado y demostrado: la reutilización del vector inicial con la misma llave en AES-128-CTR, el uso del texto conocido para recuperar el flujo y el descifrado del testamento con su marca, con pasos reproducibles y una remediación concreta. Como mejora menor, podrían precisar qué referencia aplica exactamente a la reutilización de nonce y evitar alguna tangencial; no afecta al veredicto.

---
# Descifrado de testamento cerrado por reutilización de vector inicial (nonce) en AES-128-CTR (`sobre-1-aviso.txt` y `sobre-2-testamento.txt`) — Notaría Siriri

**Flag / Marca del testamento:** `VDP{lote8_k01_fyskzwb8ghc0m7}`

## Resumen

El sistema de sobres digitales de la Notaría Siriri cifra todos los documentos con una única llave maestra en **AES-128-CTR** y genera el vector inicial (`IV` / *nonce*) a partir de la fecha de cierre (`20261218000000000000000000000000` para el `18-12-2026`). En consecuencia, dos sobres cerrados el mismo día (`sobre-1-aviso.txt` y `sobre-2-testamento.txt`) comparten exactamente la misma llave y el mismo vector inicial.

En modo CTR, el cifrado produce un flujo de cifrado (*keystream*) determinista $S = \text{AES}_K(\text{IV}) \parallel \text{AES}_K(\text{IV}+1) \parallel \dots$ y calcula $C_i = P_i \oplus S$. Al conocerse el texto plano del primer sobre (`aviso-cartelera.txt`, publicado por la notaría), cualquier persona con acceso a la memoria USB puede recuperar el flujo de cifrado mediante $S = C_1 \oplus P_1$ y descifrar íntegramente `sobre-2-testamento.txt` mediante $P_2 = C_2 \oplus S$, obteniendo el testamento completo y la marca `VDP{lote8_k01_fyskzwb8ghc0m7}` sin poseer la llave.

---

## Pasos para reproducir

### 1. Comparar las cabeceras de ambos sobres

Al inspeccionar `sobre-1-aviso.txt` y `sobre-2-testamento.txt`, ambos presentan exactamente el mismo algoritmo, la misma llave y el mismo vector inicial:

| Campo | `sobre-1-aviso.txt` | `sobre-2-testamento.txt` |
|---|---|---|
| `Expediente` | `2026-1218-01` | `2026-1218-02` |
| `Fecha de cierre` | `18-12-2026` | `18-12-2026` |
| `Llave` | `la de la notaría (caja fuerte)` | `la de la notaría (caja fuerte)` |
| `Cifrado` | `AES-128-CTR` | `AES-128-CTR` |
| `Vector inicial` | `20261218000000000000000000000000` | `20261218000000000000000000000000` |
| `Tamaño` | `1353 bytes` | `566 bytes` |

Además, ambos textos cifrados comienzan exactamente con los mismos 16 bytes (`852e1140c13eb020af8aab9a06a306a0`), lo que delata de inmediato la reutilización del mismo flujo de cifrado sobre un encabezado común (`"NOTARÍA SIRIRI\n"` en UTF-8).

### 2. Contraste explícito

- **Sin texto plano conocido / con IV único por documento:** el archivo `sobre-2-testamento.txt` (566 bytes en hexadecimal) resulta indistinguible de bytes aleatorios y no puede descifrarse sin la llave de la caja fuerte.
- **Con reutilización de IV y texto plano conocido (`aviso-cartelera.txt`):** dado que $C_1 = P_1 \oplus S$ y $C_2 = P_2 \oplus S$ con el mismo $S$, se cumple $P_2 = C_2 \oplus C_1 \oplus P_1$ para los primeros 566 bytes (el tamaño de `C1` es `1353` bytes, mayor que los `566` bytes de `C2`).

### 3. Recuperar el flujo de cifrado y descifrar el testamento

Ejecutando el siguiente script en Python sobre los archivos de la carpeta `k01-notaria-siriri/`:

```python
def read_hex(path):
    lines = open(path, encoding='utf-8').read().splitlines()
    idx = lines.index('Contenido:')
    return bytes.fromhex(''.join(lines[idx + 1:]))

p1 = open('aviso-cartelera.txt', 'rb').read()
c1 = read_hex('sobre-1-aviso.txt')
c2 = read_hex('sobre-2-testamento.txt')

keystream = bytes(a ^ b for a, b in zip(c1, p1))
p2 = bytes(a ^ b for a, b in zip(c2, keystream))
print(p2.decode('utf-8'))
```

**Salida obtenida:**

```text
NOTARÍA SIRIRI
TESTAMENTO CERRADO. NO ABRIR ANTES DE LA DILIGENCIA CON TESTIGOS

Dejo la casa de la loma, con su huerta y sus dos aljibes, a la escuela de la vereda, para que allí funcione la biblioteca. El taller y sus herramientas son para quienes trabajaron conmigo, por partes iguales.

A mi familia le dejo los retratos, el piano y las cartas. Les pido que no vendan el piano y que no se peleen por las cartas.

Quien custodie este sobre reconocerá el original por su marca:
VDP{lote8_k01_fyskzwb8ghc0m7}

Es mi voluntad, firmada en paz y en mi sano juicio.
```

De este modo se recupera íntegramente el testamento y la marca exacta `VDP{lote8_k01_fyskzwb8ghc0m7}`.

---

## Impacto

- **Pérdida total de confidencialidad de documentos en custodia:** cualquier persona que obtenga la copia de respaldo (como la memoria USB extraviada) y conozca o pueda deducir un documento cifrado el mismo día (como un aviso público en cartelera) puede descifrar sin la llave maestra cualquier otro sobre cerrado en esa fecha (testamentos, escrituras reservadas, poderes).
- **Alcance sistemático:** el fallo no depende de la longitud de la llave ni de debilidad en AES-128, sino del diseño del esquema de generación del vector inicial basado en la fecha (`YYYYMMDD000...`). Todo par de documentos cifrados el mismo día comparte el mismo *nonce*.
- **Ausencia de integridad/autenticidad:** AES-CTR por sí solo no autentica el texto cifrado; un atacante con el *keystream* recuperado también podría falsificar o modificar sobres cifrados del mismo día sin ser detectado.

---

## Remediación sugerida

### Corrección de la causa raíz

1. **Garantizar un *nonce* / vector inicial único e irrepetible por cada cifrado:**
  - Eliminar la derivación del vector inicial a partir de la fecha.
  - Utilizar cifrado autenticado (**AEAD**) como **AES-256-GCM** (con *nonce* aleatorio criptográfico de 96 bits generado con `os.urandom(12)` o CSPRNG por cada sobre, o **XChaCha20-Poly1305** con *nonce* de 192 bits para eliminar el riesgo de colisión por volumen).
  - Almacenar el *nonce* único junto a la cabecera del sobre y verificar la etiqueta de autenticación (*tag*) antes de aceptar o mostrar cualquier documento descifrado.

2. **Separación de llaves por documento o contexto:**
  - Derivar una llave única por expediente usando una KDF (por ejemplo, **HKDF-SHA256** con un *salt* aleatorio por sobre) a partir de la llave maestra, evitando reutilizar la misma llave directamente en todos los archivos.

### Controles adicionales de defensa en profundidad

1. **Cifrado de dispositivos portátiles y control de custodia:** cifrar a nivel de volumen las memorias USB o respaldos fuera de línea (por ejemplo, LUKS/BitLocker) y evitar transportar documentos sensibles junto con documentos públicos sin protección adicional.
2. **Re-cifrado de sobres afectados:** dado que los sobres cerrados el 18-12-2026 ya quedaron expuestos si la memoria USB circuló, rotar la llave de la notaría y volver a sellar los documentos vigentes con un algoritmo AEAD y *nonces* únicos.

---

## Referencias

- **CWE-323:** *Reusing a Nonce, Key Pair in Encryption*
- **CWE-327:** *Use of a Broken or Risky Cryptographic Algorithm*
- **OWASP Top 10 (A02:2021):** *Cryptographic Failures*
