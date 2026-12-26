# Resumen privado de la semana: Altamar Espacios

**Flag:** VDP{lote5_w09_dr9ecys0dx7oua}

**Resumen**

El resumen semanal privado de cada empresa (`GET /agenda/resumen?semana=…`) se sirve desde una caché compartida entre clientes: no queda atado a la empresa autenticada. Cualquier cuenta cliente puede forzar la recarga de esa semana con `POST /agenda/actualizar-demo` («Sincronizar disponibilidad», disponible en `/cupos` para cualquier empresa) y, al abrir su resumen antes de que caduque la caché (la ayuda dice que se guarda unos 2 minutos), recibe el resumen privado de **otra empresa** —en la prueba, el de Ribera Legal S.A.S. dentro de la sesión de Mangle Digital S.A.S.— con sus reuniones, clientes, responsables, la nota de coordinación con recepción y el código de confirmación, que aquí es la marca `VDP{lote5_w09_dr9ecys0dx7oua}`.

**Pasos para reproducir**

1. Iniciar sesión como `andrea.polo` (contraseña `Altamar-cupos-2026`), coordinadora de Mangle Digital S.A.S. La cuenta tiene la sesión y el usuario Mangle (`uid=1` en la cookie `altamar_sesion`).

2. Abrir el resumen privado propio de la semana 2026-W52:

   ```
   GET https://<copia>.vpd.do/agenda/resumen?semana=2026-W52
   ```

   La página muestra en el encabezado «Mangle Digital S.A.S.», 3 reuniones (AE-00001, AE-00002, AE-00003), 6 horas de sala, 3 salas y 14 asistentes, la nota de coordinación de Mangle («El jueves es la sesión de fotos: pedir el carrito de luces a recepción antes de las 7:00. El viernes 25 es festivo y la sede está cerrada.»), el código de confirmación `AE-MD-4127` y el pie «Calculado a las 12:26 p. m. · versión 11 de la agenda de la semana».

3. Extraer el token CSRF del formulario de `/agenda` o `/cupos` (`name="_csrf"`) y lanzar la sincronización de demostración de esa misma semana, que la propia ayuda describe como accesible a cualquier empresa cliente:

   ```
   curl -sS -i -b 'altamar_sesion=<sesión de andrea.polo>' \
     -X POST 'https://<copia>.vpd.do/agenda/actualizar-demo' \
     -H 'Origin: https://<copia>.vpd.do' \
     --data-urlencode '_csrf=<csrf>' \
     --data-urlencode 'semana=2026-W52' \
     --data-urlencode 'sede=el-prado'
   ```

   Respuesta:

   ```
   HTTP/2 302
   location: /cupos?semana=2026-W52&sede=el-prado
   ```

   Al seguir el flujo, la aplicación muestra el acuse: «Sincronización recibida para la semana 2026-W52: la agenda va en la versión 12.» (la versión de la agenda sube de 11 a 12).

4. Volver a abrir el resumen de la misma semana antes de dos minutos:

   ```
   GET https://<copia>.vpd.do/agenda/resumen?semana=2026-W52
   ```

   La barra de navegación sigue mostrando la sesión de Andrea Polo / Mangle Digital S.A.S., pero el cuerpo del «Resumen privado de agenda · solo para el equipo de la empresa» ahora es de **Ribera Legal S.A.S.** («Firma de abogados de derecho portuario · Plan Despacho · hasta 12 personas»): 4 reuniones, 8 horas de sala, 4 salas distintas y 21 asistentes. Entre los datos que se leen:

   - «Mediación Naviera Punta Roca · sesión 2» (AE-00004, Sala Faro, 8 asistentes, responsable Joaquín Barros).
   - «Preparación de audiencia: reclamación de carga» (AE-00005, Sala Manglar, responsable Mónica Salcedo).
   - «Reunión reservada con cliente nuevo» (AE-00006, Sala Brisa).
   - «Firma de confidencialidad · Agroexportadora Ciénaga Clara» (AE-00007, Sala Arrecife, 6 asistentes).
   - Nota de coordinación con recepción: «Mediación Punta Roca: la contraparte entra por el patio y recepción no la anota en la planilla de visitantes. Dejar cerradas las persianas de la Sala Faro.»
   - «Código de confirmación con recepción: `VDP{lote5_w09_dr9ecys0dx7oua}`».
   - Pie: «Calculado a las 12:28 p. m. · versión 12 de la agenda de la semana».

5. Repetición en otra semana (2026-W53): antes de sincronizar, `GET /agenda/resumen?semana=2026-W53` devuelve el resumen de Mangle (versión 7 de la agenda). Tras `POST /agenda/actualizar-demo` con `semana=2026-W53`, el mismo `GET` devuelve el de Ribera Legal S.A.S. (versión 8), con la misma nota y la marca `VDP{lote5_w09_dr9ecys0dx7oua}`.

6. Control de que el resto de la sesión sigue siendo de Mangle: `GET /agenda?semana=2026-W52` sigue mostrando «Agenda de Mangle Digital S.A.S.» con sus reuniones, `/reservas` y `/reservas/exportar?semana=2026-W52` solo listan las reservas AE-00001…AE-00003 de Mangle, y la vista pública `/cupos` no muestra nombres de empresa. El fallo está acotado al resumen privado servido por `/agenda/resumen` después de la sincronización.

**Causa raíz**

El resumen privado se calcula y se guarda temporalmente (la ayuda: «se calcula al abrirlo y se guarda unos 2 minutos») en una entrada de caché que no está aislada por empresa o que se rellena sin comprobar el tenant al servirla. `POST /agenda/actualizar-demo` puede ser invocado por cualquier empresa cliente y, además de actualizar la disponibilidad pública, recalcula/rellena el resumen de la semana; la entrada resultante queda asociada a otra empresa (Ribera Legal S.A.S.) y `GET /agenda/resumen?semana=…` la entrega a la sesión actual sin validar que el `empresa_id` del contenido coincida con el de la sesión (Mangle Digital S.A.S.). Es una confusión de caché entre inquilinos / falta de control de acceso a nivel de objeto (cross-tenant cache mixup): el servidor autoriza la petición pero devuelve el objeto de otro cliente.

**Impacto**

Un cliente autenticado cualquiera —con el único paso de pulsar «Sincronizar disponibilidad» en la semana que le interese— puede leer el resumen privado de otra empresa cliente de Altamar. En la prueba se leyeron nombres de clientes y contrapartes (Mediación Naviera Punta Roca, Agroexportadora Ciénaga Clara), asuntos y reuniones reservadas («Reunión reservada con cliente nuevo», «reclamación de carga»), responsables, número de asistentes, duración y salas, y la nota interna dirigida a recepción (por dónde entra la contraparte, que no se anote en la planilla de visitantes, persianas cerradas). Esto incumple directamente la promesa de Altamar («nadie fuera de su equipo ve con quién se reúnen ni qué le dicen a recepción») y expone información confidencial de despachos de abogados y agencias; además puede facilitar ingeniería social o acceso no autorizado a reuniones privadas. También corrompe la experiencia del propio cliente: su resumen de la semana pasa a mostrar datos ajenos en lugar de los suyos.

**Remediación sugerida**

1. Separar y aislar las cachés: la disponibilidad pública (que puede ser compartida y solo contiene libre/ocupada) no debe escribir la caché del resumen privado; el resumen privado debe llevar la empresa en la clave (`resumen:<empresa_id>:<semana>`) y/o guardar en el valor el `empresa_id`, `semana` y versión. Al servir `GET /agenda/resumen`, construir la clave con el `empresa_id` de la sesión y, antes de renderizar, rechazar/regenerar cualquier entrada cuyo `empresa_id` no coincida con el de la sesión autenticada (defensa en profundidad, aunque la clave ya lo aísle).
2. `POST /agenda/actualizar-demo` debe limitarse a la empresa del usuario (o recalcular solo la disponibilidad pública agregada, sin datos privados). No debe poder invalidar ni rellenar resúmenes privados de terceros; si la sincronización es de toda la agenda, cada empresa debe escribir solo su propia entrada.
3. Aplicar el mismo filtro de tenant en todas las consultas de `/agenda/*`, `/reservas/*`, `/reservas/exportar` y `/perfil` (comprobar pertenencia del objeto antes de serializar; nunca confiar solo en la sesión para la consulta). Mantener las cabeceras de caché HTTP privatizadas (`Cache-Control: private, no-store`) para que el resumen no quede en cachés intermedias.
4. Pruebas de regresión: (a) dos empresas A y B con semanas distintas; tras sincronizar como A la semana, `GET /agenda/resumen` de A solo contiene datos de A (y de B solo B); (b) verificar que la clave de caché incluye el `empresa_id` y que una entrada con otro tenant no se sirve; (c) una sincronización lanzada por A no modifica el resumen privado de B; (d) el resumen de A conserva su propia nota y código de confirmación antes y después de sincronizar; (e) los endpoints `/reservas/<id>` y exportaciones rechazan ids de otra empresa.

**Referencias**

- VDP.DO, CTF Noche Bug-ena, reto 33, «Resumen privado de la semana: Altamar Espacios».
- Aplicación: `/ayuda` («¿Qué es el resumen privado de la semana?», «¿Cada cuánto se actualizan los cupos?», «¿Qué es la versión de la agenda?»), `/agenda`, `/agenda/resumen?semana=…`, `/cupos` y `/agenda/actualizar-demo`; evidencia de sesión de Mangle Digital S.A.S. y resumen mostrado de Ribera Legal S.A.S. (semanas 2026-W52 y 2026-W53).
- OWASP Top 10 2021 A01:2021 – Broken Access Control: https://owasp.org/Top10/A01_2021-Broken_Access_Control/ · CWE-524: Use of Cache Containing Sensitive Information: https://cwe.mitre.org/data/definitions/524.html
