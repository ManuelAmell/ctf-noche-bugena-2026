# Relevo: Red Andén

**Resumen**

El endpoint que finaliza la vinculación del teléfono (`POST /telefono/completar`) acepta un parámetro `numero` enviado por el cliente **sin verificar que coincida con el número de emparejamiento con el que el teléfono completó las 5 señas**. De este modo, tras validar el teléfono frente a la propia pantalla del usuario en `/vincular` (`4NU-YKM`), basta con sustituir el campo oculto `numero` en `POST /telefono/completar` por el número del **Quiosco de supervisión** (`HN4-CKR`, publicado en `/tablero`). Esto vincula el teléfono al quiosco sin haber estado frente a su pantalla —violando la regla de `/ayuda` («Solo la pantalla con la que armó las señas»)—, abre `/telefono/panel` («Panel de supervisión») y expone la llave maestra de los puestos con la marca **`VDP{lote7_c03_cx12t1swbts8et}`**.

**Pasos para reproducir**

Base: copia del reto `https://ed4a1d90baa8.vpd.do` (Red Andén), con la cuenta `viajera` / `Planchon-Sinu-38`.

1. Iniciar sesión en `POST /ingresar` con `usuario=viajera`, `clave=Planchon-Sinu-38` y `_csrf`.

2. En la sesión del computador (`GET /vincular`), solicitar un número de emparejamiento mediante `POST /vincular` (`_csrf`). El servidor asigna el número `4NU-YKM` (`GET /vincular/estado` devuelve `fase: "espera"`).

3. En una segunda sesión independiente (`GET /telefono`), ingresar el número de la propia pantalla (`POST /telefono` con `_csrf` y `numero=4NU-YKM`) y resolver las 5 señas enviando la opción coincidente en `POST /telefono/elegir` (`sena`, `opcion` y cabecera `X-CSRF-Token`).
   - Al completar la quinta seña, ambas pantallas pasan a `fase: "validado"` y `/telefono` presenta el formulario hacia `POST /telefono/completar` con `<input type="hidden" name="numero" value="4NU-YKM">`.

4. Consultar `GET /tablero`, donde en la sección «Pantallas de estación» se muestra el **Quiosco de supervisión** («Muelle del Planchón») con el número de emparejamiento **`HN4-CKR`**.

5. En lugar de completar el vínculo con `4NU-YKM`, enviar `POST /telefono/completar` con `_csrf` y el número del quiosco: `numero=HN4-CKR`.

6. El servidor completa el vínculo contra el quiosco y redirige a `GET /telefono/panel` (`200 OK`):
   - `Pantalla vinculada`: `HN4-CKR`
   - `Teléfono validado con`: `4NU-YKM`
   - `Llave maestra de los puestos`: **`VDP{lote7_c03_cx12t1swbts8et}`**

**Impacto**

- **Acceso no autorizado al panel de supervisión**: cualquier usuario estándar (`viajera`) puede vincular su teléfono al quiosco de supervisión (`HN4-CKR`) sin acceso físico a su pantalla, obteniendo la llave maestra para soltar cualquier bicicleta de las 6 estaciones de la red.
- **Abuso repetible**: el número del quiosco está visible continuamente en `/tablero`, por lo que el ataque puede repetirse en cualquier momento tras completar las 5 señas contra una pantalla propia.

**Remediación sugerida**

- **Causa principal (no confiar en el `numero` enviado por el cliente)**: en `POST /telefono/completar`, ignorar el parámetro `numero` del cuerpo de la petición y tomar el identificador de emparejamiento exclusivamente de la sesión validada en el servidor (o verificar estrictamente `numero_enviado == sesion.numero_validado`, rechazando con `403`/`400` cualquier discrepancia).
- **Refuerzo adicional**: restringir la visibilidad del número de emparejamiento del quiosco de supervisión para que no se publique en `/tablero` a cuentas de usuario estándar.

**Referencias**

- OWASP Top 10 (2021) – A01:2021 Broken Access Control / A04:2021 Insecure Design.
- CWE-639: Authorization Bypass Through User-Controlled Key.
- CWE-840: Business Logic Errors.
