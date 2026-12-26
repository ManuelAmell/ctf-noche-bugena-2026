# Contrapunto: Fonoteca Alborada

**Resumen**

El endpoint de apertura de salas (`POST /salas/reservada/abrir`) acepta un código de prueba de escucha (`AL-XXXX-XXXX`) generado y aprobado por otra cuenta (`oyente`) sin verificar que pertenezca al usuario autenticado (`curaduria`). Esto incumple el artículo 2 del reglamento publicado en `/reglamento` («La prueba de escucha es personal. Muestra que quien va a consultar distingue lo que suena y por dónde.») y permite eludir el bloqueo operativo de la estación de curaduría (que se encuentra «en calibración hasta el 15 de enero de 2027» en `/escucha`). Como resultado, una cuenta `curaduria` puede abrir la **Colección reservada** (`/salas/reservada`) usando la prueba `AL-7PCW-6WEU` aprobada por `oyente` y consultar la pieza restringida `RV-003` (`/salas/reservada/piezas/RV-003`), donde se obtiene la marca **`VDP{lote7_h02_kg1czdhibh0yqh}`**.

**Pasos para reproducir**

Base: copia del reto `https://2cfdca783cf9.vpd.do` (Fonoteca Alborada), con las dos cuentas de prueba proporcionadas: `oyente` / `Marimba-Al-Alba-2027` y `curaduria` / `Cinta-Magnetica-2027`.

1. Consultar las reglas de acceso en `GET /reglamento`:
   - Artículo 2: «**La prueba de escucha es personal.** Muestra que quien va a consultar distingue lo que suena y por dónde.»
   - Artículo 3: «**La colección reservada** la consulta solo curaduría. Es lo que acordamos con las familias que entregaron esas cintas.»

2. Iniciar sesión con la cuenta `curaduria` (`POST /ingresar` con `usuario=curaduria`, `clave=Cinta-Magnetica-2027` y `_csrf`):
   - Al visitar `GET /escucha`, el sistema impide realizar la prueba:
     > «La estación de curaduría está en calibración hasta el 15 de enero de 2027. Por ahora no puede hacer pruebas.»
   - Al visitar `GET /salas/reservada`, el sistema solicita el «Número de la prueba de escucha» (`AL-XXXX-XXXX`) mediante un formulario hacia `POST /salas/reservada/abrir`.

3. En una sesión independiente, iniciar sesión con la cuenta `oyente` (`POST /ingresar` con `usuario=oyente`, `clave=Marimba-Al-Alba-2027` y `_csrf`):
   - Visitar `GET /escucha` y solicitar una nueva prueba (`POST /escucha/nueva`). Se asigna la prueba `/escucha/AL-7PCW-6WEU`.
   - Escuchar/analizar la grabación (`GET /escucha/AL-7PCW-6WEU/audio`) y enviar las respuestas correctas (`POST /escucha/AL-7PCW-6WEU/responder`).
   - El servidor aprueba la prueba y entrega el código `AL-7PCW-6WEU` válido por 10 minutos para abrir una sala.
   - Nota: `oyente` no puede consultar la colección reservada directamente (`GET /salas/reservada` responde «Tu cuenta no consulta esta sala.»).

4. Volver a la sesión autenticada como `curaduria` en `GET /salas/reservada` y enviar el código obtenido por `oyente`:
   - `POST /salas/reservada/abrir` con `_csrf` y `prueba=AL-7PCW-6WEU`.
   - El servidor acepta el código de `oyente` sin rechazarlo por diferencia de usuario y responde:
     > «Sala abierta por 30 minutos.»
     > «Abierta con la prueba AL-7PCW-6WEU. Se cierra en 30 min 00 s.»

5. Acceder a la pieza listada en la sala (`GET /salas/reservada/piezas/RV-003`, «Cinta 3: arrullo para la casa Quiñonal»):
   - La página muestra explícitamente la inconsistencia de autorización y la marca del reto:
     - `Signatura`: `RV-003`
     - `Consulta`: `curaduria`
     - `Prueba de escucha`: `AL-7PCW-6WEU, hecha por oyente`
     - `Marca de la cinta`: `VDP{lote7_h02_kg1czdhibh0yqh}`

**Impacto**

- **Evasión de control de acceso y bloqueo operativo**: cualquier usuario con acceso a la cuenta `curaduria` puede consultar la colección reservada sin haber superado personalmente la prueba de escucha y aun cuando la estación de curaduría está deshabilitada por calibración.
- **Incumplimiento de las condiciones de custodia**: se vulnera el reglamento de la fonoteca (artículo 2) y las condiciones acordadas con las familias donantes sobre el acceso personal y verificado a las cintas reservadas.

**Remediación sugerida**

1. **Validación estricta de propietario (`uid`) en el servidor**: al crear y aprobar una prueba de escucha (`/escucha/nueva` y `/escucha/<codigo>/responder`), asociar el código `AL-XXXX-XXXX` al identificador del usuario (`uid`) que la realizó.
2. **Verificación al abrir cualquier sala (`POST /salas/*/abrir`)**: comprobar en el servidor que `prueba.uid == sesion.uid` (además de verificar que esté aprobada, vigente y sin uso previo). Si pertenece a otro usuario, rechazar la apertura con un error de autorización y registrar el intento.
3. **Respetar el estado de calibración**: si la estación de `curaduria` está en calibración y no puede emitir pruebas válidas, impedir la apertura de `/salas/reservada` hasta que una prueba emitida para esa misma cuenta sea aprobada.

**Referencias**

- OWASP API Security Top 10 (2023) – API1: Broken Object Level Authorization (BOLA).
- CWE-639: Authorization Bypass Through User-Controlled Key.
- CWE-284: Improper Access Control.
