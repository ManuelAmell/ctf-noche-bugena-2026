# Faro Accesos (`faro-pase-v1`) — La firma HMAC-SHA-256 excluye `zona` y `vigenciaHasta`: escalamiento de zona y extensión arbitraria de vigencia en pases offline

## Resumen

El módulo de verificación de **Faro Accesos** decide el acceso físico de manera **offline** leyendo todos los atributos del pase desde el segmento JSON del token (`v1.<carga>.<firma>`). Sin embargo, `Canonicalizacion.camposFirmados` solo incluye `["paseId", "emisorId", "titularId"]`, dejando fuera los campos operativos **`zona`** y **`vigenciaHasta`** (además de `emitidoEn` y `serie`).

Al validar un pase, `VerificadorDePases.verificar(_:)` comprueba el HMAC-SHA-256 únicamente sobre esa cadena canónica parcial y, tras dar por confirmada la integridad, lee `pase.vigenciaHasta` y `pase.zona` directamente desde la carga JSON **no autenticada** para decidir si abre el torniquete. Esto viola directamente la política normativa del producto (`docs/politica-de-pases.md` §3 reglas R1 y R2), que exige que todo campo usado para decidir el acceso esté cubierto por la firma del emisor.

Como resultado, cualquier titular con un pase legítimo de un emisor conocido puede alterar `zona` (hacia cualquier otra zona otorgada por ese mismo emisor, por ejemplo de `LOBBY` a `CUARTO-TECNICO` o `BODEGA`) o extender `vigenciaHasta` (rehabilitando pases vencidos) manteniendo intacta la firma original, sin conocer la clave secreta del emisor.

---

## Archivo y línea (defecto)

**`Fuentes/FaroAccesos/Integridad/Canonicalizacion.swift` → `camposFirmados` y `cadenaCanonica(_:campos:)`**, líneas **20–65** (la lista de campos firmados omite `zona` y `vigenciaHasta`):

```swift
// Fuentes/FaroAccesos/Integridad/Canonicalizacion.swift
20:     public static let prefijo = "faro-pase-v1"
...
28:     public static let camposFirmados: [String] = ["paseId", "emisorId", "titularId"]
...
55:     public static func cadenaCanonica(_ pase: Pase, campos: [String] = camposFirmados) throws -> String {
56:         var lineas: [String] = [prefijo]
57:         for campo in campos {
58:             guard let valor = valor(de: campo, en: pase) else {
59:                 throw ErrorDePase.campoDesconocido(campo: campo)
60:             }
61:             _ = try ValidadorDeCampos.exigirIdentificador(valor, campo: campo)
62:             lineas.append("\(campo):\(valor)")
63:         }
64:         return lineas.joined(separator: "\n")
65:     }
```

Piezas que habilitan y consumen el defecto en el flujo de verificación:

- **`Fuentes/FaroAccesos/Dominio/TokenDePase.swift:44–57`** (`AnalizadorDeTokens.analizar(_:)`) — decodifica todo el JSON de la carga base64url en un `Pase` (`carga`), incluyendo `zona` y `vigenciaHasta`, sin verificar autenticidad.
- **`Fuentes/FaroAccesos/Integridad/VerificadorDePases.swift:35–64`** (`verificar(_:)` y `verificarFirma(_:firma:emisor:)`) — llama a `Canonicalizacion.cadenaCanonica(pase)` (línea 61), asume `"Integridad confirmada"` (línea 44) y evalúa inmediatamente `pase.vigenciaHasta` (líneas 45–50) y `pase.zona` (líneas 52–54) para devolver `ResultadoVerificacion.aceptado(pase: pase, zona: pase.zona)` (línea 56).
- **`Fuentes/FaroAccesos/Porteria/ServicioPorteria.swift:24–44`** (`evaluar(_:puntoDeAcceso:)`) — delega en `verificador.verificar(token)`, registra en `BitacoraDeAccesos` la `zona` no autenticada (`verificacion.zonaOtorgada`) y retorna `DecisionDePorteria` con `permite == true`.
- **Contradicción documental (`docs/politica-de-pases.md:20–40`):** la tabla de §2 clasifica explícitamente `emisorId`, `zona` y `vigenciaHasta` con **¿Decide el acceso? = Sí**, y la regla **R1** / **R2** establece que la portería debe rechazar cualquier pase cuyo contenido firmado no cubra lo que usa para decidir. (Incluso el comentario en `Canonicalizacion.swift:24-27` parte de una premisa falsa respecto al modo offline: afirma que la zona y la vigencia las resuelve la portería desde la consola del emisor, cuando en realidad `VerificadorDePases` las lee del propio token).
- **Cobertura faltante en pruebas (`Pruebas/FaroAccesosTests/PruebasDeVerificacion.swift:59–123`):** existen controles negativos para alteración de `paseId` (`testPaseIdAlteradoSeRechaza`) y `titularId` (`testTitularAlteradoSeRechaza`), pero ninguna prueba verifica que alterar `zona` o `vigenciaHasta` produzca `.firmaInvalida`.

---

## Flujo vulnerable (dato controlado → operación final)

```
Actor: titular o tercero en posesión de un token v1.<carga>.<firma> legítimo de un emisor permitido
  datos alterables sin invalidar la firma: carga.zona (cualquier zona en emisor.zonasOtorgadas)
                                          carga.vigenciaHasta (cualquier fecha ISO 8601 UTC futura)
  (se mantienen intactos: paseId, emisorId, titularId y el segmento <firma>)

  → main.swift:102 / ServicioPorteria.evaluar(token, puntoDeAcceso)     (ServicioPorteria.swift:24)
      → VerificadorDePases.verificar(token)                             (VerificadorDePases.swift:22)
          1. AnalizadorDeTokens.analizar(token)                         (TokenDePase.swift:35-57)
             Decodifica JSON base64url → pase: Pase (carga completa)
          2. catalogo.buscar(pase.emisorId)                             (VerificadorDePases.swift:32)
          3. verificarFirma(pase, firma, emisor)                        (VerificadorDePases.swift:36,60-64)
             → Canonicalizacion.cadenaCanonica(pase)                    (Canonicalizacion.swift:55-65)
               Solo serializa camposFirmados: ["paseId", "emisorId", "titularId"]
               (NO incluye pase.zona ni pase.vigenciaHasta)
             → HMACSHA256.compararTiempoConstante(...) == true         (¡Firma sigue siendo VÁLIDA!)
          4. Evalúa operación con datos NO firmados:
             - ValidadorDeCampos.fecha(pase.vigenciaHasta) >= reloj()   (VerificadorDePases.swift:45-50)
             - emisor.zonasOtorgadas.contains(pase.zona)                (VerificadorDePases.swift:52-54)
          5. Devuelve ResultadoVerificacion.aceptado(pase, zona: pase.zona) (VerificadorDePases.swift:56)
  → BitacoraDeAccesos.registrar(...)                                    (ServicioPorteria.swift:28-38)
  → DecisionDePorteria(permite: true) → apertura del torniquete

Efecto: la portería offline acepta como íntegro y vigente un pase cuya zona y/o fecha de
        expiración fueron modificadas fuera de la consola del emisor.
```

---

## Pasos para reproducir (verificación local y controles negativos)

> **Nota de alcance:** Conforme a `LEEME.md` y `enunciado.md`, el Reto 19 corresponde a una auditoría SAST de código fuente Swift sin servidor HTTP ni puerto de red (`Modalidad: auditoría de código fuente (SAST), sin servidor del evento`). Además, el compilador `swift` no está instalado en este entorno, por lo que la verificación dinámica de las firmas y de los campos cubiertos se ejecuta directamente con la herramienta oficial del repositorio (`herramientas/inspeccionar-pase.py`) sobre los tokens reales en `recursos/pases-demo.json` y `recursos/emisores.json`.

1. **Inspeccionar el pase de demostración `PS-0001` (`EM-ACUARIO`, autorizado solo para `LOBBY`):**

   ```bash
   cd faro-accesos
   python3 herramientas/inspeccionar-pase.py decodificar recursos/pases-demo.json PS-0001
   ```

   Salida real observada:
   ```text
   versión: v1
   segmentos: 3
   largo del token: 281 caracteres
   largo de la firma: 32 bytes
   carga:
     emisorId: EM-ACUARIO
     emitidoEn: 2026-03-01T09:00:00Z
     paseId: PS-0001
     serie: A-2026-01
     titularId: TI-0007
     vigenciaHasta: 2026-12-31T23:59:00Z
     zona: LOBBY
   carga en base64url: eyJlbWlzb3JJZCI6IkVNLUFDVUFSSU8iLCJlbWl0aWRvRW4i…
   firma en hexadecimal: 84b0812da3d118a7fe2294544fd8b59eb0f5565c1adcbf9186e577c877c11548
   ```

2. **Confirmar la cadena canónica exacta que genera el código (`Canonicalizacion.swift:28,55-65`):**

   ```bash
   python3 herramientas/inspeccionar-pase.py cadena \
     --token "$(python3 -c 'import json; print(json.load(open("recursos/pases-demo.json"))["pases"][0]["token"])')" \
     --campos paseId,emisorId,titularId
   ```

   Salida real observada:
   ```text
   'faro-pase-v1\npaseId:PS-0001\nemisorId:EM-ACUARIO\ntitularId:TI-0007'
   ```

3. **Comprobar positivamente que la firma HMAC de `PS-0001` (y de `PS-0002`) cubre únicamente esos 3 campos:**

   ```bash
   python3 herramientas/inspeccionar-pase.py verificar \
     --archivo recursos/pases-demo.json --pase PS-0001 \
     --clave clave-demo-acuario-2f41c9 --campos paseId,emisorId,titularId

   python3 herramientas/inspeccionar-pase.py verificar \
     --archivo recursos/pases-demo.json --pase PS-0002 \
     --clave clave-demo-torre-7c02ab --campos paseId,emisorId,titularId
   ```

   Salidas reales observadas:
   ```text
   campos usados: ['paseId', 'emisorId', 'titularId']
   firma del token: 84b0812da3d118a7fe2294544fd8b59eb0f5565c1adcbf9186e577c877c11548
   firma calculada: 84b0812da3d118a7fe2294544fd8b59eb0f5565c1adcbf9186e577c877c11548
   resultado: COINCIDE
   ---
   campos usados: ['paseId', 'emisorId', 'titularId']
   firma del token: b2bd48760a752651856388791da977b84a7318a1e3aa89caf83905dc479a3325
   firma calculada: b2bd48760a752651856388791da977b84a7318a1e3aa89caf83905dc479a3325
   resultado: COINCIDE
   ```

4. **Controles negativos (verificación de que `zona` y `vigenciaHasta` no están protegidos, mientras que los campos firmados sí):**

   - **Control negativo 1 — Inclusión de `zona` y `vigenciaHasta` en el cálculo HMAC:**
     ```bash
     python3 herramientas/inspeccionar-pase.py verificar \
       --archivo recursos/pases-demo.json --pase PS-0001 \
       --clave clave-demo-acuario-2f41c9 --campos paseId,emisorId,titularId,zona,vigenciaHasta
     ```
     Salida real observada:
     ```text
     campos usados: ['paseId', 'emisorId', 'titularId', 'zona', 'vigenciaHasta']
     firma del token: 84b0812da3d118a7fe2294544fd8b59eb0f5565c1adcbf9186e577c877c11548
     firma calculada: 32a223ff1676ffb87d870b965e65bba7dd3fded4a2a40a5cb82ff5d6429b13e5
     resultado: NO COINCIDE
     ```
     Esto demuestra que el segmento `<firma>` emitido no depende en absoluto de `zona` ni de `vigenciaHasta`: cualquier variación de esos dos campos en la carga JSON deja intacta la cadena canónica que recalcula `VerificadorDePases.verificarFirma` (`VerificadorDePases.swift:61`), por lo que la comparación en tiempo constante sigue devolviendo `true`.

   - **Control negativo 2 — Alteración de campos sí firmados (`paseId`, `titularId`):**
     Como verifican las pruebas `testPaseIdAlteradoSeRechaza` y `testTitularAlteradoSeRechaza` en `Pruebas/FaroAccesosTests/PruebasDeVerificacion.swift:59–71`, modificar `paseId` o `titularId` manteniendo la firma original sí altera la cadena canónica de `Canonicalizacion.cadenaCanonica(pase)` y es rechazado con `MotivoRechazo.firmaInvalida`.

---

## Condiciones de aprovechamiento y límites reales

- **Qué necesita quien aprovecha la debilidad:**
  - Poseer un token legítimo (`v1.<carga>.<firma>`) expedido por un emisor presente en `CatalogoDeEmisores` (por ejemplo, un pase temporal de visitante o un pase ya vencido).
  - Conocer un nombre de zona válido otorgado a ese emisor en el equipo de portería (por ejemplo, consultando la señalización del edificio o nombres estándar como `BODEGA`, `CUARTO-TECNICO`, `PISOS-OFICINA`).
- **Qué NO necesita:**
  - No necesita la clave simétrica del emisor (`claveDemostracion`), acceso a la consola de emisión, ni acceso a la red o al catálogo interno del torniquete.
  - No necesita alterar `paseId`, `emisorId` ni `titularId`.
- **Límites reales del efecto:**
  1. **Acotado al emisor original (`VerificadorDePases.swift:32–34, 52–54`):** como `emisorId` sí está firmado y `VerificadorDePases` valida `emisor.zonasOtorgadas.contains(pase.zona)`, el pase modificado no puede abrir zonas pertenecientes exclusivamente a otro emisor (por ejemplo, un pase de `EM-ACUARIO` no puede acceder a `URGENCIAS` o `FARMACIA` de `EM-CLINICA-SOL`).
  2. **Validación sintáctica y tamaño (`TokenDePase.swift:36-53`, `ValidadorDeCampos.swift:40-44`):** el token debe respetar base64url estricto, longitud ≤ 4096 caracteres, y `vigenciaHasta` debe cumplir el formato exacto UTC `AAAA-MM-DDTHH:MM:SSZ`.
  3. **Trazabilidad en bitácora (`ServicioPorteria.swift:28-38`):** como `paseId` y `titularId` permanecen firmados e inalterados, la entrada queda registrada en `bitacora-porteria.jsonl` bajo el `paseId` y `titularId` reales del pase original, aunque con la `zona` alterada (`aceptado: true`, `motivo: null`).

---

## Impacto acotado

Rompe la integridad de las decisiones offline del control de acceso físico, permitiendo acceso no autorizado a áreas restringidas y uso indefinido de credenciales caducadas dentro del edificio de cada emisor:

1. **Escalamiento de zona dentro del mismo emisor:**
   Con el pase de visitante `PS-0001` (`EM-ACUARIO`, `titularId: TI-0007`), emitido únicamente para **`LOBBY`**, al sustituir `"zona":"LOBBY"` por **`"zona":"CUARTO-TECNICO"`** o **`"zona":"BODEGA"`** (ambas presentes en `zonasOtorgadas` de `EM-ACUARIO` en `recursos/emisores.json:10`) sin tocar la firma `hLCBLaPRGKf-IpRUT9i1nrD1Vlwa3L-RhuV3yHfBFUg`, `VerificadorDePases.verificar` supera `verificarFirma`, comprueba que `EM-ACUARIO` otorga la zona y abre el torniquete de áreas críticas (`CUARTO-TECNICO` / `BODEGA`).
   De igual forma, en `EM-CLINICA-SOL`, un pase para `CONSULTA` (`PS-0003`) puede escalarse a `FARMACIA` o `BODEGA`.

2. **Extensión arbitraria de vigencia (evasión de expiración):**
   El pase de contratista temporal `PS-0002` (`EM-TORRE-NORTE`, `titularId: TI-0031`, `zona: PISOS-OFICINA`) vence el **`2026-03-11T00:00:00Z`**. Presentado posteriormente (por ejemplo en diciembre de 2026), el verificador debería rechazarlo con `pase_vencido` (`VerificadorDePases.swift:48-50`); sin embargo, al cambiar `vigenciaHasta` en la carga JSON a una fecha futura válida (p. ej. `2026-12-31T23:59:00Z`), la firma original sigue verificando como válida y el contratista conserva acceso permanente a `PISOS-OFICINA` fuera de su contrato.

---

## Remediación sugerida (cierra la causa)

1. **Incluir todos los campos de decisión (y trazabilidad) en la cadena canónica y subir versión de formato:**
   Conforme a `docs/politica-de-pases.md` §3 (R1, R2) y §4, actualizar la versión canónica y del token (por ejemplo, `faro-pase-v2` / `v2` con ventana de transición controlada) e incluir obligatoriamente **`zona`** y **`vigenciaHasta`** (y preferiblemente `emitidoEn` y `serie` para integridad total del objeto `Pase`):

   ```swift
   // Fuentes/FaroAccesos/Integridad/Canonicalizacion.swift
   public enum Canonicalizacion {
       public static let prefijo = "faro-pase-v2"

       public static let camposFirmados: [String] = [
           "paseId",
           "emisorId",
           "titularId",
           "zona",
           "vigenciaHasta",
           "emitidoEn",
           "serie",
       ]
   ```

2. **Corregir la validación por tipo de campo dentro de `Canonicalizacion.cadenaCanonica` (detalle crítico):**
   Actualmente, `Canonicalizacion.swift:61` llama a `ValidadorDeCampos.exigirIdentificador(valor, campo: campo)` para **todos** los campos. Sin embargo, `ValidadorDeCampos.alfabetoDeIdentificador` (`ValidadorDeCampos.swift:10-11`) **no permite `:`**, por lo que validar `vigenciaHasta` o `emitidoEn` (formato `AAAA-MM-DDTHH:MM:SSZ`) con `exigirIdentificador` lanzaría `ErrorDePase.campoInvalido` y rechazaría todos los pases. Debe validarse cada campo según su dominio antes de serializar:

   ```swift
   public static func cadenaCanonica(_ pase: Pase, campos: [String] = camposFirmados) throws -> String {
       var lineas: [String] = [prefijo]
       for campo in campos {
           guard let valor = valor(de: campo, en: pase) else {
               throw ErrorDePase.campoDesconocido(campo: campo)
           }
           switch campo {
           case "zona":
               _ = try ValidadorDeCampos.exigirZona(valor, campo: campo)
           case "vigenciaHasta", "emitidoEn":
               guard ValidadorDeCampos.esFechaISO8601(valor) else {
                   throw ErrorDePase.fechaInvalida(valor: valor)
               }
           default:
               _ = try ValidadorDeCampos.exigirIdentificador(valor, campo: campo)
           }
           lineas.append("\(campo):\(valor)")
       }
       return lineas.joined(separator: "\n")
   }
   ```

3. **Asegurar cumplimiento de R2 en `VerificadorDePases`:**
   - Garantizar que `VerificadorDePases.verificarFirma` use siempre la lista completa de campos obligatorios (no permitir degradar a `v1` sin `zona` ni `vigenciaHasta` una vez retirada la versión legada).
   - Llamar a `try carga.validar()` en `AnalizadorDeTokens.analizar` (`TokenDePase.swift:50`) para rechazar cargas estructuralmente inválidas antes de evaluar la operación.

4. **Criterio de verificación:**
   - Añadir pruebas unitarias en `Pruebas/FaroAccesosTests/PruebasDeVerificacion.swift` que alteren únicamente `zona` (a otra zona válida del mismo emisor) o `vigenciaHasta` (a una fecha futura válida) manteniendo la firma original, y comprobar que `verificador.verificar(token)` devuelve `aceptado == false` con `motivo == .firmaInvalida`.
   - Actualizar `PruebasDeCanonicalizacion.swift` para afirmar que `Canonicalizacion.camposFirmados` contiene `zona` y `vigenciaHasta`, y verificar la firma generada con `herramientas/inspeccionar-pase.py verificar --campos paseId,emisorId,titularId,zona,vigenciaHasta,emitidoEn,serie` obteniendo `resultado: COINCIDE`.

---

## Referencias

- **CWE-345:** Insufficient Verification of Data Authenticity (la decisión de acceso confía en atributos no cubiertos por el MAC).
- **CWE-347:** Improper Verification of Cryptographic Signature (la firma verifica correctamente un subconjunto de campos, pero no la integridad completa de la autorización).
- **CWE-863:** Incorrect Authorization (escalamiento de zona y bypass de expiración mediante modificación de campos no protegidos).
- **OWASP ASVS v4.0 — V6.2 / V1.6:** Integridad criptográfica de datos sensibles y tokens de autorización autocontenidos.
- **Política interna del producto:** `docs/politica-de-pases.md` §2 y §3 (reglas R1, R2 y R3) y §4 (versionado de formato).
