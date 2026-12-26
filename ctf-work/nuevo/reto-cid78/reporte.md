# Reto cid 78 · Cripto · «Ni en mil años: Mensajería Pasillo» (50 pts)

- **Evento:** CTF Noche Bug-ena de VDP.DO · Grupo AREPATECH
- **Categoría:** Cripto · offline (`k05-jugador.zip`)
- **Regla rota:** la nota sellada de la guía (casillero y clave) solo debería leerla la oficina con su
  llave privada; sin la privada, se recuperó el mensaje completo.
- **Marca / flag:** `VDP{lote8_k05_at85qjjm1oh2q3}`

---

## 01 Resumen

La oficina publica una llave RSA de **3072 bits** con exponente **e = 3** y los remitentes sellan la
nota con el programa `sellar.py`. El programa **no usa relleno (padding)**: convierte el texto UTF-8
directamente en un entero grande (`int.from_bytes(..., "big")`) y calcula:

`sello = m^e mod n = m^3 mod n`

La nota es corta (el entero `m` ocupa unos 65 bytes, ~519 bits), por lo que **m³ ≈ 2^1556 es mucho
menor que n (3072 bits)**: no hay reducción modular y el sello es exactamente el cubo del mensaje.
Basta calcular la **raíz cúbica entera** del número sellado para recuperar la nota sin la llave
privada:

```
m = icbrt(sello)      # m³ == sello exacto
```

El resultado es:

`Casillero 14 de la terminal. Clave: VDP{lote8_k05_at85qjjm1oh2q3}`

Es el ataque clásico a **RSA de libro de texto (textbook RSA)** con exponente pequeño y sin OAEP:
si el mensaje es corto (`m < n^(1/e)`), el cifrado no oculta el mensaje (raíz e-ésima exacta).

## 02 Pasos para reproducir

> Todo offline con los archivos de `k05-jugador.zip`.

### 1) Leer la llave y la nota sellada

`llave-oficina.txt`: `Tipo: RSA de 3072 bits`, `e: 3`, `n: <hex de 3072 bits>`.

`guia-20418.txt`: el número `Nota sellada` está en hexadecimal y ocupa ~1556 bits.

### 2) Comprobar que es RSA sin padding con e=3

En `sellar.py`:

```python
def sellar(nota, n, e):
    m = int.from_bytes(nota.encode("utf-8"), "big")
    if m >= n:
        raise ValueError("la nota es muy larga")
    return pow(m, e, n)
```

No hay OAEP ni ningún esquema de relleno; `pow(m, 3, n)`.

### 3) Calcular la raíz cúbica entera del sello

```python
import re
from pathlib import Path

t = Path("guia-20418.txt").read_text()
c = int(re.sub(r"[^0-9a-fA-F]", "", t.split("Nota sellada:", 1)[1]), 16)

def icbrt(x):
    lo, hi = 0, 1 << ((x.bit_length() + 2) // 3)
    while lo < hi:
        mid = (lo + hi + 1) // 2
        if mid ** 3 <= x:
            lo = mid
        else:
            hi = mid - 1
    return lo

m = icbrt(c)
assert m ** 3 == c          # raíz exacta: no hubo reducción módulo n
print(m.to_bytes((m.bit_length() + 7) // 8, "big").decode())
```

Salida:

```
Casillero 14 de la terminal. Clave: VDP{lote8_k05_at85qjjm1oh2q3}
```

## 03 Impacto

- **Cualquiera con la foto de la guía lee la nota reservada:** no hace falta la llave privada ni
  romper RSA-3072; el sello no protege nada con e=3 y un mensaje corto sin relleno.
- **Exposición de la clave del casillero y del casillero:** quien fotografió la guía (o la vea
  después) puede ir al casillero 14 y abrirlo; el paquete reservado (valor declarado $18.000.000)
  queda expuesto a robo.
- **Falla sistemática en todos los envíos:** todas las notas de la empresa usan la misma llave
  pública (e=3, sin padding). Cualquier guía fotografiada, reenviada o tirada permite recuperar su
  contenido; un atacante puede recolectar muchos envíos.
- **Textbook RSA con exponente pequeño** es vulnerable incluso con módulos grandes y correctos;
  el tamaño de n no ayuda si m³ < n.

## 04 Remediación sugerida

- **Usar relleno OAEP (RSA-OAEP, SHA-256) para sellar:** `openssl pkeyutl -encrypt -pubin -inkey
  oficina.pem -pkeyopt rsa_padding_mode:oaep` o `cryptography` `padding.OAEP`. OAEP aleatoriza el
  mensaje y hace inviable la raíz e-ésima.
- **Usar exponente e = 65537** (estándar) en lugar de e=3, y nunca cifrar texto directo con RSA
  (textbook RSA). Para mensajes generales, mejor **cifrado híbrido** (clave simétrica efímera +
  AEAD como AES-GCM, cifrando la clave con RSA-OAEP o ECIES).
- **Rotar la llave de la oficina** (y re-sellar o reemitir las notas) tras el incidente; cambiar
  el casillero/clave expuestos.
- **Revisar el software de sellado** (`sellar.py`) para que use una librería criptográfica estándar
  con padding y que rechace mensajes sin protección; añadir pruebas que detecten `e` pequeño/no
  relleno.
- **Proceso:** no entregar guías con la nota legible en papel abierto a terceros; si se fotografía
  o pierde, considerarla comprometida.

## 05 Referencias

- CWE-780: Use of RSA Algorithm without OAEP.
- CWE-327: Use of a Broken or Risky Cryptographic Algorithm.
- PKCS #1 v2.2 / RFC 8017 (RSA-OAEP) y NIST SP 800-56B Rev. 2.
- Boneh, *Twenty Years of Attacks on the RSA Cryptosystem* (textbook RSA y exponente pequeño).
