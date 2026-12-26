#!/usr/bin/env python3
# Reimplementa SelloTerminal.descifrar + LectorFondoReservado.leer sobre el .bin del APK.
import sys

path = sys.argv[1]
with open(path, "rb") as f:
    raw = f.read()

assert raw[:8] == b"IDGARC01", "magic inesperado"
ct = raw[8:]

# clave = sello_terminal + sufijo (SelloTerminal.claveDe)
clave = ("IDG-SELLO-7F3C-A1" + "consulta/v1-serie-Afondo-reservado").encode("utf-8")
klen = len(clave)

out = bytearray(len(ct))
for i in range(len(ct)):
    k = ((clave[(i * 5 + 1) % klen] ^ clave[(i * 7 + 3) % klen]) + (i * 3)) & 255
    out[i] = ct[i] ^ k

sys.stdout.buffer.write(bytes(out))
