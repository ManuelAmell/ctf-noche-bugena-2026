# Papel: Imprenta Doblez

**Resumen**

El flujo de recuperación de cuentas (`POST /recuperar`) **no invalida el código de recuperación de un solo uso** tras su primer empleo y, además, la hoja impresa ya usada de la cuenta `maestra` queda accesible en `/papelera` (`/papelera/hoja` y `/papelera/hoja.png`) para cualquier usuario del taller (`aprendiz`). Al doblar la hoja recuperada de la papelera (con el sello `USADA`) en `/mesa` o localmente, se obtiene el código `44EU6J2J`, el cual sigue siendo aceptado por `POST /recuperar` para iniciar sesión como `maestra` (`Uso n.º 2`). Esto permite abrir `/cajon` sin conocer la clave de la maestra y obtener la marca **`VDP{lote7_c02_8c1073xjuipk1w}`**.

**Pasos para reproducir**

Base: copia del reto `https://500411de4ef2.vpd.do` (Imprenta Doblez), con la cuenta `aprendiz` / `Tipos-De-Madera-2027`.

1. Iniciar sesión en `POST /ingresar` con `usuario=aprendiz`, `clave=Tipos-De-Madera-2027` y `_csrf`.
   - Comprobar en `GET /cajon` que `aprendiz` no tiene acceso (`403`: «El cajón es de la maestra. Tu cuenta no lo abre.»).

2. Revisar `GET /registro`, donde consta que la hoja de `maestra` ya fue usada y desechada:
   - `2:57 p. m. La maestra olvidó su clave y entró con su hoja de recuperación. Uso n.º 1.`
   - `2:59 p. m. La hoja recibió el sello USADA y se fue a la papelera.`

3. Consultar `GET /papelera` y `GET /papelera/hoja` (`GET /papelera/hoja.png`), donde está disponible la hoja completa de `maestra` con el sello `USADA`.

4. Doblar la hoja siguiendo las marcas de los bordes (en `GET /mesa` juntando los 3 pares de líneas verticales —círculo, estrella, triángulo— y luego el par horizontal —rombo—, o recortando las franjas intermedias de `hoja.png`). El código visible en dos filas de cuatro signos es **`44EU6J2J`**.

5. Ir a `GET /recuperar` (donde se indica «Cada hoja vale una sola vez») y enviar `POST /recuperar` con `_csrf`, `usuario=maestra` y `codigo=44EU6J2J`.

6. El servidor acepta nuevamente el código ya usado, autentica la sesión como `maestra` y redirige a `GET /cajon` (`200 OK`):
   - Aviso: `Entraste con la hoja de recuperación. Es el uso n.º 2 de esta hoja.`
   - `Marca del reto`: **`VDP{lote7_c02_8c1073xjuipk1w}`**

**Impacto**

- **Compromiso total de la cuenta `maestra`**: cualquier usuario con acceso al taller (`aprendiz`) puede iniciar sesión como `maestra` sin conocer su contraseña y acceder a `/cajon` (afectando la confidencialidad de los encargos, cuentas y llaves del taller).
- **Abuso repetible y persistente**: al no invalidarse el código en el servidor tras el `Uso n.º 1`, la misma hoja puede reutilizarse indefinidamente (`Uso n.º 2`, etc.) mientras permanezca accesible en `/papelera` o en posesión de quien la copió.

**Remediación sugerida**

- **Causa principal (invalidación atómica de un solo uso)**: al validar con éxito un código en `POST /recuperar`, marcarlo como consumido (o eliminarlo) de forma atómica en el servidor en esa misma operación, de modo que cualquier intento posterior con el mismo código sea rechazado.
- **Refuerzos de seguridad**:
  - Restringir `/papelera/hoja` y no almacenar ni exponer hojas de recuperación con códigos legibles de otras cuentas en rutas accesibles para `aprendiz`.
  - Establecer una vigencia temporal corta para los códigos de recuperación desde su emisión.

**Referencias**

- OWASP Top 10 (2021) – A07:2021 Identification and Authentication Failures / A01:2021 Broken Access Control.
- CWE-294: Authentication Bypass by Capture-replay (reutilización de credencial/código de un solo uso).
- CWE-200: Exposure of Sensitive Information to an Unauthorized Actor.
