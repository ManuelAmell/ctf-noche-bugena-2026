# Compás: Casa Tambora

**Resumen**

El selector de turno (`POST /turno`) permite cambiar el turno activo de `aprendiz` a `guardallaves` **sin bloquear la tableta ni invalidar el desbloqueo previo**. Como la tableta permanece en estado `abierta` por 10 minutos tras superar los tres ritmos públicos del turno `aprendiz`, cualquier persona puede desbloquear la tableta como `aprendiz`, cambiar su turno a `guardallaves` en `POST /turno` sin conocer el ritmo personal de `guardallaves`, y acceder al armario de custodia (`/armarios/custodia`). Esto viola las normas 2 y 3 de `/normas` («Cada turno la abre con su ritmo... El de custodia, solo de guardallaves») y expone las piezas en custodia (`CU-002` y `CU-005`), entregando en `/armarios/custodia/cu-005` la marca **`VDP{lote7_h03_4rsmu0y9i39sex}`**.

**Pasos para reproducir**

Base: copia del reto `https://8abfa2d14f3f.vpd.do` (Casa Tambora).

1. Consultar las normas en `GET /normas`:
   - Norma 2: «Cada turno la abre con su ritmo. El de aprendiz cambia siempre y suena en la tableta; el de guardallaves es personal y no suena.»
   - Norma 3: «El armario del taller es del turno aprendiz. El de custodia, solo de guardallaves: lo que hay dentro es de sus familias.»

2. Elegir el turno `aprendiz` en `GET /turno`:
   - Enviar `POST /turno` con `_csrf` y `turno=aprendiz`.
   - El servidor redirige a `GET /tableta` (`data-turno="aprendiz"`, `data-estado="bloqueada"`).

3. Completar las 3 rondas de ritmo de `aprendiz`:
   - Iniciar en `POST /ritmo/empezar` (`_csrf`) → redirige a `GET /ritmo` (`Ronda 1 de 3`, con `<audio src="/ritmos/...">` y `<input type="hidden" name="ritmo" value="...">`).
   - Escuchar/analizar cada audio de la ronda, extraer los intervalos en milisegundos de la tambora (ignorando las maracas) y enviarlos en `POST /ritmo/golpes` (`_csrf`, `ritmo`, `golpes`) en las 3 rondas.
   - Al aprobar la ronda 3, el servidor redirige a `GET /tableta` con el mensaje «¡Ese era! Tableta abierta por 10 minutos.» (`data-turno="aprendiz"`, `data-estado="abierta"`).
   - En este estado, intentar acceder directamente a `GET /armarios/custodia` devuelve `403`.

4. Cambiar de turno a `guardallaves` mientras la tableta sigue abierta:
   - Ir a `GET /turno` y enviar `POST /turno` con `_csrf` y `turno=guardallaves`.
   - El servidor redirige a `GET /tableta` manteniendo `data-estado="abierta"` pero ahora con `data-turno="guardallaves"` (y el contador activo de los 10 minutos), habilitando el enlace a `/armarios/custodia`.

5. Acceder al armario de custodia y sus piezas:
   - `GET /armarios/custodia` responde `200 OK` y lista `CU-002` («Flauta de millo del abuelo») y `CU-005` («Libro de llaves de la casa»).
   - Abrir `GET /armarios/custodia/cu-005` (`200 OK`), donde se confirma la falla de autorización y se obtiene la marca:
     - `Consulta`: `turno guardallaves`
     - `Tableta abierta con el ritmo de`: `aprendiz`
     - `Anotación en la guarda`: **`VDP{lote7_h03_4rsmu0y9i39sex}`**

**Impacto**

- **Acceso no autorizado a información y piezas en custodia**: cualquier persona puede abrir `/armarios/custodia` y consultar todas las piezas privadas dejadas por las familias (`CU-002`, `CU-005`) sin conocer el ritmo personal de `guardallaves`.
- **Abuso repetible sin credenciales**: dado que el ritmo de `aprendiz` es público (suena en la propia tableta) y la falla ocurre en cada cambio de turno, el acceso indebido puede repetirse indefinidamente cada vez que se desee consultar el armario de custodia.
- **Incumplimiento de las normas del taller**: vulnera directamente las normas 2 y 3 de `/normas` sobre separación de turnos y resguardo de piezas familiares.

**Remediación sugerida**

- **Causa principal (vinculación del desbloqueo al turno e invalidación al cambiar)**: almacenar en la sesión qué turno superó la prueba de ritmo (`abierta_para_turno`) y reiniciar/bloquear la tableta (`abierta = false`, `abierta_para_turno = null`) cada vez que se ejecute `POST /turno` para cambiar de turno.
- **Refuerzo de autorización en los armarios**: en `GET /armarios/custodia` y `GET /armarios/custodia/*`, verificar explícitamente en el servidor no solo que la tableta esté abierta y `turno == "guardallaves"`, sino también que `abierta_para_turno == "guardallaves"`.

**Referencias**

- OWASP Top 10 (2021) – A01:2021 Broken Access Control.
- CWE-284: Improper Access Control / CWE-863: Incorrect Authorization.
- CWE-613: Insufficient Session Expiration (persistencia del estado de desbloqueo tras cambio de rol/turno).
