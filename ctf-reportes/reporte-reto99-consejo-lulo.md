# Reporte de Vulnerabilidad — Cada quien con su llave: Consejo Lulo

- **Reto:** Cada quien con su llave: Consejo Lulo (`/vdp/challenges/99`, `CRIPTO · RETO 103`)
- **Categoría:** Criptografía
- **Flag:** `VDP{lote9_k07_p0vl0seojsdphp}`

## Resumen

El sistema de sellado del **Consejo Lulo** (`sellar.py`) presenta dos fallas criptográficas graves combinadas:

1. **Reutilización del mismo módulo RSA (`n`) entre distintos destinatarios:** las llaves públicas de la presidenta (`correo-presidencia.txt`, `e₁ = 65537`) y del secretario (`correo-secretaria.txt`, `e₂ = 257`) comparten exactamente el mismo módulo `n` de 2048 bits (`a84ee946...7e8d4a3`).
2. **RSA sin relleno (*textbook RSA*):** `sellar.py` cifra directamente `m = int.from_bytes(texto.encode("utf-8"), "big")` con `pow(m, e, n)` sin ningún esquema de relleno probabilístico (como RSA-OAEP).

Como el mismo mensaje `m` (el acta 41) se cifró bajo el mismo módulo `n` con dos exponentes públicos coprimos (`gcd(65537, 257) = 1`), cualquier tercero que intercepte únicamente ambos correos y sus llaves públicas puede recuperar el texto claro completo sin conocer ninguna llave privada mediante el **ataque de módulo común (*RSA Common Modulus Attack*)**.

## Pasos para reproducir

1. **Inspeccionar las llaves públicas y el algoritmo de cifrado:**
   - Al comparar `correo-presidencia.txt` y `correo-secretaria.txt`, ambos declaran el mismo módulo `n` (2048 bits, comenzando en `a84ee9469bb6d10d...` y terminando en `...07e8d4a3`), con exponentes `e₁ = 65537` y `e₂ = 257`.
   - En `sellar.py`, la función `sellar(texto, n, e)` calcula `pow(m, e, n)` directamente sobre el entero `m` obtenido de los bytes UTF-8 del texto, sin padding aleatorio ni cifrado híbrido.

2. **Verificar que `gcd(e₁, e₂) = 1` y calcular los coeficientes de Bézout:**
   Aplicando el algoritmo extendido de Euclides sobre `e₁ = 65537` y `e₂ = 257`:
   - `u = -128`
   - `v = 32641`
   - Verificación: `(-128) × 65537 + 32641 × 257 = -8388736 + 8388737 = 1`.

3. **Recuperar el texto plano `m` sin llave privada:**
   Dado que $c_1 \equiv m^{e_1} \pmod n$ y $c_2 \equiv m^{e_2} \pmod n$, se cumple:
   $$m \equiv m^{u e_1 + v e_2} \equiv (c_1^{-1})^{128} \cdot c_2^{32641} \pmod n$$

   Script de reproducción en Python 3 (solo biblioteca estándar):
   ```python
   from pathlib import Path
   import sellar

   p1 = Path("correo-presidencia.txt").read_text(encoding="utf-8")
   p2 = Path("correo-secretaria.txt").read_text(encoding="utf-8")

   n1, e1 = sellar.leer_llave("correo-presidencia.txt")
   n2, e2 = sellar.leer_llave("correo-secretaria.txt")
   assert n1 == n2

   c1 = int("".join(p1.split("Acta 41 sellada:\n", 1)[1].split()), 16)
   c2 = int("".join(p2.split("Acta 41 sellada:\n", 1)[1].split()), 16)

   def egcd(a, b):
       if b == 0:
           return a, 1, 0
       g, x, y = egcd(b, a % b)
       return g, y, x - (a // b) * y

   g, u, v = egcd(e1, e2)
   assert g == 1  # u = -128, v = 32641

   c1_inv = pow(c1, -1, n1)
   m = (pow(c1_inv, -u, n1) * pow(c2, v, n1)) % n1
   print(m.to_bytes((m.bit_length() + 7) // 8, "big").decode("utf-8"))
   ```

4. **Resultado obtenido:**
   ```text
   Acta 41, sesión reservada del 22 de diciembre. Se aprueba vender el lote de la quebrada, sin anunciarlo hasta febrero. Clave del archivo de actas: VDP{lote9_k07_p0vl0seojsdphp}
   ```

## Impacto

- **Pérdida total de confidencialidad:** cualquier persona con acceso de lectura al buzón donde quedaron ambos correos (y sin ninguna llave privada) descifra el acta reservada en milisegundos.
- **Ruptura del aislamiento entre destinatarios:** además del ataque de módulo común, compartir el módulo `n` implica que la presidenta o el secretario pueden usar su propio par `(e, d)` para factorizar `n` (usando `e·d - 1`) y calcular la llave privada del otro destinatario, incumpliendo el requisito de que ninguno pueda abrir lo del otro.

## Remediación sugerida

1. **Generar pares de llaves independientes por destinatario:** cada usuario (presidencia, secretaría, etc.) debe contar con sus propios primos secretos `(p, q)` generados de forma independiente, de modo que sus módulos `n = p · q` sean distintos (`gcd(n₁, n₂) = 1`).
2. **Usar cifrado híbrido con padding estandarizado:** abandonar *textbook RSA* (`pow(m, e, n)`). Utilizar cifrado autenticado simétrico (p. ej., AES-256-GCM con nonce único) para el acta y encapsular la clave simétrica por destinatario con **RSA-OAEP (SHA-256)** o **X25519 / HPKE** mediante bibliotecas auditadas (`cryptography`, PGP/age).
3. **Rotar llaves y credenciales comprometidas:** revocar las llaves actuales, generar nuevas llaves independientes y cambiar la clave del archivo de actas expuesta en el acta 41.

## Referencias

- CWE-327: *Use of a Broken or Risky Cryptographic Algorithm*.
- CWE-780: *Use of RSA Algorithm without OAEP*.
- Boneh, D. (1999). *Twenty Years of Attacks on the RSA Cryptosystem* (Common Modulus Attack).
