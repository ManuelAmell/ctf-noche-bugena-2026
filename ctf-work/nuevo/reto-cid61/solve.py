#!/usr/bin/env python3
"""Two-time pad (AES-CTR keystream reuse) solver for cid61.

ks = ct1 XOR pt1 ; pt2 = ct2 XOR ks[:len(ct2)]
No key needed: same key + same IV => identical keystream for both envelopes.
"""
import re
import sys


def read_hex_contenido(path):
    text = open(path, "r", encoding="utf-8").read()
    # The hex body is everything after the 'Contenido:' line.
    body = text.split("Contenido:", 1)[1]
    hexstr = re.sub(r"[^0-9a-fA-F]", "", body)
    return bytes.fromhex(hexstr)


def xor(a, b):
    return bytes(x ^ y for x, y in zip(a, b))


def main():
    base = sys.argv[1]
    pt1 = open(f"{base}/aviso-cartelera.txt", "rb").read()
    ct1 = read_hex_contenido(f"{base}/sobre-1-aviso.txt")
    ct2 = read_hex_contenido(f"{base}/sobre-2-testamento.txt")

    print(f"pt1 (aviso) bytes : {len(pt1)}")
    print(f"ct1 (sobre1) bytes: {len(ct1)}")
    print(f"ct2 (sobre2) bytes: {len(ct2)}")

    # Sanity: first 16-byte block of both ciphertexts identical?
    print(f"ct1[:16]==ct2[:16]: {ct1[:16] == ct2[:16]}  -> keystream reuse")

    assert len(ct1) == len(pt1), "ct1/pt1 length mismatch"
    ks = xor(ct1, pt1)

    # Verify: re-encrypting pt1 with recovered keystream reproduces ct1.
    assert xor(ks, pt1) == ct1

    n = len(ct2)
    pt2 = xor(ct2, ks[:n])
    out = pt2.decode("utf-8")
    print("\n===== TESTAMENTO (sobre 2) DESCIFRADO =====\n")
    print(out)

    flags = re.findall(r"[A-Za-z0-9_]*\{[^}]+\}", out)
    print("\n===== POSIBLES FLAGS =====")
    for f in flags:
        print(f)


if __name__ == "__main__":
    main()
