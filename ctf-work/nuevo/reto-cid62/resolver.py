from pathlib import Path
from math import gcd
from cryptography.hazmat.primitives import serialization, hashes
from cryptography.hazmat.primitives.asymmetric import rsa, padding

base = Path(__file__).parent / "jugador" / "k03-registro-bambuco"
mods = {}
for f in sorted((base / "llaves").glob("*.pem")):
    k = serialization.load_pem_public_key(f.read_bytes())
    mods[f.stem.replace("equipo-", "")] = k.public_numbers()

n09 = mods["09"].n
e = mods["09"].e
p = gcd(n09, mods["04"].n)
q = n09 // p
d = pow(e, -1, (p - 1) * (q - 1))
priv = rsa.RSAPrivateNumbers(
    p=p, q=q, d=d, dmp1=d % (p - 1), dmq1=d % (q - 1),
    iqmp=pow(q, -1, p), public_numbers=rsa.RSAPublicNumbers(e=e, n=n09),
).private_key()
c = (base / "mensaje-equipo-09.bin").read_bytes()
pt = priv.decrypt(c, padding.OAEP(mgf=padding.MGF1(algorithm=hashes.SHA1()), algorithm=hashes.SHA1(), label=None))
print(pt.decode("utf-8"))
