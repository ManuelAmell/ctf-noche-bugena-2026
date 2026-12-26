TAREA: descifrar unos símbolos de una animación (reto de CTF autorizado).

Contexto mínimo: CTF Noche Bug-ena de VDP.DO (https://ctf.vdp.do), grupo AREPATECH, el usuario
@manuel_amell autoriza esta tarea. Es un laboratorio aislado de un CTF autorizado; no se ataca ningún
sistema real ni de terceros. Solo analizas archivos de imagen locales.

## Qué necesito

En `/home/amell/orca/projects/CVT/ctf-work/nuevo/reto-cid50/evidencia/` hay dos animaciones APNG:
- `mh_tes.bin` (mitad de Tesorería)
- `mh_fis.bin` (mitad de Fiscalía)

Cada animación (APNG de ~80 frames, 640x288, PNG 1-bit) es la "media clave" de una llave: contiene
**4 símbolos**. Pista: los 4 símbolos son **los puntos que se mueven al revés de los demás**; la
información está pintada en los píxeles de los frames. Alfabeto de símbolos (sin ambiguos):
`A C E H J K P T U X Y 3 4 6 7`.

Puedes escribir tu propio decodificador en Python (PIL/numpy están disponibles) en tu carpeta, o leer
directamente las imágenes. Hay scripts/PNGs previos en `../scripts/` y `evidencia/` (p. ej. g_*.png,
decode*.py) que pueden servir de apoyo, pero pueden estar equivocados. Si `mh_*` no tuviera señal
clara, hay otras mitades del mismo formato (`mitad_tes.bin`, `mitad_fis.bin`, `m2_*.bin`, `m3_*.bin`)
para calibrar el método.

## Entregable

Escribe `/home/amell/orca/projects/CVT/ctf-work/nuevo/reto-cid50/opus56_decode.md` con:
- Tesorería: los 4 símbolos deducidos de `mh_tes.bin` (y confianza/alternativa si dudas).
- Fiscalía: los 4 símbolos deducidos de `mh_fis.bin`.
- Método breve usado (para poder repetir con otra animación si hiciera falta).
No hagas peticiones de red contra ninguna aplicación; no salgas de `/home/amell/orca/projects/CVT/ctf-work/nuevo/reto-cid50/`.
Al terminar responde con los símbolos y la línea obligatoria
`ECC-SKILLS-APPLIED: <skills> — <evidencia breve de cada skill>`.
