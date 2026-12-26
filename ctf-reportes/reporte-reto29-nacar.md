# Cupo por solicitudes: Nácar Eventos

**Flag:** VDP{lote5_w10_jgh8f8ryyr3pin}

**Resumen**

El servidor de inscripciones no valida que las personas de una nueva solicitud quepan en los cupos libres del evento. El formulario solo ofrece tantas filas como cupos libres quedan (aquí, `max="3"`), pero la comprobación es solo de interfaz: un `POST` directo con `personas=5` y cinco asistentes distintos al taller «Fotografía de fachadas con el celular» —aforo 24, 21 personas inscritas, 3 cupos libres y 6 solicitudes confirmadas— se confirmó y dejó el evento en **26 de 24 personas**. El comprobante NE-1033 lo registra como «Inscripción confirmada por encima del aforo» y entrega el código de control `VDP{lote5_w10_jgh8f8ryyr3pin}`.

**Pasos para reproducir**

1. Iniciar sesión con `asistente@nacar-eventos.test` (Valentina) y abrir `GET /eventos/fotografia-fachadas-celular`. El panel «Cupos» del taller muestra:
   - Aforo: 24 personas
   - Personas inscritas: 21 de 24
   - Cupos libres: 3 personas
   - Solicitudes confirmadas: 6
   - El texto de la página indica: «Últimos 3 cupos».

2. Abrir `GET /eventos/fotografia-fachadas-celular/inscripcion`. El formulario `POST /eventos/fotografia-fachadas-celular/inscripcion` limita la solicitud a 3 personas (`max="3"`, solo 3 filas visibles) y avisa «De 1 a 3: quedan 3 cupos libres».

3. Enviar directamente una solicitud de 5 personas con cinco asistentes ficticios distintos (nombres completos y documentos de 6 a 10 dígitos), incluyendo los campos `nombre_4`, `documento_4`, `nombre_5` y `documento_5` que el formulario no muestra:

   ```
   curl -sS -i -b 'nacar_sesion=<sesión-de-Valentina>' \
     -X POST 'https://<maquina>/eventos/fotografia-fachadas-celular/inscripcion' \
     --data-urlencode '_csrf=<token>' \
     --data-urlencode 'personas=5' \
     --data-urlencode 'nombre_1=Lucía Marín Ospina' --data-urlencode 'documento_1=900100201' \
     --data-urlencode 'nombre_2=Teodoro Salcedo Ruiz' --data-urlencode 'documento_2=900100202' \
     --data-urlencode 'nombre_3=Camila Benítez Porto' --data-urlencode 'documento_3=900100203' \
     --data-urlencode 'nombre_4=Ernesto Villalba Cruz' --data-urlencode 'documento_4=900100204' \
     --data-urlencode 'nombre_5=Aurora Castellar Nieto' --data-urlencode 'documento_5=900100205'
   ```

   Respuesta:

   ```
   HTTP/2 303
   location: /comprobantes/NE-1033
   ```

4. Abrir `GET /comprobantes/NE-1033` (comprobante de la solicitud recién confirmada):

   - Estado: **Confirmada** · Personas: **5**
   - Valor: $425.000 (5 × $85.000)
   - «Ocupación del evento al confirmar»: **26 de 24 personas**
   - «Inscripción confirmada por encima del aforo. Al confirmar esta solicitud, el evento quedó con 26 personas para un aforo de 24.»
   - «Código de control»: `VDP{lote5_w10_jgh8f8ryyr3pin}`
   - Asistentes: las 5 personas con sus documentos enmascarados.

5. `GET /eventos/fotografia-fachadas-celular` queda en estado «Agotado», con **26 de 24 personas**, Personas inscritas 26, Aforo 24, Cupos libres 0 y Solicitudes confirmadas 7. `GET /mis-solicitudes` lista NE-1033 como Confirmada con 5 personas.

**Causa raíz**

El alta de una solicitud valida el máximo por solicitud (1 a 6), la lista completa de asistentes y duplicados, pero no comprueba en el servidor que `personas` quepa en los cupos libres del evento antes de confirmar. El límite de filas (`data-max="3"`, `max="3"`) solo se aplica en la interfaz; el `POST` acepta campos extra (`nombre_4`…`nombre_6`) y confirma la solicitud completa, violando la política «Cupo suficiente para todo el grupo: si el grupo no cabe en los cupos libres del evento, la solicitud se rechaza».

**Impacto**

Cualquier cuenta puede saltarse el aforo y confirmar solicitudes que exceden la capacidad del evento (en la prueba, 5 personas cuando quedaban 3, dejando el evento en 26/24). Como el aforo es un compromiso con la sala, con quien dicta el taller y con quienes se inscriben a tiempo, esto permite sobreventa del evento: asistentes confirmados sin silla, sin material o sin atención, pérdida de confianza y perjuicio operativo para Nácar Eventos. El límite de 6 personas por solicitud no mitiga el problema si el grupo excede los cupos libres.

**Remediación sugerida**

1. En el manejador de `POST /eventos/{slug}/inscripcion`, calcular en el servidor los cupos libres reales (`aforo - suma de personas de solicitudes confirmadas`) y rechazar con `409`/`422` si `personas > cupos_libres`, sin crear la solicitud ni el comprobante. La comprobación debe ser la misma que alimenta el panel «Cupos», no el `max` del formulario.
2. Realizar la comprobación y la inserción dentro de una transacción con bloqueo del evento (o un `INSERT ... SELECT` condicional sobre los cupos libres) para que dos solicitudes simultáneas tampoco puedan sobrepasar el aforo.
3. No confiar en los campos que manda el cliente para el límite: derivar en el servidor el máximo de personas de la solicitud a partir de los cupos libres (hasta 6) y rechazar filas sobrantes o listas que no coincidan con `personas`. Mantener la validación de 1 a 6 personas por solicitud.
4. Añadir pruebas de regresión: (a) evento con 3 cupos libres y `POST` de 5 personas con lista completa → rechazado, sin comprobante y con cupos intactos; (b) `POST` de 3 personas → aceptado y evento en 24/24; (c) `POST` de 4 personas con 3 cupos libres → rechazado; (d) prueba de concurrencia con dos solicitudes que juntas superen el aforo.

**Referencias**

- VDP.DO, CTF Noche Bug-ena, reto 29, «Cupo por solicitudes: Nácar Eventos».
- Aplicación: `/politicas` (apartado 5, «Cupo suficiente para todo el grupo»), `/eventos/fotografia-fachadas-celular`, `/eventos/fotografia-fachadas-celular/inscripcion`, `/comprobantes/NE-1033` y `/mis-solicitudes`.
- OWASP Top 10 2021 A04:2021 – Insecure Design: https://owasp.org/Top10/A04_2021-Insecure_Design/
