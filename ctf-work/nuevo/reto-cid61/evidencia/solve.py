#!/usr/bin/env python3
"""Solver cid61 - AES-CTR key+IV reuse (two-time pad).

P2 = C2 XOR keystream, donde keystream = C1 XOR P1 (P1 conocido = aviso).
No se usa la llave: solo XOR de bytes.
"""
import re
import sys


def read_hex_body(path):
    """Lee un sobre: toma solo la parte de 'Contenido:' en adelante y la convierte a bytes."""
    with open(path, "r", encoding="utf-8") as f:
        text = f.read()
    marker = "Contenido:"
    idx = text.index(marker) + len(marker)
    hexpart = text[idx:]
    hexclean = re.sub(r"[^0-9a-fA-F]", "", hexpart)
    return bytes.fromhex(hexclean)


def xor(a, b):
    n = min(len(a), len(b))
    return bytes(a[i] ^ b[i] for i in range(n))


def main():
    sobre1, sobre2, aviso = sys.argv[1], sys.argv[2], sys.argv[3]
    c1 = read_hex_body(sobre1)
    c2 = read_hex_body(sobre2)
    with open(aviso, "rb") as f:
        p1 = f.read()

    print(f"[+] C1 (sobre1) = {len(c1)} bytes", file=sys.stderr)
    print(f"[+] C2 (sobre2) = {len(c2)} bytes", file=sys.stderr)
    print(f"[+] P1 (aviso)  = {len(p1)} bytes", file=sys.stderr)

    # Verificacion: C1 XOR P1 debe dar un keystream consistente.
    keystream = xor(c1, p1)
    # Re-cifrar P1 con el keystream recuperado debe reproducir C1.
    assert xor(keystream, p1) == c1[:len(p1)], "keystream no reproduce C1"

    p2 = xor(c2, keystream)
    try:
        text2 = p2.decode("utf-8")
    except UnicodeDecodeError as e:
        text2 = p2.decode("utf-8", errors="replace")
        print(f"[!] decode con reemplazo: {e}", file=sys.stderr)

    print(text2)

    m = re.search(r"VDP\{[^}]*\}", text2)
    if m:
        print(f"\n[FLAG] {m.group(0)}", file=sys.stderr)
    else:
        print("\n[!] No se encontro patron VDP{...}", file=sys.stderr)


if __name__ == "__main__":
    main()
