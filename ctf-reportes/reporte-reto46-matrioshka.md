# Matrioshka?

**Resumen**

`Matrioshka.exe` es un PE x86-64 de 46 592 bytes compilado con MinGW-w64 (GCC 13) que presenta 60 preguntas agrupadas en 6 «muñecas» de 10. Cada respuesta se normaliza (minúsculas y espacios recortados) y se valida contra una tabla de 60 registros de 24 bytes en `.rdata` (`0x14000b080`): un puntero a la pregunta, dos hashes candidatos de 32 bits y un selector que elige entre FNV-1a 32 bits (selector 0) y DJB2 (`h = h*33 + c`, selector distinto de 0). Al acertar cada pregunta se actualiza un estado acumulado; tras las 60 correctas el estado debe ser `0xa0aea11b`, y entonces el programa descifra con xorshift32 (semilla `0x7551c855`) un blob de 40 bytes en `.rdata` (`0x14000a2c0`) y muestra la recompensa: **`VDP{60_pr3gunt4s_y_t0d4v14_t3ng0_h4mbr3}`**. El análisis estático permite extraer la flag sin ejecutar las preguntas ni el binario: la clave de descifrado es una constante del ejecutable y no depende de las respuestas.

**Pasos para reproducir**

1. Identificar el archivo y el binario:

   ```sh
   file Matrioshka.exe
   sha256sum Matrioshka.exe
   objdump -h Matrioshka.exe
   objdump -p Matrioshka.exe | grep -i AddressOfEntryPoint
   ```

   Resultado: `PE32+ executable for MS Windows (console), x86-64 (stripped to external PDB)`, SHA-256 `aee59a5eed1a89f42d418f8ea8bc8986b05c58b8b8f7e1076c80625e4aa8838d`, entry point RVA `0x1410`, secciones `.text`, `.data`, `.rdata`, `.pdata`, `.xdata`, `.bss`, `.idata`, `.CRT`, `.tls`, `.reloc`; imports de `msvcrt.dll`/`KERNEL32.dll` (consola, `fgets`, `printf`, `strcspn`, `isspace`, `tolower`, `strlen`). No hay red ni criptografía de biblioteca.

2. Localizar `main` y la tabla. El entry point llama a la rutina de arranque y `main` está en `0x140007c30` (cerca del final de `.text`). En `0x140007c43` carga `r12 = 0x14000b080`, inicio de una tabla en `.rdata` (offset de archivo `0x8880`) con 60 registros de 24 bytes:

   - `+0x00`: puntero de 8 bytes a la cadena de la pregunta (p. ej. registro 0 → `0x14000a2e8`, «¿Es 2 un número impar? Responde sí o no.», en archivo `0x7ae8`).
   - `+0x08`: `uint64_t` con dos hashes de 32 bits candidatos (`low32` y `high32`; muchos registros tienen `high32 = 0`).
   - `+0x10`: selector en el byte bajo (`0` = FNV-1a; distinto de 0 = DJB2).

   La tabla termina en `0x8e20` (60 × 24 bytes). Las preguntas están en `.rdata` entre `0x7ae8` y `0x8880` (60 cadenas UTF-8; la región `0x7ac0`–`0x7ae8` contiene 40 bytes binarios que luego se descifran).

3. Reconstruir el bucle de preguntas (`0x140007cf0`–`0x140007e6b`):
   - Cada 10 preguntas (`i % 10 == 0`, comprobado con la multiplicación mágica `0xcccccccd`) imprime el banner `MUÑECA %d DE 6`, de modo que son 6 muñecas × 10 preguntas = 60.
   - Imprime `[%02d/%02d] %s\n> `, lee con `fgets(buf, 256, stdin)`, elimina `\r\n` con `strcspn`, recorta espacios con `isspace` (`0x140007b78`/`0x140007f10`) y convierte a minúsculas byte a byte con `tolower` (`0x140007dc8`).
   - `cmp BYTE PTR [r12+0x10], 0`: si es 0 llama a `0x140001480` (FNV-1a); si no, a `0x1400014f0` (DJB2). Ambas funciones reciben en `edx`/`r8d` el `low32`/`high32` del registro (`[r12+8]`, `[r12+0xc]`).

4. Verificar los algoritmos de hash con respuestas conocidas (se puede reproducir en Python):

   - `0x140001480` es FNV-1a 32 bits: `h = 0x811c9dc5; para cada byte: h ^= byte; h = (h * 0x01000193) mod 2^32`. Si coincide con `edx` o con `r8d` (si no es 0), retorna `0x13579bdf`.
   - `0x1400014f0` es DJB2: `h = 0x1505; para cada byte: h = (h * 33 + byte) mod 2^32`. Si coincide con alguno de los dos candidatos, retorna `0x2468ace0`.

   Ejemplos verificados contra la tabla:
   - Registro 0 (`tipo 0`, FNV): `no` → `0x62366ffa` = `low32` del registro.
   - Registro 1 (`tipo 1`, DJB2): `mr robot` → `0xae1c870a` = `low32` del registro (el `high32` `0xe852ea38` es otro candidato, p. ej. `mr. robot`; se acepta cualquiera de los dos).
   - Registro 2 (`tipo 0`, FNV): `azul` → `0x49019a1b`.
   - Registro 3 (`tipo 1`, DJB2): `777` → `0x0b87a42a`.
   - Registros 19 y 48 (`tipo 0`, FNV): `8` → `0x3d0cb547`; `2` → `0x370cabd5`.
   - Registros 41 y 52 (`tipo 1`, DJB2): `42` → `0x0059712b` (la misma respuesta «42» para «la respuesta a la vida, el universo y todo lo demás» y `0x2A`, coherente con el enunciado).
   - Registro 15 (`tipo 0`, FNV): `luigi` → `0x5d3c6fb9`; registro 50 (`tipo 1`, DJB2): `pwd` → `0x0b889f10`.

5. Reconstruir la mezcla de estado por cada acierto (`0x140007e03`–`0x140007e15`):
   - Estado inicial: `v30 = 0x4d415452` (`[rsp+0x30]`) y `v34 = 0x045d9f3b` (`[rsp+0x34]`).
   - Tras cada respuesta correcta: `v30 = const_hash ^ rol32(v30, 5) ^ v34`, donde `const_hash` es `0x13579bdf` si el registro usa FNV-1a o `0x2468ace0` si usa DJB2; después `v34 += 0x045d9f3b` (también tras cada pregunta, en ambos caminos `0x7e2a`/`0x7ea8`). El orden de tipos por registro (0/1) es `010101010110101010100101010101101010101001010101011010101010`.
   - Simulando los 60 aciertos con esa secuencia de tipos se obtiene exactamente `v30 = 0xa0aea11b`, que es el valor que compara el programa en `0x140007f58`: `cmp DWORD PTR [rsp+0x30], 0xa0aea11b`. Si no coincide, imprime «[-] Algo no encaja en la última muñeca.» (`0x14000a230`) y falla. Al coincidir, imprime «Llegaste al centro.» (`0x14000a216`) antes de la recompensa.

6. Reconstruir el descifrado final (`0x140007f62`–`0x140007fb6`):
   - Semilla `0x7551c855` en `edx`; bucle de 40 bytes (`rcx = 0..0x27`) sobre el blob de `0x14000a2c0` (offset de archivo `0x7ac0`).
   - Cada iteración aplica xorshift32: `x ^= x << 13; x ^= x >> 17; x ^= x << 5` (en 32 bits) y usa el byte bajo del nuevo estado como keystream: `buffer[i] = cipher[i] ^ (state & 0xff)`.
   - El buffer resultante es la flag. Reproducción en Python:

     ```python
     d = open('Matrioshka.exe', 'rb').read()
     ct = d[0x7ac0:0x7ac0 + 40]
     state = 0x7551c855
     out = bytearray()
     for b in ct:
         x = state
         x ^= (x << 13) & 0xffffffff
         x ^= x >> 17
         x ^= (x << 5) & 0xffffffff
         state = x & 0xffffffff
         out.append(b ^ (state & 0xff))
     print(out.decode())
     ```

     Salida: `VDP{60_pr3gunt4s_y_t0d4v14_t3ng0_h4mbr3}`.

   - El keystream no depende de las respuestas ni del estado `v30`: la semilla `0x7551c855` está embebida en `.text`. Por eso la flag se extrae estáticamente sin jugar las 60 preguntas; además, si se quisiera reconstruir todas las respuestas, basta validar cada registro con FNV-1a/DJB2 o ejecutar el binario en un entorno Windows aislado. El estado `0xa0aea11b` valida que la secuencia de respuestas correctas fue completada antes de mostrar la recompensa, pero no protege el blob.

7. Controles y alcance: análisis exclusivamente estático del archivo distribuido (`Matrioshka.exe`) en la carpeta del reto; no se ejecutó ningún binario ni se consultó infraestructura externa. Se verificó que las funciones hash y la simulación de estado reproducen los valores de la tabla y el valor final `0xa0aea11b`; el descifrado del blob produce una cadena UTF-8 de 40 bytes con formato `VDP{...}`. La máquina del reto no es necesaria (no hay máquina/red); el reto es de solo archivo y reporte.

**Impacto**

El binario pretende que el usuario resuelva 60 preguntas en 6 capas («muñecas») para obtener la recompensa, pero toda la lógica de verificación y el secreto están en el propio ejecutable: los hashes de las respuestas son estáticos y reversibles con un diccionario/emulación, y el blob final se descifra con una semilla xorshift constante sin haber respondido nada. Un analista (o cualquier persona con el archivo) puede extraer la flag `VDP{60_pr3gunt4s_y_t0d4v14_t3ng0_h4mbr3}` en minutos con análisis estático, sin ejecutar el programa, y automatizar un keygen/validador de las 60 respuestas. Si `Matrioshka.exe` se usara como control de acceso, licencia o protección de un secreto real, el impacto sería la divulgación total del secreto y el bypass de la comprobación cliente: la seguridad recaería en ofuscación/encriptación con clave embebida, que no resiste ingeniería inversa. En el contexto del reto, el riesgo es que el mecanismo de «capas» da una falsa sensación de protección: la validación del estado `0xa0aea11b` es trivial de simular y no se usa como clave del cifrado, por lo que la recompensa queda expuesta.

**Remediación sugerida**

1. No incrustar secretos ni material de descifrado en el cliente: si el objetivo fuera proteger una recompensa o licencia, la decisión de entrega debe hacerse en un servidor confiable tras autenticar al usuario; el cliente solo debe recibir el resultado. Si debe ser offline, cifrar el secreto con una clave derivada de la solución (p. ej. HKDF/PBKDF2 sobre las respuestas correctas o sobre `v30` final) y usar AEAD (AES-GCM/ChaCha20-Poly1305) con nonce y tag, de modo que sin la secuencia correcta no se pueda descifrar; no usar una semilla xorshift constante como clave.
2. Fortalecer la verificación de respuestas si se quiere evitar diccionario/reversión trivial: usar un KDF con sal aleatoria y coste alto por candidato para cada respuesta o para el conjunto de 60 respuestas, incluir un verificador de integridad autenticado y no almacenar hashes rápidos (FNV-1a/DJB2) de respuestas cortas, que son trivialmente atacables por fuerza bruta/diccionario. Para el reto, rotar la flag y la semilla/keystream si se publica el writeup, y derivar la clave de descifrado del estado final validado (no una constante independiente).
3. Añadir pruebas de regresión al generador del reto: comprobar que (a) los 60 registros referencian preguntas válidas y que el estado final con respuestas correctas es `0xa0aea11b`; (b) el blob descifrado solo es válido con las respuestas correctas (hoy no es así: cambiar la derivación de la clave para que dependa de `v30` o de un KDF de las respuestas y verificar que con respuestas incorrectas no se obtiene la flag); (c) no existe una ruta que descifre el blob antes de la comprobación del estado; (d) las funciones de hash y la mezcla coinciden con vectores de prueba conocidos. En producción, revisar que ningún binario de cliente contenga secretos extraíbles y que las claves se roten si se filtra el ejecutable.

**Referencias**

- VDP.DO, CTF Noche Bug-ena, reto 46, «Matrioshka?» (`/vdp/challenges/48`), archivo `Matrioshka.exe` (SHA-256 `aee59a5eed1a89f42d418f8ea8bc8986b05c58b8b8f7e1076c80625e4aa8838d`).
- Evidencia estática en `Matrioshka.exe`: `.text` `main` `0x140007c30`; bucle de preguntas `0x140007cf0`–`0x140007e6b`; banner/bucles `0x140007ec0` y `0x140007f40`; verificación final `0x140007f58` (`cmp [rsp+0x30], 0xa0aea11b`); descifrado xorshift `0x140007f62`–`0x140007fb6`; funciones hash `0x140001480` (FNV-1a `0x811c9dc5`/`0x01000193`, retorno `0x13579bdf`) y `0x1400014f0` (DJB2 semilla `0x1505`, retorno `0x2468ace0`); tabla de 60 registros en `.rdata` VMA `0x14000b080` (archivo `0x8880`–`0x8e20`); preguntas UTF-8 `0x14000a2e8`–`0x14000a848` (archivo `0x7ae8`–`0x8880`); blob cifrado de 40 bytes en VMA `0x14000a2c0` (archivo `0x7ac0`–`0x7ae8`).
- Algoritmos estándar: FNV-1a 32-bit (offset basis `0x811c9dc5`, prime `0x01000193`), DJB2 (`h*33 + c`, seed `0x1505`), xorshift32 (Marsaglia, desplazamientos 13/17/5). Flag obtenida: `VDP{60_pr3gunt4s_y_t0d4v14_t3ng0_h4mbr3}`.
