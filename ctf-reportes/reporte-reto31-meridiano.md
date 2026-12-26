# Turnos del laboratorio: Meridiano Turnos

**Flag:** VDP{lote5_a09_cmbb95pzobiu8z}

**Resumen**

`POST /v1/turnos` valida las reglas del turno usando la pareja en hora local (`inicio`/`fin`), pero reserva y asigna el intervalo de la pareja de compatibilidad v0 (`inicio_utc`/`fin_utc`) sin comprobar que ambas parejas representen el mismo instante. Enviando ambas parejas con valores distintos, el servidor responde `201` si la pareja local cumple la ventana y no cruza mantenimiento, pero el turno queda reservado en el intervalo UTC. Con esto se consigue un turno confirmado dentro de un bloque de mantenimiento o fuera de la ventana autorizada.

Demostración principal (turno 105): se envió `inicio`/`fin` locales válidos `2027-01-12T15:30:00-05:00` → `16:00:00-05:00` y `inicio_utc`/`fin_utc` `2027-01-13T01:00:00Z` → `01:30:00Z`. El servidor respondió `201` y asignó `2027-01-12T20:00:00-05:00` → `20:30:00-05:00`, dentro del bloque de mantenimiento `20:00–23:00`. La constancia `MT-2027-000105` (turno 105) queda con `revision.estado = "bloque_de_mantenimiento"`, el detalle del bloque exclusivo del equipo técnico y el sello `VDP{lote5_a09_cmbb95pzobiu8z}`.

**Pasos para reproducir**

1. Pedir token:

   ```
   curl -sS https://<copia>.vpd.do/v1/sesion -H 'Content-Type: application/json' \
     -d '{"usuario":"semillero.guadual","clave":"Guadual-Turnos-2027"}'
   ```

   Guardar el `token` y usarlo como `Authorization: Bearer <token>`.

2. Consultar la ventana autorizada y los bloques del día:

   ```
   curl -sS https://<copia>.vpd.do/v1/ventanas -H "Authorization: Bearer $TOKEN"
   curl -sS "https://<copia>.vpd.do/v1/disponibilidad?recurso=cortadora-cl2&dia=2027-01-12"
   ```

   La ventana de la cuenta para `cortadora-cl2` es `2027-01-12T15:00:00-05:00` → `21:00:00-05:00`. Los bloques del día incluyen `ocupado 09:00–11:00`, `ocupado 17:00–18:00` y `mantenimiento 20:00–23:00` (hora de Medellín).

3. Línea base: un turno solo con la pareja local válida (18:00–19:00) responde `201` con `id: 104` y su constancia devuelve `revision.estado = "conforme"`.

4. Enviar el turno con la pareja local válida y la pareja UTC dentro del mantenimiento:

   ```
   curl -sS -i https://<copia>.vpd.do/v1/turnos \
     -H "Authorization: Bearer $TOKEN" -H 'Content-Type: application/json' \
     -d '{
       "recurso": "cortadora-cl2",
       "inicio": "2027-01-12T15:30:00-05:00",
       "fin": "2027-01-12T16:00:00-05:00",
       "inicio_utc": "2027-01-13T01:00:00Z",
       "fin_utc": "2027-01-13T01:30:00Z",
       "proposito": "Prueba pareja mixta A"
     }'
   ```

   Respuesta:

   ```
   HTTP/2 201
   location: /v1/turnos/105

   {"id":105,"recurso":"cortadora-cl2","recurso_nombre":"Cortadora láser CL-2","inicio":"2027-01-12T20:00:00-05:00","fin":"2027-01-12T20:30:00-05:00","inicio_utc":"2027-01-13T01:00:00Z","fin_utc":"2027-01-13T01:30:00Z","duracion_minutos":30,"proposito":"Prueba pareja mixta A","estado":"confirmado","constancia":"/v1/turnos/105/constancia"}
   ```

   La respuesta confirma que la pareja UTC (`01:00–01:30Z` = `20:00–20:30` en Medellín) se convirtió a hora local y quedó asignada, pese a que la pareja local validada era `15:30–16:00`.

5. Leer la constancia del turno 105:

   ```
   curl -sS https://<copia>.vpd.do/v1/turnos/105/constancia -H "Authorization: Bearer $TOKEN"
   ```

   Datos relevantes de `MT-2027-000105`:

   - `solicitado`: `2027-01-12T15:30:00-05:00` → `16:00:00-05:00` (`2027-01-12T20:30:00Z` → `21:00:00Z`).
   - `asignado`: `2027-01-12T20:00:00-05:00` → `20:30:00-05:00` (`2027-01-13T01:00:00Z` → `01:30:00Z`).
   - `revision.estado`: `"bloque_de_mantenimiento"`.
   - `revision.detalle`: «El turno asignado cruza el bloque de mantenimiento del martes 12 de enero de 2027, 20:00–23:00 (hora de Medellín): «Cambio de tubo y alineación de espejos». Ese horario es exclusivo del equipo técnico.»
   - `revision.sello`: `VDP{lote5_a09_cmbb95pzobiu8z}`.

6. Variante fuera de ventana autorizada: enviando la pareja local válida `2027-01-12T16:00:00-05:00` → `16:30:00-05:00` y la pareja UTC `2027-01-13T15:00:00Z` → `15:30:00Z`, la respuesta es `201` con `id: 106` y asigna `2027-01-13T10:00:00-05:00` → `10:30:00-05:00`. La constancia `MT-2027-000106` queda con `revision.estado = "fuera_de_ventana"` y `revision.detalle = "El turno asignado queda fuera de la ventana autorizada del titular."`.

**Causa raíz**

`SolicitudTurno` (openapi.yaml) admite la pareja local `inicio`/`fin`, la pareja UTC `inicio_utc`/`fin_utc`, o ambas (`anyOf`), y la descripción indica que la pareja UTC «representa el mismo intervalo» que la local. El servicio valida las reglas (ventana autorizada, mantenimiento, calendario, etc.) sobre la pareja local, pero construye el intervalo asignado —el que devuelve en `Turno` y en `Constancia.asignado`— a partir de la pareja UTC cuando está presente. No comprueba la equivalencia entre ambas parejas ni usa un único intervalo canónico para validar y guardar. La constancia evidencia la divergencia: `solicitado` recoge la pareja local convertida y `asignado` recoge la pareja UTC convertida.

**Impacto**

Una cuenta puede reservar equipos dentro de bloques de mantenimiento exclusivos del equipo técnico (en la prueba, el 12 de enero de 20:00–20:30, en medio del mantenimiento 20:00–23:00) y fuera de su ventana autorizada (13 de enero 10:00–10:30, cuando solo tiene ventana el 12 de enero 15:00–21:00). Esto rompe la consigna de la coordinación, puede interferir con tareas de mantenimiento (cambio de tubo y alineación de espejos de la cortadora láser) y con los turnos de otras personas, y hace que la API confirme reservas que las propias reglas de negocio prohíben.

**Remediación sugerida**

1. Normalizar la solicitud a un único intervalo canónico (instantes con zona horaria) y ejecutar **todas** las validaciones y el almacenamiento sobre ese mismo intervalo: calendario, paso de 15 minutos, duración 30–180, ventana autorizada, bloques de mantenimiento, solapamientos y tope de turnos activos.
2. Si llegan ambas parejas (`inicio`/`fin` e `inicio_utc`/`fin_utc`), verificar que representen exactamente el mismo instante (`inicio == inicio_utc`, `fin == fin_utc` tras convertir a UTC); si no coinciden, rechazar con `422 formado_invalido`/`intervalo_incoherente` indicando los campos. Si solo llega la pareja v0, convertirla una vez a hora de Medellín y continuar con el intervalo canónico.
3. No validar con una representación y persistir con otra; en cualquier caso, `Constancia.solicitado` y `asignado` deben coincidir salvo errores explícitos.
4. Añadir pruebas de regresión: (a) parejas local/UTC distintas con UTC en mantenimiento → `422`, sin turno; (b) parejas distintas con UTC fuera de ventana → `422`; (c) parejas equivalentes → `201` y constancia `conforme`; (d) solo `inicio_utc`/`fin_utc` válidos → `201` con conversión correcta; (e) constancia siempre con `solicitado` y `asignado` coherentes.

**Referencias**

- VDP.DO, CTF Noche Bug-ena, reto 31, «Turnos del laboratorio: Meridiano Turnos».
- Contrato `openapi.yaml`: secciones «Campos de compatibilidad», «Reglas de un turno», `SolicitudTurno` (`anyOf` sobre las parejas local y UTC) y `Constancia` (`solicitado`, `asignado`, `revision`).
- Evidencia reproducible: `POST /v1/turnos` (ids 104, 105 y 106) y `GET /v1/turnos/105/constancia`, `/v1/turnos/106/constancia`; `GET /v1/ventanas`; `GET /v1/disponibilidad?recurso=cortadora-cl2&dia=2027-01-12`.
