# Sala de espera: Ventanilla Ceiba

**Resumen**

Al vencer el plazo de retiro de una solicitud aprobada (`vencida.0`), el sistema cambia su estado para permitir editarla nuevamente, pero **conserva vigente en la caja la orden de retiro de cinco dígitos** emitida durante la aprobación anterior y además el endpoint de edición (`POST /solicitudes/{radicado}/corregir`) **guarda un nuevo monto sin validar el tope máximo de $600.000** (esa validación solo se ejecuta en `POST /solicitudes/{radicado}/radicar`). Como resultado, una vecina puede dejar vencer una solicitud aprobada, corregir el monto a `$700.000` mediante `POST /solicitudes/VC-2043/corregir` y, sin volver a radicarla ni pasar por comité, cobrarla en `POST /caja` usando el radicado `VC-2043` y la orden vencida `55752`. La caja entrega **$700.000** (por encima del tope de $600.000) y el comprobante (`/solicitudes/VC-2043/comprobante`) entrega la marca **`VDP{lote7_w15_qqxi3sxw7w0g1h}`**.

**Pasos para reproducir**

Base: copia del reto `https://ef1e4dd90cc1.vpd.do` (Ventanilla Ceiba), con la cuenta de prueba `vecina@ventanilla-ceiba.test` / `Sombra-Ceiba-27` (Yulieth Barboza).

1. Consultar las reglas del fondo en `GET /reglamento`:
   - **Cuánto se puede pedir**: «Desde $50.000 hasta **$600.000** por solicitud. Ese tope es para todas las familias, sin excepciones.»
   - **El estudio**: «Toda solicitud pasa por cuatro mesas: recepción, lectura, visita y firma. El comité aprueba el monto que leyó.»
   - **Si se pasa el plazo**: «La aprobación vence y la solicitud queda sin efecto. Vuelve a manos de quien la pidió, que puede corregirla y radicarla para otro estudio.»

2. Iniciar sesión en `POST /ingresar` con `correo=vecina@ventanilla-ceiba.test`, `clave=Sombra-Ceiba-27` y `_csrf`.

3. En `GET /solicitudes`, esperar a que la solicitud `VC-2043` (radicada inicialmente por `$600.000`) complete el estudio del comité y pase a estado `aprobada`:
   - El historial registra: `El comité aprobó $600.000. Orden de retiro 55752.`

4. Dejar transcurrir los ~3 minutos del plazo de retiro sin cobrarla en `/caja`, hasta que `VC-2043` pase a estado `vencida` (`vencida.0`):
   - El historial registra: `La aprobación venció sin retiro. La solicitud volvió a tus manos.`
   - La página `GET /solicitudes/VC-2043` habilita el formulario de corrección (`POST /solicitudes/VC-2043/corregir`) y el de nueva radicación (`POST /solicitudes/VC-2043/radicar`).

5. Enviar una corrección en `POST /solicitudes/VC-2043/corregir` con un monto superior al tope de $600.000:
   - Parámetros: `_csrf`, `destino=techo`, `monto=700000`, `motivo=Apoyo para materiales y mano de obra en el hogar.`
   - El servidor responde `200 OK` («Guardamos tus cambios.») y actualiza el monto guardado de `VC-2043` a **$700.000** sin rechazarlo por exceder el tope (el tope solo se valida si luego se intenta llamar a `POST /solicitudes/VC-2043/radicar`, que responde `422`).

6. Sin volver a radicar `VC-2043`, ir a `GET /caja` y enviar `POST /caja` con `_csrf`, `radicado=VC-2043` y la orden de retiro vencida `orden=55752`.

7. El servidor acepta la orden vencida, lee el monto modificado de la solicitud (`$700.000`) y redirige a `GET /solicitudes/VC-2043/comprobante`:
   - `Entregado`: **$700.000**
   - `Tope del fondo`: **$600.000**
   - `Código de entrega`: **`VDP{lote7_w15_qqxi3sxw7w0g1h}`**

**Impacto**

- **Evasión del tope del fondo ($600.000)**: cualquier solicitante puede retirar montos arbitrariamente superiores al límite reglamentario sin aprobación del comité.
- **Omisión del flujo de aprobación y vencimiento**: una orden de retiro vencida sigue siendo canjeable en caja, permitiendo cobrar apoyos cuya aprobación ya había quedado sin efecto según el reglamento.

**Remediación sugerida**

1. **Invalidar la orden de retiro al vencer**: cuando una solicitud pase de `aprobada` a `vencida`, anular/borrar su `orden` de retiro en el servidor; `POST /caja` debe verificar explícitamente que `solicitud.estado == "aprobada"` y que la aprobación no haya expirado.
2. **Validar el tope en `POST /solicitudes/{radicado}/corregir` y en `POST /caja`**: rechazar cualquier monto fuera del rango `$50.000`–`$600.000` al guardar cambios, y hacer que la caja entregue únicamente el `monto_aprobado` inmutable registrado por el comité en la aprobación (no el campo editable `monto`).

**Referencias**

- OWASP Top 10 (2021) – A04:2021 Insecure Design / Business Logic Flaws.
- CWE-840: Business Logic Errors.
- CWE-362 / State Machine Bypass: uso de credenciales/órdenes de un estado expirado tras transición de estado.
