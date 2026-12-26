# Ronda nocturna: Museo Guadual

**Resumen**

Durante el cambio de turno en la portería del Museo Guadual (visible en `/camara` cuando el guardia entrante enciende la lámpara verde del escritorio), el sistema archiva la hoja anterior del libro de guardia y abre una **hoja nueva en blanco** antes de copiar los ingresos acumulados de la noche. Debido a esa ventana de tiempo sin copiar registros (TOCTOU en el relevo de turno), al presentar un **pase de visita** de 1 sola entrada (`GU-JJXM-YPA6`, ya gastado previamente en `/puertas/galeria`) en `POST /puertas/reserva` mientras la hoja nueva aún está en blanco, el servidor cuenta 0 usos previos en la hoja activa, permite el ingreso a `/reserva` y entrega la constancia con 2 entradas hechas para un pase que vale 1, revelando la marca **`VDP{lote7_h04_y1o1mpkt9ouauc}`**.

**Pasos para reproducir**

Base: copia del reto `https://29deb51aba9c.vpd.do` (Museo Guadual), con la cuenta de prueba `visita` / `Guadua-Con-Niebla-2027`.

1. Consultar las reglas en `GET /visita` y el libro en `GET /libro`:
   - `GET /visita`: «El **pase de visita** vale una sola entrada y se gasta en la galería. El **pase de investigación** vale dos: la galería y, después, la sala de reserva.» «Presentas el pase, el guardia de turno lo busca en su hoja y, si todavía tiene entradas, abre y lo anota. A la reserva se pasa siempre después de la galería.»
   - `GET /libro`: en cada relevo, la nueva hoja describe la secuencia exacta: `1. Recibe la linterna...`, `2. Guarda la hoja anterior y abre esta, en blanco.`, `3. Copia los ingresos de la noche...`, `4. Apaga la lámpara y sale a la ronda.`

2. Iniciar sesión en `POST /ingresar` con `usuario=visita`, `clave=Guadua-Con-Niebla-2027` y `_csrf`. En `GET /ronda` se asigna el pase de visita de 1 entrada `GU-JJXM-YPA6`.

3. Usar la única entrada permitida presentando el pase en la galería:
   - `POST /puertas/galeria` con `_csrf` y `pase=GU-JJXM-YPA6`.
   - El servidor redirige a `GET /galeria` («El guardia ya anotó tu entrada.») y en `GET /libro` (`Hoja 26`) queda registrado: `Abre la galería al pase GU-JJXM-YPA6`. En este punto el pase ya gastó su única entrada y en condiciones normales no puede entrar a la sala de reserva.

4. Observar el relevo de turno en la cámara en vivo (`GET /camara` desde `/ronda`). Cuando el guardia saliente regresa a la portería y el guardia entrante se sienta en el escritorio con la **lámpara verde encendida**, inicia el traspaso en el que la hoja anterior ya se guardó y la hoja nueva está abierta **en blanco** antes de terminar de copiar los ingresos.

5. En ese instante (con la lámpara del escritorio encendida en `/camara`), enviar el pase ya usado a la puerta de la sala de reserva:
   - `POST /puertas/reserva` con `_csrf` y `pase=GU-JJXM-YPA6`.

6. El servidor consulta la hoja en curso (aún en blanco), no encuentra el uso previo en la hoja activa aunque sí reconoce el paso previo por galería, y redirige a `GET /reserva` (`200 OK`):
   - `Pase`: `GU-JJXM-YPA6`
   - `Entradas que vale`: `1`
   - `Entradas hechas`: `2`
   - `Marca del reto`: **`VDP{lote7_h04_y1o1mpkt9ouauc}`**

**Impacto**

- **Acceso no autorizado a la sala de reserva**: cualquier visitante con un pase de visita de 1 entrada puede eludir el límite de usos y entrar a `/reserva` (reservada exclusivamente para pases de investigación) aprovechando la ventana del cambio de turno.

**Remediación sugerida**

- **Causa principal (transición atómica del estado de pases)**: no depender de una copia diferida sobre una hoja temporal en blanco para validar entradas; el conteo de usos y la autorización de cada pase deben consultarse sobre un registro único y atómico en base de datos (o realizar la rotación de hoja dentro de una transacción atómica antes de aceptar peticiones en `/puertas/*`).
- **Refuerzo de validación en `/puertas/reserva`**: verificar explícitamente en el servidor que el tipo de pase corresponda a un `pase de investigación` (2 entradas) y rechazar cualquier `pase de visita` (1 entrada) independientemente del estado del libro de guardia.

**Referencias**

- CWE-367: Time-of-check Time-of-use (TOCTOU) Race Condition.
- OWASP Top 10 (2021) – A01:2021 Broken Access Control / A04:2021 Insecure Design.
