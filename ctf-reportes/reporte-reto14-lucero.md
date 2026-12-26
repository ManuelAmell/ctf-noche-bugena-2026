# La sesión que no se cerró: Lucero Biblioteca

**Flag:** VDP{luc3r0_s3s10n_s3d3}

**Resumen**

Cuando un lector cierra su acceso desde el portal (`POST /acceso/cerrar`), Lucero Biblioteca solo cierra la sesión desde la que se hace el cierre: borra la cookie de esa sesión y redirige a `/ingreso`, pero las demás sesiones abiertas del lector siguen siendo válidas en el servidor. El reglamento (artículo 9) dice que «cuando el lector cierra su acceso, todas las sesiones abiertas en sus dispositivos quedan cerradas de inmediato», y el propio portal avisa «Si abriste el portal en otro dispositivo, revisa después que esa sesión también haya quedado cerrada». Con dos sesiones independientes (A y B) de `lucia.moreno@correo.test`, al cerrar desde A la sesión B sigue entrando a `GET /panel` (aunque muestre `Estado del acceso: Cerrado`), `GET /acceso`, `GET /prestamos` y `GET /constancia`: esta última devuelve la constancia de cierre con «Estado del acceso: Cerrado», «Sesiones abiertas al emitir esta constancia: 1» y el código de devolución `VDP{luc3r0_s3s10n_s3d3}`.

**Pasos para reproducir**

Base: `https://fb6fe5d52305.vpd.do`.

1. Abrir dos sesiones independientes de la lectora (dos navegadores o uno en ventana privada; en la prueba, dos cookie jars separados A y B) con `lucia.moreno@correo.test` / `LuceroDemo2026`:

   ```
   POST /ingreso   correo=lucia.moreno@correo.test   clave=LuceroDemo2026   csrf_token=<csrf>
   ```

   Cada sesión recibe su propia cookie `session` y responde `302 /panel`. En `GET /panel` (sesión A) se ve: `Estado del acceso: Activo`, `Dispositivos con acceso: 2` y dos préstamos activos (`La casa de los higuerones`, vence 2026-12-19; `Cuaderno de la ciénaga`, vence 2026-12-23). `GET /acceso` lista las dos sesiones: «Este dispositivo · Navegador del sistema · Sesión abierta el 20/12/2026 18:51» y «Otro dispositivo · Navegador del sistema · Sesión abierta el 20/12/2026 18:51».

2. Leer `GET /reglamento`: el artículo 9 dice que «Cuando el lector cierra su acceso, todas las sesiones abiertas en sus dispositivos quedan cerradas de inmediato: la red no conserva sesiones activas de un lector que cerró su acceso». El artículo 10 dice que al cerrar el acceso el lector recibe la constancia con el código de devolución de los materiales pendientes.

3. Abrir `GET /acceso/cerrar` en la sesión A. La página avisa: «Si abriste el portal en otro dispositivo, revisa después que esa sesión también haya quedado cerrada. Ahora tienes 2 sesión(es) abierta(s) con tu carné.» y muestra el formulario `POST /acceso/cerrar` con el `csrf_token` de la sesión.

4. Confirmar el cierre desde la sesión A:

   ```
   curl -sS -i -b 'session=<cookie A>' -X POST 'https://fb6fe5d52305.vpd.do/acceso/cerrar' \
     --data-urlencode 'csrf_token=<csrf de A>'
   ```

   Respuesta:

   ```
   HTTP/2 302
   location: /ingreso
   set-cookie: session=; Expires=Thu, 01 Jan 1970 00:00:00 GMT; Max-Age=0; Secure; HttpOnly; Path=/; SameSite=Lax
   ```

   La cookie de la sesión A queda borrada: con el jar A, `GET /panel` responde `302 /ingreso` (sesión cerrada).

5. Usar la sesión B (su cookie no cambió): `GET /panel` responde `200` con el panel completo y `Estado del acceso: Cerrado`, `Acceso cerrado el 20 de diciembre de 2026`, pero **`Dispositivos con acceso: 1`** y la navegación activa (`Mi ficha`, `Mis préstamos`, `Mi acceso`, `Salir`). `GET /acceso` responde `200` mostrando `Estado del acceso: Cerrado`, «Las sesiones que siguieras conservando quedarían fuera del reglamento de la red» y «Dispositivos con acceso: 1 · Este dispositivo · Sesión abierta el 20/12/2026 18:51». `GET /prestamos` sigue devolviendo los préstamos activos. En todos los casos el servidor acepta la sesión B como válida.

6. Abrir `GET /constancia` con la sesión B (la que debería haberse cerrado al cerrar el acceso):

   ```
   HTTP/2 200
   ```

   La página muestra: `Estado del acceso: Cerrado`, `Acceso cerrado el 20 de diciembre de 2026`, los dos materiales pendientes de devolución (`La casa de los higuerones`, `Cuaderno de la ciénaga`), y:

   ```
   Código de devolución
   VDP{luc3r0_s3s10n_s3d3}
   Este código cierra la cuenta en ventanilla. Es personal del tejuelo LC-2481 y se entrega una sola vez.
   ...
   Artículo 9 del reglamento: ... todas las sesiones abiertas en sus dispositivos quedan cerradas de inmediato ...
   Sesiones abiertas al emitir esta constancia: 1.
   ```

   Es decir, la sesión que sobrevivió tras el cierre sigue dentro del portal y puede emitir la constancia de cierre con el código de devolución. La propia constancia reconoce que sigue habiendo 1 sesión abierta.

7. Controles: el cierre exige sesión y `csrf_token`; con la sesión A cerrada, su cookie ya no sirve (`302 /ingreso`); no se probaron credenciales de otros lectores ni rutas de administración; el estado inicial era acceso `Activo` con 2 dispositivos, y tras el cierre de A el portal muestra `Cerrado` pero B continúa autenticada. No se modificó ningún préstamo.

**Causa raíz**

La operación de cierre de acceso solo invalida la sesión actual (limpiando/rotando la cookie del navegador que llama) y no revoca todas las sesiones del lector en el servidor: no hay una lista/almacén de sesiones por lector que se vacíe (ni una versión/epoch de sesión que invalide los tokens anteriores) al marcar el acceso como cerrado. Además, el middleware de autenticación sigue aceptando una cookie de sesión válida aunque el estado del lector sea `Cerrado`: las páginas que la sesión B abre (`/panel`, `/acceso`, `/prestamos`, `/constancia`) comprueban la cookie, no la vigencia del acceso, y renderizan el estado cerrado sin cerrar la sesión. La regla del artículo 9 exige una invalidación global e inmediata de las sesiones abiertas en otros dispositivos, y esa parte no está implementada. La constancia acaba emitiéndose desde una sesión que debería estar muerta.

**Impacto**

Un lector que cierra su acceso en un dispositivo deja vivas las sesiones de sus otros dispositivos (o de un navegador compartido, un equipo prestado, una copia de la cookie): esas sesiones siguen accediendo a sus préstamos y datos y, en particular, pueden generar la constancia de cierre con el código de devolución `VDP{luc3r0_s3s10n_s3d3}`. Esto incumple el artículo 9 y la promesa de que no quedan sesiones activas de un lector que cerró su acceso; en un caso real permitiría seguir consultando información personal y préstamos después del retiro lógico, y usar o reemitir el código de devolución de materiales. La propia constancia muestra «Sesiones abiertas al emitir esta constancia: 1», evidenciando la inconsistencia. El alcance es la cuenta de la lectora y sus sesiones; no hay IDOR ni acceso a otros lectores.

**Remediación sugerida**

1. Al confirmar `POST /acceso/cerrar`, marcar el acceso como cerrado y **revocar todas las sesiones del lector en el servidor** dentro de una transacción atómica: eliminar/invalidar todos sus registros de sesión (o incrementar un `session_epoch`/versión en la cuenta para que cualquier cookie anterior deje de validar), además de limpiar la cookie actual. Si el cierre falla, no debe quedar ninguna sesión activa.
2. En el middleware de autenticación, validar cada petición contra el almacén de sesiones y el estado del acceso (`sesion.activa && lector.acceso_abierto`), no solo la validez del token/cookie; si el acceso está cerrado, redirigir a `/ingreso` o responder `401/403` para todas las rutas autenticadas, incluidas `/constancia`, `/prestamos` y `/acceso`. Las sesiones revocadas deben dejar de listarse en «Dispositivos con acceso» (0 tras el cierre).
3. Entregar la constancia de cierre en la propia operación de cierre (respuesta/documento descargable o enlace de un solo uso firmado, o por el canal definido en sede/administración), no manteniendo sesiones abiertas en otros dispositivos; si se quiere consultar después, exigir reactivación/identificación en sede. Opcionalmente añadir revocación de cookies en todos los dispositivos y registro de auditoría del cierre (usuario, sesiones revocadas).
4. Pruebas de regresión: (a) dos sesiones A y B del mismo lector; cerrar desde A → sesión A inválida y **sesión B también** (`/panel`, `/acceso`, `/prestamos`, `/constancia` responden `302`/`401`/`403`); (b) cero sesiones activas en el servidor y «Dispositivos con acceso: 0»; (c) no se puede emitir la constancia desde una cookie anterior; (d) un cierre con la sesión B tras el cierre no cambia el estado; (e) pruebas de concurrencia/cierre en dos pestañas; (f) acceso abierto sigue funcionando y el inicio de sesión/cierre normal es idempotente.

**Referencias**

- VDP.DO, CTF Noche Bug-ena, reto 14, «La sesión que no se cerró: Lucero Biblioteca»; `/reglamento` (artículos 9 y 10), `POST /ingreso`, `GET /panel`, `GET /acceso`, `GET /acceso/cerrar`, `POST /acceso/cerrar`, `GET /prestamos`, `GET /constancia`.
- Evidencia: dos sesiones A/B abiertas (panel: `Activo`, `Dispositivos con acceso: 2`); `POST /acceso/cerrar` en A → `302 /ingreso` y `set-cookie session=; Max-Age=0`; A `GET /panel` → `302 /ingreso`; B `GET /panel` → `200` (`Estado del acceso: Cerrado`, `Dispositivos con acceso: 1`), B `GET /acceso` → `200`, B `GET /constancia` → `200` con `Sesiones abiertas al emitir esta constancia: 1` y `Código de devolución: VDP{luc3r0_s3s10n_s3d3}`.
- OWASP Top 10 2021 A07:2021 – Identification and Authentication Failures: https://owasp.org/Top10/A07_2021-Identification_and_Authentication_Failures/ · CWE-613: Insufficient Session Expiration: https://cwe.mitre.org/data/definitions/613.html
