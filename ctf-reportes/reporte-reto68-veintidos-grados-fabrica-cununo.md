# Reto 68 · REVERSING · «Veintidós grados: Fábrica Cununo» (41 pts) — Reporte #318

- **Evento:** CTF Noche Bug-ena de VDP.DO · Grupo AREPATECH
- **Reto / cid:** 68 / 90 (REVERSING, 41 pts)
- **Reporte:** #318 · REPORTE ACEPTADO · EXCELENTE (100 %)
- **Enviado por:** Daniel (@nosedimetuxd) · 23 dic 2026, 10:25:15 GMT-5
- **Estado:** Resuelto por el grupo (puntos canjeados)

> **Veredicto de Meow-Meow:** Buen trabajo: el reporte identifica la partición protegida desde la cabecera, explica cómo el relleno de ceros deja la llave repetida a la vista, descifra la partición y llega a la clave de servicio, con causa, impacto y remediación bien desarrollados. Como mejora menor, revisen la vista hexadecimal del paso 2: el bloque de 12 bytes que muestran aparece desplazado respecto a la llave que extrae el script del paso 3, así que conviene alinear ambos para que no haya duda al reproducirlo.

---
# Recuperación de clave de servicio por cifrado XOR de clave repetida sobre relleno conocido (`cununo-t22-2.4.1.bin`) — Fábrica Cununo

**Flag / Clave de servicio:** `VDP{lote8_v04_nkpwujstgzen52}`

## Resumen

La imagen de actualización pública del termostato Cununo T-22 (`cununo-t22-2.4.1.bin`, versión `2.4.1`, 98.304 bytes) incluye dos particiones descritas en `formato.txt`: `sistema` (abierta, `prot=0`) y `ajustes` (protegida, `prot=1`). Aunque el fabricante afirma que los ajustes de fábrica van cifrados con una llave secreta de 96 bits (12 bytes), la protección implementada es un **XOR con clave repetida de 12 bytes** aplicado directamente sobre el contenido y su relleno final (`0x00`).

Dado que `formato.txt` documenta que ambas particiones colocan su contenido al inicio y rellenan el espacio restante de la misma forma (`0x00`, visible al final de la partición abierta `sistema`), el relleno al final de `ajustes` queda cifrado como `0x00 ^ llave = llave`. Esto expone directamente la llave completa de 96 bits (`5beb33ce2741c6fd376aac86`) sin necesidad de fuerza bruta, permitiendo descifrar la partición `ajustes` y recuperar la clave de servicio compartida (`VDP{lote8_v04_nkpwujstgzen52}`).

---

## Pasos para reproducir

### 1. Analizar la cabecera y la tabla de particiones de `cununo-t22-2.4.1.bin`

Siguiendo la especificación de `formato.txt` (enteros little-endian de 4 bytes), se inspecciona la cabecera (`0x00`–`0x3F`) y la tabla de particiones (`0x40` en adelante):

- **Cabecera:**
  - `0x00`: `CUNUNO\x00\x00`
  - `0x08`: `Cununo T-22`
  - `0x18`: `2.4.1`
  - `0x20`: Tamaño total `98304` (`0x18000`) bytes
  - `0x24`: Cantidad de particiones `2`
  - `0x28`: CRC-32 desde `0x1000` hasta el final = `0xdce649b5`

- **Tabla de particiones:**
  - **Partición 0 (`sistema`):** inicio `0x1000`, tamaño `0xf000` (61.440 bytes), `prot = 0` (abierta).
  - **Partición 1 (`ajustes`):** inicio `0x10000`, tamaño `0x8000` (32.768 bytes), `prot = 1` (protegida).

### 2. Contraste explícito entre la partición abierta (`sistema`) y la protegida (`ajustes`)

Al comparar el inicio y el final de ambas particiones:

- **Comportamiento normal/abierto (`sistema`, `0x1000`–`0xFFFF`):**
  - Los primeros 2.370 bytes contienen texto legible (`CUNUNO T-22\nTEXTOS DE LA PANTALLA, VERSIÓN 2.4.1...`) y la tabla del sensor desde el desplazamiento `0x800` de la partición.
  - Los últimos 59.070 bytes están rellenos exclusivamente con `0x00`.

- **Comportamiento en la partición protegida (`ajustes`, `0x10000`–`0x17FFF`):**
  - Los primeros bytes aparecen ilegibles (`78 cb 70 bb 49 34 a8 92 17 3e 81 b4...`).
  - Sin embargo, en lugar de mostrar bytes aleatorios o pseudoaleatorios al final de la partición (donde el relleno también es `0x00`), los últimos bytes repiten exactamente un patrón periódico de **12 bytes (96 bits)**:
    ```text
    27 41 c6 fd 37 6a ac 86 5b eb 33 ce  27 41 c6 fd 37 6a ac 86 5b eb 33 ce ...
    ```

### 3. Extraer la llave de 96 bits desde el relleno y descifrar `ajustes`

Alineando el bloque repetido a un desplazamiento múltiplo de 12 respecto al inicio de `ajustes` (por ejemplo, `offset = 32736`, múltiplo de 12 dentro de los 32.768 bytes):

```python
import struct, zlib

data = open('cununo-t22-2.4.1.bin', 'rb').read()
ajustes = data[0x10000:0x18000]

# Extraer los 12 bytes alineados a múltiplo de 12 en la zona de relleno final
start_off = (len(ajustes) - 24) // 12 * 12
key = ajustes[start_off:start_off + 12]
print('Llave (96 bits):', key.hex())  # 5beb33ce2741c6fd376aac86

# Descifrar la partición aplicando XOR byte a byte con la llave repetida
dec = bytes(b ^ key[i % 12] for i, b in enumerate(ajustes))
print(dec.rstrip(b'\x00').decode('utf-8'))
```

La salida completa descifrada muestra la configuración de fábrica (639 bytes de texto seguidos de 32.129 bytes `0x00`):

```ini
# Cununo T-22, versión 2.4.1
# Ajustes de fábrica. Se graban iguales en todos los termostatos que salen de la línea.

[pantalla]
idioma = español
unidad = Celsius
brillo = 60

[temperatura]
minima = 16
maxima = 30
al_encender = 22
margen = 0.5

[horario]
encender = 06:30
apagar = 19:00
festivos = no

[red]
nombre = cununo-t22
actualizaciones = descargas.cununo.example
revisar_cada_horas = 24

[servicio]
usuario = tecnico
# La clave de servicio va escrita con el número ASCII de cada letra, empezando por la última.
clave = 125 50 53 110 101 122 103 116 115 106 117 119 112 107 110 95 52 48 118 95 56 101 116 111 108 123 80 68 86
```

### 4. Decodificar la clave de servicio

Invirtiendo la lista de códigos ASCII decimales en `[servicio].clave`:

```python
nums = [125, 50, 53, 110, 101, 122, 103, 116, 115, 106, 117, 119, 112, 107, 110, 95, 52, 48, 118, 95, 56, 101, 116, 111, 108, 123, 80, 68, 86]
flag = ''.join(chr(x) for x in reversed(nums))
print(flag)  # VDP{lote8_v04_nkpwujstgzen52}
```

Se obtiene la marca exacta: `VDP{lote8_v04_nkpwujstgzen52}`.

---

## Impacto

- **Acceso no autorizado al menú de servicio en todos los termostatos T-22:** cualquier persona que descargue la actualización pública `2.4.1` desde el sitio web de Fábrica Cununo puede descifrar la partición `ajustes` en segundos y obtener la clave del usuario `tecnico`.
- **Alcance global por secreto único de fábrica:** el comentario del archivo confirma que los ajustes de fábrica (incluida la clave de servicio) se graban idénticos en toda la línea de producción. Quien obtenga la clave puede entrar al menú técnico de cualquier T-22 en oficinas, colegios o consultorios para alterar los límites de temperatura (`minima`, `maxima`), silenciar avisos críticos o reiniciar los equipos.
- **Falsa sensación de seguridad:** el uso de XOR repetido sobre relleno predecible (`0x00`) anula por completo la longitud nominal de la llave (96 bits) mediante un ataque trivial de texto plano conocido (*known-plaintext attack*).

---

## Remediación sugerida

### Corrección de la causa raíz

1. **Reemplazar el XOR de clave repetida por cifrado autenticado moderno (AEAD):**
  - Si una partición de actualización debe permanecer confidencial, cifrarla con un algoritmo estándar como **AES-GCM** o **ChaCha20-Poly1305** usando un **nonce único por imagen** y una clave que no se derive ni se exponga por repetición sobre relleno conocido.

2. **No incluir claves maestras compartidas ni credenciales en imágenes públicas:**
  - Eliminar la clave de servicio global del archivo de ajustes de fábrica.
  - Si el menú técnico requiere autenticación local, almacenar únicamente un **hash con sal y factor de costo adecuado** (por ejemplo, Argon2id o PBKDF2) o generar credenciales únicas por dispositivo durante el aprovisionamiento, nunca en texto plano ni en archivos de firmware descargables públicamente.

### Controles adicionales de defensa en profundidad

1. **Firma digital de las imágenes de actualización:**
  - Sustituir o complementar el CRC-32 de la cabecera (que solo detecta corrupción accidental, no manipulación) con una **firma criptográfica asimétrica** (Ed25519/ECDSA) verificada por el gestor de arranque del termostato antes de aplicar cualquier actualización.

2. **Relleno aleatorio o cifrado por tamaño exacto:**
  - Evitar rellenar particiones con bytes constantes antes de cifrar y cifrar únicamente la longitud real del contenido autenticado.

---

## Referencias

- **CWE-327:** *Use of a Broken or Risky Cryptographic Algorithm*
- **CWE-798:** *Use of Hard-coded Credentials*
- **CWE-312:** *Cleartext Storage of Sensitive Information*
- **OWASP Top 10 (A02:2021):** *Cryptographic Failures*
