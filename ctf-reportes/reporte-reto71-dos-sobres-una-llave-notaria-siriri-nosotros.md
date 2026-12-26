# Reto cid 61 · Cripto · «Dos sobres, una llave: Notaría Siriri» (50 pts)

- **Evento:** CTF Noche Bug-ena de VDP.DO · Grupo AREPATECH
- **Categoría:** Cripto · offline (solo archivos `k01-jugador.zip`)
- **Regla rota:** los sobres digitales de la Notaría Siriri solo deben poder leerse con la llave
  de la caja fuerte; el testamento cerrado no puede leerse hasta la diligencia con testigos.
- **Marca / flag:** `VDP{lote8_k01_fyskzwb8ghc0m7}`
- **Nota:** resuelto de forma independiente por nuestro lado; Daniel (@nosedimetuxd) envió el
  reporte **#335** a las 13:42 (Excelente 100 %) mientras trabajábamos. No se envió duplicado.

---

## 01 Resumen

La Notaría Siriri cifra sus documentos con **AES-128-CTR** usando **la misma llave para todos los
sobres** y un **IV fijo** (`20261218000000000000000000000000`, derivado de la fecha 18-12-2026).
Los dos sobres del incidente (`sobre-1-aviso.txt` y `sobre-2-testamento.txt`) se cerraron el mismo
día con ese mismo par llave/IV, por lo que **comparten exactamente el mismo keystream**.

Además, el contenido del sobre 1 es **byte a byte igual** al archivo público `aviso-cartelera.txt`
(lo dice el propio `LEEME.md`). Eso da un **par texto plano / texto cifrado conocido**:

```
keystream = C1 XOR P1            (P1 = aviso-cartelera.txt)
P2        = C2 XOR keystream     (testamento)
```

Al aplicar la operación, el testamento se lee completo en UTF-8 y aparece la marca:

`VDP{lote8_k01_fyskzwb8ghc0m7}`

Es el clásico fallo de **reutilización de keystream / two-time pad** en un cifrado de flujo
(AES-CTR): con el mismo nonce y llave, XORear dos cifrados elimina la clave. La primera prueba es
directa: los 16 primeros bytes de ambos cifrados son idénticos porque los dos documentos empiezan
con `NOTARÍA SIRIRI\n` (16 bytes).

## 02 Pasos para reproducir

> Todo se hace sin conexión con `k01-jugador.zip`. Script: `resolver.py`.

### 1) Leer los sobres y separar cabecera / contenido hex

```
sobre-1-aviso.txt:
  Expediente: 2026-1218-01
  Cifrado: AES-128-CTR
  Vector inicial: 20261218000000000000000000000000
  Tamaño: 1353 bytes

sobre-2-testamento.txt:
  Expediente: 2026-1218-02
  Cifrado: AES-128-CTR
  Vector inicial: 20261218000000000000000000000000
  Tamaño: 566 bytes
```

(nótese que **IV es idéntico** en ambos sobres). El contenido es hexadecimal, sin contar espacios
ni saltos de línea; se toman exactamente `2 × Tamaño` dígitos hex.

### 2) Verificar que P1 es conocido

```
sha256 / compara bytes:
  aviso-cartelera.txt  ==  texto plano del sobre 1  (1353 bytes, byte a byte)
```

Los 16 primeros bytes del plaintext son `NOTAR\xc3\x8dA SIRIRI\n` y los 16 primeros bytes de
`C1` y `C2` coinciden (`852e1140c13eb020af8aab9a06a306a0`): keystream reutilizado.

### 3) Recuperar el keystream y descifrar el sobre 2

```python
import re, pathlib

def load(path):
    t = pathlib.Path(path).read_text()
    head, body = t.split("Contenido:", 1)
    size = int(re.search(r"Tamaño:\s*(\d+)", head).group(1))
    hx = re.sub(r"[^0-9a-fA-F]", "", body).lower()
    return bytes.fromhex(hx[: size * 2])

c1 = load("sobre-1-aviso.txt")
c2 = load("sobre-2-testamento.txt")
p1 = pathlib.Path("aviso-cartelera.txt").read_bytes()

ks = bytes(a ^ b for a, b in zip(c1, p1))
p2 = bytes(a ^ b for a, b in zip(c2, ks[: len(c2)]))
print(p2.decode("utf-8"))
```

### 4) Resultado

```
NOTARÍA SIRIRI
TESTAMENTO CERRADO. NO ABRIR ANTES DE LA DILIGENCIA CON TESTIGOS

Dejo la casa de la loma, con su huerta y sus dos aljibes, a la escuela de la vereda...
...
Quien custodie este sobre reconocerá el original por su marca:
VDP{lote8_k01_fyskzwb8ghc0m7}
```

## 03 Impacto

- **Pérdida total de confidencialidad de todos los sobres de la notaría:** con la misma llave para
  todos y un IV fijo reutilizado, dos sobres del mismo día comparten keystream; si se conoce (o se
  publica) el texto plano de uno —como aquí ocurre con el aviso de la cartelera— cualquier otro
  sobre se descifra sin la llave.
- **Secreto profesional y testamentos:** el testamento cerrado queda legible antes de la diligencia
  con testigos, con datos de herederos y bienes; también se expondrían escrituras y documentos
  custodiados.
- **Basta un sobre conocido:** la llave de flujo no cambia con el documento; un aviso público igual
  al contenido del sobre 1 compromete a todos los demás.

## 04 Remediación sugerida

- **Nunca reutilizar nonce/IV con la misma llave en AES-CTR:** generar un **nonce aleatorio único**
  de 96 bits (o 128 bits) por documento, guardarlo junto al cifrado y controlar que no se repita
  (contador persistente por llave si se usa numérico).
- **Cambiar a cifrado autenticado:** usar **AES-128-GCM** (AEAD) con nonce único por mensaje; así se
  protege también integridad y autenticidad. Si se mantiene CTR, añadir MAC (AES-CBC + HMAC o
  Encrypt-then-MAC) y verificar antes de descifrar.
- **Rotar la llave de la notaría** y **volver a cifrar** todos los sobres afectados con el nuevo
  esquema; destruir los IV/cifrados antiguos.
- **Separar el conocimiento del contenido:** no publicar versiones idénticas de documentos que van
  dentro de sobres; tratar los IV y metadatos del sobre como material sensible.
- **Gestión de llaves:** considerar una clave por documento derivada con HKDF desde una clave maestra
  + identificador único, y almacenar el IV junto al sobre.

## 05 Referencias

- NIST SP 800-38A / SP 800-38D (modos de operación, AES-CTR, AES-GCM).
- CWE-329 (Not Using a Random IV with CBC/CTR Mode), CWE-323 (Reusing a Nonce/Key Pair in
  Encryption), CWE-1204 (Generation of Weak IV for Cryptographic Operation).
- OWASP Cryptographic Storage Cheat Sheet.
