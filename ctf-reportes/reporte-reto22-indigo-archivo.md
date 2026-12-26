# Índigo Archivo Consola 1.0.0 — El fondo reservado viaja cifrado en el APK con una clave que también viaja en el APK (recuperable sin rol, sin cuenta, sin root)

## Resumen

La consola guarda el fondo reservado en el asset `assets/fondo-reservado/datos-terminal.bin` (cabecera `IDGARC01` + flujo "cifrado"). El "cifrado" es un XOR de flujo (`SelloTerminal.descifrar`) cuya clave la arma `SelloTerminal.claveDe(str)` = `str + "consulta/v1-serie-Afondo-reservado"`, donde `str` es el **recurso de cadena** `sello_terminal` = `IDG-SELLO-7F3C-A1` (`res/values/strings.xml`). Es decir, **todos los materiales para abrir el registro —el dato cifrado, el algoritmo y la clave completa— están dentro del mismo paquete**. Cualquiera que tenga el APK reimplementa el XOR en unas líneas de Python y recupera el fondo reservado en claro, **sin rol supervisor, sin cuenta, sin root, sin backend y sin instalar la app**. El control que la app sí tiene (mostrar el fondo reservado solo si `PerfilTerminal.esSupervisor`) es una compuerta de interfaz en el propio equipo y no protege el dato: la extracción estática lo evita por completo. Recuperé las 14 unidades del fondo reservado (expedientes disciplinarios, planes de bóvedas y llaves, donación con anonimato, procesos legales, hojas de vida de custodia, etc.).

## Componente exacto

- **Dónde queda el registro reservado:** `assets/fondo-reservado/datos-terminal.bin` (5 795 bytes; 8 de cabecera `IDGARC01` + 5 787 de carga).
- **Quién lo lee:** `cl.indigo.archivo.datos.LectorFondoReservado.leer(InputStream, String)` — comprueba la cabecera `IDGARC01`, recorta los 8 bytes y llama a `SelloTerminal.descifrar(carga, SelloTerminal.claveDe(str).getBytes(UTF_8))`.
- **De dónde salen los materiales (la clave):**
  - `cl.indigo.archivo.datos.SelloTerminal.claveDe(String str)` → `return str + "consulta/v1-serie-Afondo-reservado";` (sufijo constante embebido en el bytecode).
  - `str` proviene de `getString(ResIds.STR_SELLO_TERMINAL)` en `Reservado.onCreate` → recurso `sello_terminal` (`res/values/strings.xml`, id `0x7f050011`) con valor **`IDG-SELLO-7F3C-A1`**.
  - **Clave efectiva completa:** `IDG-SELLO-7F3C-A1consulta/v1-serie-Afondo-reservado`.
- **El algoritmo:** `cl.indigo.archivo.datos.SelloTerminal.descifrar(byte[] ct, byte[] k)` — XOR de flujo:
  `out[i] = ct[i] ^ (((k[(i*5+1) % k.length] ^ k[(i*7+3) % k.length]) + (i*3)) & 0xFF)`.
- **Compuerta de interfaz (no es protección del dato):** `cl.indigo.archivo.Reservado.onCreate` solo pinta el registro si `PerfilTerminal.esSupervisor(texto de assets/terminal/perfil-terminal.json)`; el perfil que viaja es `"consulta"` (`assets/terminal/perfil-terminal.json`), así que en pantalla no se mostraría — pero el dato y la clave ya están en el paquete.

(Descompilado con `jadx` 1.5.6; SHA-256 del APK = `8fa4b2f94c456954eef6df70a91ee9eba2dccd17024daf24817a2c18e30434d7`, verificado contra `manifiesto-build.md`.)

## Flujo vulnerable

```
assets/fondo-reservado/datos-terminal.bin  =  "IDGARC01" + XOR(registro JSON, clave)
                                                                         │
clave = claveDe( getString(sello_terminal) )                            │
      = "IDG-SELLO-7F3C-A1" + "consulta/v1-serie-Afondo-reservado"  ◄────┘  (ambos trozos van en el APK)

LectorFondoReservado.leer():  comprueba magic → recorta 8 bytes → SelloTerminal.descifrar(carga, clave)
SelloTerminal.descifrar():    XOR de flujo determinista, sin IV, sin sal, sin autenticación
Resultado:  el JSON del fondo reservado en claro
```

La confidencialidad del registro depende únicamente de que nadie lea el paquete: el cifrado no añade secreto porque el único secreto (la clave) está empacado al lado del dato. No hay clave por dispositivo, ni derivada de credencial del supervisor, ni material fuera del APK. Por eso el resultado lo reproduce **cualquiera** que tenga el APK.

## Pasos para reproducir (estático, sin dispositivo)

1. Verificar el APK: `sha256sum indigo-archivo-consola-1.0.0.apk` → `8fa4b2f9…0434d7` (igual que `manifiesto-build.md`).
2. Inventariar y mirar los assets: `unzip -l …apk`. `assets/catalogo-abierto.json` y `assets/terminal/perfil-terminal.json` son texto claro; `assets/fondo-reservado/datos-terminal.bin` empieza por `IDGARC01` y el resto no es texto (`unzip -p …apk assets/fondo-reservado/datos-terminal.bin | xxd | head`).
3. Descompilar: `jadx -d src …apk`. Leer `LectorFondoReservado.java`, `SelloTerminal.java`, `Reservado.java` y el recurso `sello_terminal` en `res/values/strings.xml` (`IDG-SELLO-7F3C-A1`).
4. Extraer el blob y reimplementar el XOR con Python 3 (solo estándar):
   ```python
   raw = open("datos-terminal.bin","rb").read()
   assert raw[:8] == b"IDGARC01"
   ct = raw[8:]
   k = ("IDG-SELLO-7F3C-A1" + "consulta/v1-serie-Afondo-reservado").encode()
   out = bytes(ct[i] ^ (((k[(i*5+1)%len(k)] ^ k[(i*7+3)%len(k)]) + i*3) & 255) for i in range(len(ct)))
   open("fondo-reservado.json","wb").write(out)
   ```
   ```bash
   unzip -p indigo-archivo-consola-1.0.0.apk assets/fondo-reservado/datos-terminal.bin > datos-terminal.bin
   python3 descifrar.py          # produce un JSON válido: "Fondo Reservado R", 14 unidades
   ```
5. Evidencia: el archivo resultante es JSON válido (`file` → *JSON text data*) con `"fondo":"Fondo Reservado R"`, `"clasificacion":"reservado"` y 14 unidades `R-001`…`R-014`.

## Condiciones de aprovechamiento

- **Qué hace falta:** solo el archivo `indigo-archivo-consola-1.0.0.apk` y herramientas libres (`unzip`, `jadx` y Python 3 de la biblioteca estándar).
- **Qué NO hace falta:** rol supervisor (la compuerta `esSupervisor` se evita; ni siquiera se ejecuta la app), cuenta/credenciales, root, backend o red (la app no los usa), dispositivo o emulador, ni reempaquetar el APK.
- El perfil que viaja es `"consulta"`, pero es irrelevante: el registro reservado y su clave están en el paquete, y el descifrado se hace offline fuera de la app.

## Impacto

Exposición total del **Fondo Reservado** de Índigo Archivo a cualquiera que obtenga el APK (se distribuye e instala en todas las terminales de sede). Recuperé las **14 unidades** en claro, con serie, clasificación, responsable y nota. Muestra concreta:

- **R-001 · Junta Directiva · "Actas del comité de adquisiciones 2024"** (Reservado, 96 fojas) — *"Acta 14: se autoriza la reubicación de la bóveda 3 y se retira del inventario público el lote de planos donado en 2019."*
- **R-003 · Asuntos disciplinarios · "Expedientes de investigación interna 2022-2025"** (Confidencial, 512 fojas) — *"…el traslado a la sede sur quedó sin registrar en la planilla de custodia."*
- **R-005 · Donaciones condicionadas · "Donación de la familia Lozano-Vega"** (Reservado, 63 fojas) — *"…condicionada a mantener el anonimato del donante durante diez años…"* (la fuga rompe la condición de anonimato).
- **R-009 · Seguridad física · "Plan de bóvedas y llaves de la sede centro"** (Reservado alto, 18 fojas) — *"El plan de llaves de la bóveda 2 se rehízo en marzo…"* (información de seguridad física).
- **R-010 · Seguridad física · "Registro de visitantes de la bóveda restringida"** (Confidencial, 402 fojas) — *"…conserva documento y motivo de cada ingreso; las visitas de la auditoría de octubre no aparecen firmadas."*
- **R-014 · Personal · "Hojas de vida del personal de custodia"** (Confidencial, 189 fojas) — datos personales con reserva de ley.

Series completas comprometidas: Junta Directiva (R-001, R-002), Asuntos disciplinarios (R-003, R-004), Donaciones condicionadas (R-005, R-006), Procesos legales (R-007, R-008), Seguridad física (R-009, R-010), Adquisiciones estratégicas (R-011), Convenios internacionales (R-012), Correspondencia reservada (R-013) y Personal (R-014). Hay datos personales (hojas de vida, registro de visitantes con documento), seguridad física (planes de bóveda/llaves), compromisos legales/confidenciales y una condición de anonimato de donante — todo legible con solo tener el paquete.

## Remediación sugerida

La causa es que **la confidencialidad descansa en secretos empacados en el cliente** (clave en recurso + constante en código) sobre un fondo que no debería residir en el dispositivo. El síntoma (XOR débil) es secundario.

1. **No distribuir el fondo reservado dentro del APK.** Servirlo tras autenticación/autorización en servidor y entregar al cliente solo lo autorizado para ese rol/terminal. Si la sede opera sin conectividad, sincronizar bajo demanda con un material que no viaje en el paquete.
2. **No derivar la clave de recursos/constantes del APK.** Si se requiere cifrado en reposo en el equipo, usar una clave que no esté en el paquete: aprovisionada por terminal fuera de banda y guardada en **Android Keystore**, o derivada de una credencial del supervisor (p. ej. `PBKDF2`/`Argon2` sobre su secreto), de modo que sin ese secreto el blob no se abra.
3. **Usar cifrado real y autenticado** (AES-256-GCM con IV aleatorio por archivo y verificación de integridad) en lugar de un XOR de flujo determinista sin IV ni autenticación.
4. **Mover la autorización fuera del cliente.** `PerfilTerminal.esSupervisor` es una comprobación del lado del cliente sobre un JSON que también viaja en el paquete; no debe ser lo que proteja datos reservados.
5. Como defensa en profundidad, minimizar: no almacenar notas con información de seguridad física (planes de bóveda/llaves) ni datos personales más allá de lo imprescindible en terminales de sede.

## Referencias (opcional)

- OWASP MASVS/MASTG — MASVS-CRYPTO y MASVS-STORAGE: claves embebidas en el cliente y cifrado en reposo.
- OWASP Mobile Top 10 — M10: Insufficient Cryptography; M9: Insecure Data Storage.
- CWE-321: Use of Hard-coded Cryptographic Key.
- CWE-312: Cleartext Storage of Sensitive Information (equivalente: clave junto al dato).
- CWE-603: Use of Client-Side Authentication (la compuerta `esSupervisor`).
