#!/usr/bin/env python3
"""Verificacion read-only del reto cid62 (Registro Bambuco).
Batch-GCD sobre las 12 llaves publicas + descifrado OAEP-SHA1 del mensaje 09."""
from pathlib import Path
from math import gcd
from itertools import combinations
from cryptography.hazmat.primitives import serialization, hashes
from cryptography.hazmat.primitives.asymmetric import rsa, padding

base = Path("/home/amell/orca/projects/CVT/ctf-work/nuevo/reto-cid62/jugador/k03-registro-bambuco")
pub = {}
for f in sorted((base / "llaves").glob("equipo-*.pem")):
    k = serialization.load_pem_public_key(f.read_bytes())
    num = k.public_numbers()
    pub[f.stem.replace("equipo-", "")] = num

print("=== Exponentes y tamano de modulo ===")
for name, num in pub.items():
    print(f"equipo-{name}: e={num.e}, nbits={num.n.bit_length()}")

print("\n=== Batch GCD (todos los pares con factor comun != 1) ===")
shared = []
for a, b in combinations(pub, 2):
    g = gcd(pub[a].n, pub[b].n)
    if g != 1:
        shared.append((a, b, g))
        print(f"gcd(n{a}, n{b}) = primo comun de {g.bit_length()} bits  -> {hex(g)[:20]}...")
if not shared:
    print("  (ninguno)")

# Factorizar n09 usando el primo comun
n09, e09 = pub["09"].n, pub["09"].e
p = None
for a, b, g in shared:
    if "09" in (a, b):
        p = g
        break
assert p is not None and n09 % p == 0, "No se pudo factorizar n09"
q = n09 // p
print(f"\n=== Factorizacion de n09 ===")
print(f"p (compartido) tiene {p.bit_length()} bits; q tiene {q.bit_length()} bits; p*q == n09: {p*q == n09}")

d = pow(e09, -1, (p - 1) * (q - 1))
priv = rsa.RSAPrivateNumbers(
    p=p, q=q, d=d, dmp1=d % (p - 1), dmq1=d % (q - 1),
    iqmp=pow(q, -1, p), public_numbers=rsa.RSAPublicNumbers(e=e09, n=n09),
).private_key()
ct = (base / "mensaje-equipo-09.bin").read_bytes()
pt = priv.decrypt(ct, padding.OAEP(mgf=padding.MGF1(algorithm=hashes.SHA1()),
                                   algorithm=hashes.SHA1(), label=None))
print("\n=== Mensaje descifrado ===")
print(pt.decode("utf-8"))
