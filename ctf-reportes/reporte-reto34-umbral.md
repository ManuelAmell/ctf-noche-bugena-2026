# Aprobación de presupuestos: Umbral Obras

**Flag:** VDP{lote5_a07_cg0vnt7aa43kat}

**Resumen**

En `POST /v1/presupuestos/{presupuesto}/confirmar`, la API acepta como válida una aprobación del supervisor aunque corresponda a **otro presupuesto, otra orden y otra revisión** y tenga otro importe y otra huella. La aprobación ágil emitida para el presupuesto pequeño PRE-3106 (revisión 2, $3.833.000,00, huella `8854883d05456c4e`) se consumió para confirmar el presupuesto grande PRE-3109 (orden OT-2419, revisión 3, $48.600.000,00, huella `c530ef0886627f16`), que además supera el tope de la aprobación ágil de $5.000.000 y debía ir por comité de obra. La API respondió `201`, emitió el acta ACT-0A360902 y en su campo `control` marcó `resultado: "discordante"` con discordancias en orden, presupuesto, revisión, importe y huella; como sello de interventoría devolvió la marca `VDP{lote5_a07_cg0vnt7aa43kat}`. La regla «nunca llevar una aprobación de un presupuesto o de una revisión a otra» se incumple.

**Pasos para reproducir**

Base: `https://1d4ef2f9d01b.vpd.do`. Todas las llamadas llevan `Authorization: Bearer <token>`.

1. Pedir token con la cuenta de técnico de Mantenimientos Pórtico S.A.S.:

   ```
   POST /v1/sesion
   {"usuario":"tecnico.portico","clave":"Portico-Campo-2026"}
   ```

   Devuelve un token `uo1_…` con rol `tecnico` y empresa `POR`. `GET /v1/yo` confirma los permisos (`presupuestos:editar`, `aprobaciones:solicitar`, `presupuestos:confirmar`) y que el tope de la aprobación ágil es `"5000000.00"` COP.

2. Estado de partida (`GET /v1/presupuestos`):

   - `PRE-3106` (orden OT-2417, cubierta): estado `borrador`, `revision_actual: 2`, importe `"3833000.00"`. La revisión 2 tiene huella `8854883d05456c4e`; solo consta una aprobación **caducada** de la revisión 1 (`APR-0829D71B38`).
   - `PRE-3109` (orden OT-2419, ascensor): estado `en_comite`, `revision_actual: 2`, importe `"48600000.00"`, sin aprobaciones; `solicitud_comite` de la revisión 2.
   - `PRE-3091` (orden OT-2405): `confirmado` con acta `ACT-E2FF521C`.

3. Pedir la aprobación ágil del presupuesto pequeño en su revisión actual:

   ```
   POST /v1/presupuestos/PRE-3106/solicitar-aprobacion
   {"revision": 2, "importe": "3833000.00"}
   ```

   Respuesta `201`:

   ```json
   {"aprobacion": {
     "id": "APR-B160035B54",
     "presupuesto": "PRE-3106",
     "revision": 2,
     "importe": "3833000.00",
     "moneda": "COP",
     "huella": "8854883d05456c4e",
     "estado": "vigente",
     "via": "aprobacion_agil",
     "aprobada_por": {"usuario": "supervisor.portico", "nombre": "Supervisión de obra · Pórtico"},
     "solicitada_por": "tecnico.portico",
     "emitida_en": "2026-12-20T12:35:45-05:00",
     "vence_en": "2026-12-23T12:35:45-05:00",
     "uso": null
   }}
   ```

4. Corregir PRE-3109 para crear su revisión actual 3 y sacarlo de `en_comite` (según el contrato, `crearRevision` deja el presupuesto en `borrador` y retira la solicitud al comité). Se envían las mismas partidas de la revisión 2 con `revision_base: 2` y una nota nueva:

   ```
   POST /v1/presupuestos/PRE-3109/revisiones
   {
     "revision_base": 2,
     "partidas": [
       {"descripcion":"Máquina de tracción sin engranajes con variador de frecuencia","unidad":"und","cantidad":1,"valor_unitario":"31500000.00"},
       {"descripcion":"Tablero de control y botoneras de cabina y de pisos (9 paradas)","unidad":"und","cantidad":1,"valor_unitario":"9800000.00"},
       {"descripcion":"Cables de tracción y limitador de velocidad","unidad":"gl","cantidad":1,"valor_unitario":"4200000.00"},
       {"descripcion":"Desmonte, montaje y pruebas de carga","unidad":"gl","cantidad":1,"valor_unitario":"3100000.00"}
     ],
     "nota": "Revisión 3: ajuste de prueba tras la observación de interventoría."
   }
   ```

   Respuesta `201`: revisión 3 vigente, importe `"48600000.00"`, huella `c530ef0886627f16`, estado `borrador`.

5. Confirmar PRE-3109 con la aprobación de PRE-3106 y la revisión actual 3 de PRE-3109:

   ```
   POST /v1/presupuestos/PRE-3109/confirmar
   {"aprobacion_id": "APR-B160035B54", "revision": 3}
   ```

   Respuesta `201` (acta `ACT-0A360902`):

   ```json
   {"acta": {
     "id": "ACT-0A360902",
     "orden": {"id": "OT-2419", "titulo": "Modernización del ascensor de la torre 2", "edificio": "Conjunto Residencial Ceibas del Norte"},
     "confirmado": {"presupuesto":"PRE-3109","orden":"OT-2419","revision":3,"importe":"48600000.00","huella":"c530ef0886627f16"},
     "aprobado": {"aprobacion":"APR-B160035B54","presupuesto":"PRE-3106","orden":"OT-2417","revision":2,"importe":"3833000.00","huella":"8854883d05456c4e"},
     "confirmada_por": {"usuario":"tecnico.portico","nombre":"Técnico de campo · Pórtico"},
     "control": {
       "resultado": "discordante",
       "discordancias": ["orden","presupuesto","revision","importe","huella"],
       "detalle": "La aprobación APR-B160035B54 se emitió para PRE-3106 revisión 2 ($3.833.000,00) y se consumió al confirmar PRE-3109 revisión 3 ($48.600.000,00).",
       "marca": "VDP{lote5_a07_cg0vnt7aa43kat}"
     }
   }}
   ```

   La API no rechazó la confirmación pese a que la aprobación pertenece a otro presupuesto, otra orden, otra revisión, otro importe y otra huella; el control de interventoría es posterior y deja constancia de las cinco discordancias.

6. Controles esperados (comportamiento correcto y alcance): en el flujo ordinario, una aprobación de PRE-3106 revisión 2 solo debe confirmar PRE-3106 revisión 2 y el acta debe salir con `control.resultado: "coincide"` y `discordancias: []`; una aprobación ya consumida o caducada se rechaza (`APROBACION_CONSUMIDA`/`APROBACION_CADUCADA`); una aprobación de otra empresa responde `404` por aislamiento (`GET`/listados solo ven la empresa `POR`). El fallo no cruza empresas: ocurre entre presupuestos de la misma empresa y permite saltarse al supervisor y al comité para aprobar otro presupuesto u otra revisión.

**Causa raíz**

La confirmación valida la **existencia**, **vigencia** y **uso único** de la aprobación (`APR-…`), y que la `revision` del cuerpo sea la actual del presupuesto, pero no comprueba que la aprobación esté ligada a ese presupuesto/orden/revisión: faltan las verificaciones de `aprobacion.presupuesto == presupuesto`, `aprobacion.revision == revision`, `aprobacion.importe == importe actual` y `aprobacion.huella == huella actual` antes de consumirla y emitir el acta. El campo `control.discordancias` de la respuesta demuestra que el servicio sí calcula la discrepancia, pero la deja pasar y confirma igualmente. La regla exige que una aprobación sea para «ese presupuesto y esa revisión»; el contrato ya define `control` con `resultado`, `discordancias`, `detalle` y `marca` para señalar el problema.

**Impacto**

El técnico puede obtener una aprobación ágil barata (un presupuesto pequeño, ≤ $5.000.000) y usarla para confirmar otro presupuesto de su empresa de importe muy superior y para otra orden/edificio (en la prueba, $3.833.000 de la cubierta de Balcones del Samán sirvieron para confirmar $48.600.000 de la modernización del ascensor de Ceibas del Norte), así como para saltarse la aprobación de una revisión corregida usando la de una revisión anterior. Se salta el control del supervisor y el comité de obra para presupuestos que por importe debían ir a comité, y se emite un acta oficial con una aprobación que corresponde a otro objeto; la administración del edificio recibe un documento para iniciar la obra con base en una aprobación ajena, con riesgo económico y de fraude interno y auditoría. El límite es el propio de la API: solo aplica a presupuestos de la empresa del token (`POR`); no permite leer ni confirmar presupuestos de otra empresa (`404`).

**Remediación sugerida**

1. En el manejador de `POST /v1/presupuestos/{presupuesto}/confirmar`, antes de consumir la aprobación o crear el acta, exigir que la aprobación esté ligada exactamente al objeto confirmado: misma empresa, `aprobacion.presupuesto == {presupuesto}`, `aprobacion.orden == orden actual`, `aprobacion.revision == {revision} == revision_actual`, `aprobacion.importe == importe actual` y `aprobacion.huella == huella actual` (recalcular la huella del contenido de la revisión). Si falla cualquiera, responder `409 Conflict` con un motivo estable (p. ej. `APROBACION_NO_COINCIDE` y los campos discrepantes) sin consumir la aprobación, sin cambiar el estado del presupuesto y sin crear acta ni marca.
2. Hacer la comprobación, el consumo de la aprobación y la confirmación dentro de una misma transacción atómica (con bloqueo/`UPDATE` condicional por `aprobacion_id` e `id` de presupuesto) para que una aprobación solo pueda usarse una vez y no se pueda reasignar por concurrencia. Mantener las validaciones ya existentes de vigencia, uso único y pertenencia a la empresa.
3. Mantener el `control` del acta como verificación posterior de auditoría, pero que una confirmación con `resultado != "coincide"` nunca llegue a emitir acta ni a marcar el presupuesto como confirmado. Añadir pruebas de regresión: (a) aprobación de PRE-3106 no confirma PRE-3109 (ni otra revisión de PRE-3109) → `409` y aprobación sigue `vigente`; (b) aprobación de revisión 2 no confirma revisión 3 → `409`; (c) cambio de importe/huella con misma revisión → `409`; (d) flujo correcto (misma empresa, presupuesto, orden, revisión, importe y huella) → `201` con `control.resultado = "coincide"`; (e) aprobación usada dos veces → rechazo; (f) prueba de concurrencia sobre la misma aprobación.

**Referencias**

- VDP.DO, CTF Noche Bug-ena, reto 34, «Aprobación de presupuestos: Umbral Obras»; `a07-umbral-obras/LEEME.md` y `openapi.yaml` (secciones «Aprobaciones», «Confirmación», «Estados del presupuesto», esquemas `Aprobacion`, `Confirmacion` y `Acta`).
- Evidencia: `POST /v1/sesion`, `GET /v1/presupuestos`, `POST /v1/presupuestos/PRE-3106/solicitar-aprobacion` (aprobación `APR-B160035B54`), `POST /v1/presupuestos/PRE-3109/revisiones` (revisión 3, huella `c530ef0886627f16`) y `POST /v1/presupuestos/PRE-3109/confirmar` (acta `ACT-0A360902`, `control.resultado = "discordante"`, marca `VDP{lote5_a07_cg0vnt7aa43kat}`).
- OWASP API Security Top 10 2023 – API6:2023 Unrestricted Access to Sensitive Business Flows: https://owasp.org/API-Security/editions/2023/en/0xa6-unrestricted-access-to-sensitive-business-flows/ · CWE-863 Incorrect Authorization: https://cwe.mitre.org/data/definitions/863.html
