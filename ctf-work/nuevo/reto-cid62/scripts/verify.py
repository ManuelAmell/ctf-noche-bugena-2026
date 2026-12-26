import sys, itertools
from pathlib import Path
from math import gcd
from cryptography.hazmat.primitives import serialization, hashes
from cryptography.hazmat.primitives.asymmetric import rsa, padding

base = Path("/home/amell/orca/projects/CVT/ctf-work/nuevo/reto-cid62/jugador/k03-registro-bambuco")
keys = {}
for f in sorted((base / "llaves").glob("*.pem")):
    k = serialization.load_pem_public_key(f.read_bytes())
    eq = f.stem.replace("equipo-", "")
    keys[eq] = k.public_numbers()

print("=== Public key params ===")
for eq, pn in keys.items():
    print(f"equipo-{eq}: e={pn.e}, n_bits={pn.n.bit_length()}")

print("\n=== Full pairwise GCD sweep (all 12 keys) ===")
shared = []
for a, b in itertools.combinations(sorted(keys), 2):
    g = gcd(keys[a].n, keys[b].n)
    if g > 1:
        print(f"  SHARED PRIME between equipo-{a} and equipo-{b}: gcd bits={g.bit_length()}")
        shared.append((a, b, g))
if not shared:
    print("  (no shared factors found)")

# Target: equipo 09
n09 = keys["09"].n
e = keys["09"].e
partner = None
p = None
for a, b, g in shared:
    if a == "09" or b == "09":
        partner = b if a == "09" else a
        p = g
        break
assert p is not None and n09 % p == 0, "No shared prime involving equipo-09"
q = n09 // p
assert p * q == n09 and p != 1 and q != 1
print(f"\nequipo-09 factored via shared prime with equipo-{partner}")
print(f"  p (shared) bits={p.bit_length()}, q bits={q.bit_length()}, p prime? trust openssl; p*q==n09: {p*q==n09}")

d = pow(e, -1, (p - 1) * (q - 1))
priv = rsa.RSAPrivateNumbers(
    p=p, q=q, d=d, dmp1=d % (p - 1), dmq1=d % (q - 1),
    iqmp=pow(q, -1, p), public_numbers=rsa.RSAPublicNumbers(e=e, n=n09),
).private_key()
c = (base / "mensaje-equipo-09.bin").read_bytes()
print(f"  ciphertext len={len(c)} bytes")
pt = priv.decrypt(c, padding.OAEP(mgf=padding.MGF1(algorithm=hashes.SHA1()), algorithm=hashes.SHA1(), label=None))
text = pt.decode("utf-8")
print("\n=== DECRYPTED PLAINTEXT ===")
print(text)
import re
m = re.search(r"VDP\{[^}]+\}", text)
print("\nFLAG:", m.group(0) if m else "NOT FOUND")
