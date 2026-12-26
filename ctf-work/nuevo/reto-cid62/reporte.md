# Reto cid 62 · Cripto · «Primos de familia: Registro Bambuco» (50 pts)

- **Evento:** CTF Noche Bug-ena de VDP.DO · Grupo AREPATECH
- **Categoría:** Cripto · offline (`k03-jugador.zip`)
- **Regla rota:** los equipos del Registro Bambuco fabrican su par RSA en el primer arranque; las
  llaves públicas son públicas, pero una generación con entropía débil permitió recuperar una llave
  privada solo con datos públicos.
- **Marca / flag:** `VDP{lote8_k03_ruimytjb0ez9cy}`

---

## 01 Resumen

El Registro Bambuco tiene doce equipos RB-200 v1.4 repartidos en doce veredas. Cada equipo generó
su propio par **RSA-2048** en el primer arranque y publicó su llave pública
(`llaves/equipo-01.pem` … `equipo-12.pem`). El mensaje para el equipo 09 está cifrado con su llave
pública usando RSA-OAEP (SHA-1, el valor por defecto de OpenSSL) y quedó en un buzón accesible.

El inventario (`inventario.csv`) delata el problema: los equipos **04 (Los Arrayanes)** y **09
(La Ceibita)** tienen exactamente el mismo instante de primer arranque
(`2026-11-04 10:30:02`). Al generar sus claves en el mismo segundo con la misma fuente de entropía,
**ambos módulos comparten un factor primo `p` de 1024 bits**:

```
n04 = p * q04
n09 = p * q09
g = gcd(n04, n09) = p      (≠ 1, 1024 bits)
```

Con solo las llaves públicas:

1. `gcd(n04, n09)` da `p` directamente.
2. `q = n09 // p` y se verifica `p * q == n09`.
3. Con `e = 65537`, se calcular `d = e⁻¹ mod (p−1)(q−1)` y se reconstruye la llave privada de 09.
4. Se descifra `mensaje-equipo-09.bin` con RSA-OAEP/SHA-1 y aparece el código para abrir el libro
   de nacimientos:

`VDP{lote8_k03_ruimytjb0ez9cy}`

No hace falta adivinar ni probar llaves: es el ataque clásico de **módulos RSA que comparten un
primo** (factorización por GCD entre llaves públicas, tipo *Mining Your Ps and Qs*). El fallo real
no es que las llaves sean públicas, sino que el generador de claves de los equipos usa entropía
débil/determinista (sembrada por la hora de arranque).

## 02 Pasos para reproducir

> Todo es offline con los archivos de `k03-jugador.zip`.

### 1) Leer el inventario e identificar el arranque coincidente

```
equipo 04 — Los Arrayanes — primer_arranque: 2026-11-04 10:30:02
equipo 09 — La Ceibita   — primer_arranque: 2026-11-04 10:30:02
```

### 2) Obtener los módulos y calcular GCDs entre las doce llaves públicas

Con OpenSSL se obtiene el módulo `n` de cada llave pública (el valor de `Modulus=` es el entero en
hexadecimal):

```sh
for f in llaves/equipo-*.pem; do
  echo "$f $(openssl pkey -pubin -in "$f" -noout -modulus | sed 's/^Modulus=//')"
done
```

Y en Python, a partir de los PEM:

```python
from pathlib import Path
from math import gcd
from cryptography.hazmat.primitives import serialization

base = Path("jugador/k03-registro-bambuco")
mods = {}
for f in sorted((base / "llaves").glob("*.pem")):
    k = serialization.load_pem_public_key(f.read_bytes())
    mods[f.stem.replace("equipo-", "")] = k.public_numbers()

for a in mods:
    for b in mods:
        if a < b:
            g = gcd(mods[a].n, mods[b].n)
            if g != 1:
                print(a, b, g.bit_length())
```

Salida relevante:

```
04 09 1024
```

Solo el par 04/09 comparte factor (los demás módulos son coprimos entre sí). El primo compartido
`p` mide **1024 bits**, la mitad de cada módulo de 2048.

### 3) Factorizar la llave del equipo 09 y reconstruir la privada

```python
n09, e = mods["09"].n, mods["09"].e
p = gcd(n09, mods["04"].n)
q = n09 // p
assert p * q == n09
d = pow(e, -1, (p - 1) * (q - 1))
```

### 4) Descifrar el mensaje (RSA-OAEP, SHA-1)

```python
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.asymmetric import rsa, padding

priv = rsa.RSAPrivateNumbers(
    p=p, q=q, d=d, dmp1=d % (p - 1), dmq1=d % (q - 1),
    iqmp=pow(q, -1, p), public_numbers=rsa.RSAPublicNumbers(e=e, n=n09),
).private_key()

c = (base / "mensaje-equipo-09.bin").read_bytes()
pt = priv.decrypt(c, padding.OAEP(
    mgf=padding.MGF1(algorithm=hashes.SHA1()),
    algorithm=hashes.SHA1(), label=None))
print(pt.decode("utf-8"))
```

Resultado:

```
Registro Bambuco. Para el equipo 09, vereda La Ceibita.
Código para abrir el libro de nacimientos:
VDP{lote8_k03_ruimytjb0ez9cy}
```

## 03 Impacto

- **Recuperación de llaves privadas solo con información pública:** quien tenga las llaves públicas
  (publicadas por diseño) puede factorizar `n09` y `n04` con un simple GCD. El mensaje de la central
  al equipo 09 —y cualquier otra comunicación cifrada a 04 o 09— queda legible.
- **Equipos afectados:** al menos los equipos **04 (Los Arrayanes)** y **09 (La Ceibita)**; la causa
  (mismo instante de arranque / misma entropía) es sistemática en los RB-200 v1.4 y puede repetirse
  en cualquier par generado con la misma semilla. Conviene auditar las doce llaves (y las de otros
  registros con el mismo modelo).
- **Datos del registro civil:** los libros de nacimientos y matrimonios, códigos de apertura y
  comunicaciones internas quedan expuestos; permite suplantar a la central o a los equipos.
- **No es un problema de longitud:** RSA-2048 es robusto; el fallo es la **generación de claves**
  con una semilla débil/determinista (probablemente la hora de arranque o un PRNG no criptográfico).

## 04 Remediación sugerida

- **Generar las llaves con un CSPRNG del sistema:** usar `getrandom(2)`/`/dev/urandom` o un TRNG/TPM
  (p. ej. `openssl genpkey -algorithm RSA -pkeyopt rsa_keygen_bits:2048` en el arranque); nunca
  sembrar el generador con la fecha/hora ni con un PRNG propio o determinista. Cada equipo debe
  mezclar entropía única de hardware (serie del equipo + secreto de fábrica) y la del sistema.
- **Detección de primos compartidos en la central:** al registrar/enrolar una llave pública,
  comprobar que su módulo es coprimo con todos los existentes (GCD por pares o *batch GCD*) y
  rechazar/alertar si `gcd != 1`. Revisar periódicamente todo el inventario con el mismo test.
- **Rotar las llaves comprometidas:** regenerar los pares de los equipos 04 y 09 (y de cualquier
  otro afectado tras el escaneo), revocar las públicas antiguas y re-cifrar los mensajes. Suponer
  que todo lo cifrado con esas llaves quedó expuesto.
- **Actualizar el firmware de los RB-200 v1.4:** corregir el generador de claves, publicar una
  versión con arranque aleatorio y pruebas de entropía; sustituir RSA por esquemas modernos
  (p. ej. ECDSA/Ed25519) si es viable.
- **Buenas prácticas:** no reutilizar claves entre equipos, incluir identificador único de
  dispositivo y auditoría de colisiones; documentar el procedimiento de generación y rotación.

## 05 Referencias

- Lenstra, Hughes, Augier, Bos, Kleinjung, Wachter — *Mining Your Ps and Qs: Detection of
  Widespread Weak Keys in Network Devices* (USENIX Security 2012).
- CWE-338: Use of Cryptographically Weak Pseudo-Random Number Generator (PRNG).
- NIST SP 800-56B Rev. 2 (Key Establishment Using Integer Factorization Cryptography) y guía de
  generación de claves RSA de OpenSSL.
