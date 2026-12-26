# Reto cid 62 — Primos de familia: Registro Bambuco (Cripto · 50 pts)

**Marca encontrada:** `VDP{lote8_k03_ruimytjb0ez9cy}`

## 01 Resumen

El Registro Bambuco opera doce equipos del mismo modelo (RB-200, versión 1.4). Cada equipo
genera, en su primer arranque, un par de llaves RSA de 2048 bits y publica la parte pública.
La central cifró un mensaje para el equipo 09 con la llave **pública** de ese equipo (RSA-OAEP
con SHA-1) y dejó el resultado en un buzón de lectura abierta.

La premisa del proveedor —«una llave de 2048 bits no la rompe nadie»— es cierta solo si cada
llave se genera con suficiente aleatoriedad. No es el caso aquí. Dos equipos generaron sus
llaves **compartiendo uno de sus dos factores primos**: el equipo 09 y el equipo 04 reutilizan
el mismo primo de 1024 bits. Cuando dos módulos RSA comparten un primo, basta calcular el
**máximo común divisor (GCD)** de ambos módulos públicos para recuperar ese primo, y con él
factorizar por completo cada módulo. No hay que romper nada por fuerza bruta: el cálculo tarda
milisegundos y usa únicamente información pública (las dos llaves publicadas).

Con el módulo del equipo 09 factorizado (`n09 = p·q`, donde `p = gcd(n04, n09)`), se reconstruye
la llave privada del equipo 09, se descifra el `.bin` con el mismo esquema OAEP/SHA-1 y se obtiene
el mensaje en claro, que contiene la marca.

**Causa raíz:** generación de claves con entropía insuficiente/repetida en el primer arranque
(el inventario muestra que los equipos 04 y 09 registran exactamente el mismo `primer_arranque`:
`2026-11-04 10:30:02`, señal de un sembrado del PRNG idéntico). Esto produce colisiones de
primos entre equipos del mismo modelo — la "familia" de primos del enunciado.

**Equipos expuestos:** el **09** (objetivo del reto) y el **04**. Ambos quedan totalmente
comprometidos porque comparten un primo: cualquiera con las dos llaves públicas puede factorizar
los dos módulos y descifrar todo lo dirigido a cualquiera de ellos. En el barrido completo de las
12 llaves, esta es la **única** pareja con primo compartido; el riesgo, sin embargo, es sistémico
para todo el modelo RB-200 y toda llave emitida con el mismo defecto de entropía.

## 02 Pasos para reproducir

Todo se hace sin conexión, solo con los archivos entregados.

**Material de partida (público):**
- `llaves/equipo-01.pem` … `llaves/equipo-12.pem` — las 12 llaves públicas.
- `inventario.csv` — vereda, modelo, versión y `primer_arranque` de cada equipo.
- `mensaje-equipo-09.bin` — 256 bytes, el criptograma para el equipo 09.
- `LEEME.md` — indica el comando exacto de cifrado (OAEP por defecto de OpenSSL = SHA-1).

### Paso 1 — Observación en el inventario

En `inventario.csv`, los equipos 04 (Los Arrayanes) y 09 (La Ceibita) comparten el mismo instante
de primer arranque:

```
04,Los Arrayanes,RB-200,1.4,2026-11-04 10:30:02,llaves/equipo-04.pem
09,La Ceibita,   RB-200,1.4,2026-11-04 10:30:02,llaves/equipo-09.pem
```

Mismo modelo + mismo instante de arranque ⇒ sospecha de PRNG mal sembrado ⇒ posible colisión de
primos.

### Paso 2 — Confirmar que todas las llaves son RSA-2048, e=65537

```
openssl pkey -pubin -in llaves/equipo-09.pem -noout -text
```

Todas: `Public-Key: (2048 bit)`, `Exponent: 65537 (0x10001)`.

### Paso 3 — Barrido de GCD por pares sobre los 12 módulos

Se calcula `gcd(n_i, n_j)` para cada par. Si el resultado es mayor que 1, los dos módulos
comparten un primo. El único par positivo es (04, 09), con un GCD de **1024 bits**:

```
SHARED PRIME between equipo-04 and equipo-09: gcd bits=1024
```

### Paso 4 — Factorizar n09 y reconstruir la privada

```
p = gcd(n04, n09)          # primo compartido (1024 bits)
q = n09 // p               # el otro primo de 09
d = e^-1 mod (p-1)(q-1)    # exponente privado (e = 65537)
```

Verificación: `p · q == n09` (cierto) y `n04 % p == 0` (cierto).

### Paso 5 — Descifrar el mensaje (RSA-OAEP, SHA-1)

El `LEEME.md` dice que se cifró con el OAEP por defecto de OpenSSL (MGF1+SHA-1). Con la privada
reconstruida:

```
openssl pkeyutl -decrypt -inkey equipo-09.priv.pem \
  -pkeyopt rsa_padding_mode:oaep -in mensaje-equipo-09.bin
```

o, equivalente, en Python con `cryptography` usando
`padding.OAEP(mgf=MGF1(SHA1), algorithm=SHA1, label=None)`.

### Script usado (resumen, `scripts/verify.py`)

```python
import itertools
from pathlib import Path
from math import gcd
from cryptography.hazmat.primitives import serialization, hashes
from cryptography.hazmat.primitives.asymmetric import rsa, padding

base = Path("jugador/k03-registro-bambuco")
keys = {f.stem.replace("equipo-", ""): serialization.load_pem_public_key(f.read_bytes()).public_numbers()
        for f in sorted((base/"llaves").glob("*.pem"))}

# Barrido de GCD por pares
for a, b in itertools.combinations(sorted(keys), 2):
    g = gcd(keys[a].n, keys[b].n)
    if g > 1:
        print(f"primo compartido entre {a} y {b}: {g.bit_length()} bits")

# Factorizar 09 con el primo compartido con 04
n09, e = keys["09"].n, keys["09"].e
p = gcd(keys["04"].n, n09)
q = n09 // p
d = pow(e, -1, (p-1)*(q-1))
priv = rsa.RSAPrivateNumbers(
    p=p, q=q, d=d, dmp1=d % (p-1), dmq1=d % (q-1),
    iqmp=pow(q, -1, p), public_numbers=rsa.RSAPublicNumbers(e=e, n=n09),
).private_key()
c = (base/"mensaje-equipo-09.bin").read_bytes()
print(priv.decrypt(c, padding.OAEP(mgf=padding.MGF1(hashes.SHA1()), algorithm=hashes.SHA1(), label=None)).decode())
```

### Resultado (texto en claro)

```
Registro Bambuco. Para el equipo 09, vereda La Ceibita.
Código para abrir el libro de nacimientos:
VDP{lote8_k03_ruimytjb0ez9cy}
```

**Marca:** `VDP{lote8_k03_ruimytjb0ez9cy}`

La evidencia completa (salida del barrido, dumps `openssl -text` de las dos llaves públicas,
módulos y GCD en hexadecimal, y el hexdump del criptograma) está en
`evidencia/01-verificacion-gcd.txt` … `evidencia/05-ciphertext-hexdump.txt`.

## 03 Impacto

- **Confidencialidad rota con material público.** Cualquier persona que tenga las llaves públicas
  (que por diseño son públicas) y el criptograma puede descifrar el mensaje dirigido al equipo 09
  sin acceder a ninguna clave privada ni a los equipos. El ataque es un `gcd` de dos enteros: tarda
  milisegundos y no requiere fuerza bruta ni cómputo pesado.
- **Dos equipos totalmente comprometidos.** Compartir un primo factoriza *ambos* módulos a la vez:
  tanto el **equipo 09** como el **equipo 04** quedan con su llave privada reconstruible. Todo lo
  que la central haya cifrado para cualquiera de los dos (códigos para abrir libros de nacimientos
  y matrimonios, etc.) es legible por un tercero.
- **El tamaño de 2048 bits da falsa sensación de seguridad.** La robustez de RSA depende de que los
  primos sean impredecibles e independientes; con entropía repetida en el primer arranque, el
  tamaño de la llave es irrelevante.
- **Riesgo sistémico del modelo.** Aunque en estas 12 llaves solo colisiona la pareja (04, 09), el
  defecto es de fábrica (mismo firmware RB-200 1.4, mismo patrón de sembrado del PRNG). A escala de
  flota —más equipos, más llaves— la probabilidad de más primos compartidos crece, y un atacante
  puede automatizar el GCD por pares sobre todas las llaves publicadas (técnica conocida como
  *batch-GCD*) para cosechar claves privadas en masa. Firmas digitales emitidas por estos equipos
  también serían falsificables.

## 04 Remediación sugerida

1. **Regenerar de inmediato** las llaves de los equipos 04 y 09 (y revocar/retirar las actuales);
   rotar/invalidar cualquier secreto transmitido con ellas (los códigos de apertura de libros).
2. **Corregir la causa raíz de entropía:** el firmware no debe generar claves en el primer arranque
   hasta que el *pool* de aleatoriedad del sistema esté correctamente sembrado. Opciones:
   - Esperar a `getrandom()`/`/dev/urandom` ya inicializado (bloquear hasta tener entropía real).
   - Incorporar una fuente de hardware (TRNG/HSM) o una semilla única por dispositivo grabada en
     fábrica, distinta por unidad.
   - No derivar la semilla del reloj ni de valores predecibles del arranque (el `primer_arranque`
     idéntico delata justamente esto).
3. **Auditar toda la flota con batch-GCD:** calcular el GCD por pares (o el algoritmo de
   `product-tree`/batch-GCD de Heninger et al.) sobre *todas* las llaves públicas emitidas por el
   modelo RB-200 para detectar cualquier otro par con primo compartido y revocar las afectadas.
4. **Generación centralizada y verificada:** considerar emitir las claves desde un servicio central
   con buena entropía, o validar cada llave recibida (test de primos compartidos contra el resto)
   antes de darla de alta en el registro.
5. **Prácticas de transporte:** no dejar criptogramas en buzones de lectura abierta; aunque el cifrado
   fuera sólido, minimizar la exposición del material cifrado reduce la superficie de ataque.

## 05 Referencias

- Nadia Heninger, Zakir Durumeric, Eric Wustrow, J. Alex Halderman, *"Mining Your Ps and Qs:
  Detection of Widespread Weak Keys in Network Devices"*, USENIX Security 2012 (ataque de GCD por
  primos RSA compartidos / batch-GCD).
- Daniel J. Bernstein, *"How to find smooth parts of integers"* / batch-GCD (cálculo eficiente del
  GCD por pares sobre grandes colecciones de claves).
- RFC 8017 (PKCS #1 v2.2): RSAES-OAEP.

---

ECC-SKILLS-APPLIED: security-review,systematic-debugging,verification-loop — security-review: se identificó la clase de vulnerabilidad (gestión de entropía/claves, confidencialidad rota con material público) y se derivó la remediación (rotación de claves, sembrado correcto del PRNG, auditoría batch-GCD); systematic-debugging: antes de atacar se buscó la causa raíz en el inventario (mismo `primer_arranque` 2026-11-04 10:30:02 en 04 y 09) y se confirmó con un barrido de GCD por pares una sola hipótesis por vez; verification-loop: se verificó el hallazgo de forma independiente (p·q==n09, n04%p==0, descifrado OAEP/SHA-1 reproducible) y la marca obtenida coincide con `evidencia/mensaje-descifrado.txt`.
