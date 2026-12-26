# Jeroglífico: Archivo Caracolí

**Resumen**

La API de solo lectura de Archivo Caracolí comprueba correctamente que el lector autenticado (`invitada`) pertenezca al arreglo `lectores` de la ficha solicitada directamente en `GET /v1/fichas/<id>?corona=puente` (rechazando con `400 image/png` la consulta directa de la ficha restringida `FC-EFWXU7M`), pero **omite esa misma verificación de `lectores` al expandir la ficha enlazada mediante `?corona=flor`**. Al consultar `GET /v1/fichas/FC-GDH64HV?corona=flor` —ficha pública para `invitada`— la API incluye el objeto completo de su ficha enlazada `FC-EFWXU7M` (`"lectores": ["custodia"]`), exponiendo su contenido reservado y la marca **`VDP{lote7_a13_55vwrpzygc9u4w}`**.

**Pasos para reproducir**

Base: `https://ae3923219aca.vpd.do`, con el token de `invitada` obtenido en `GET /mesa`: `Authorization: Bearer acl_4q9377q7hnhnjqaa9achdrnn`.

1. Consultar `GET /v1/fichas` sin parámetros: responde `400 image/png` indicando el parámetro faltante `?sombrero=<número>`.
2. Listar las fichas disponibles con `GET /v1/fichas?sombrero=10` (`200 application/json`), que devuelve 4 fichas en la mesa, entre ellas `FC-GDH64HV` («Balsada de la fiesta grande»).
3. Consultar `GET /v1/fichas/FC-GDH64HV` sin parámetros: responde `400 image/png` documentando los modos de consulta `?corona=puente` (ficha sola) y `?corona=flor` (ficha con su enlazada).
4. Consultar `GET /v1/fichas/FC-GDH64HV?corona=puente` (`200 application/json`): muestra `"lectores": ["invitada", "custodia"]` y `"enlazada": {"id": "FC-EFWXU7M"}`.
5. Verificar que el acceso directo a la ficha enlazada está bloqueado: `GET /v1/fichas/FC-EFWXU7M?corona=puente` devuelve `400 image/png` (la API sí comprueba `lectores` sobre la ficha raíz).
6. Solicitar la expansión de la ficha enlazada sobre la ficha permitida: `GET /v1/fichas/FC-GDH64HV?corona=flor` (`200 application/json`). La API valida `lectores` solo en `FC-GDH64HV` y devuelve completo el objeto `enlazada`:
   - `id`: `FC-EFWXU7M`
   - `titulo`: `Dónde se guardan las imágenes`
   - `lugar`: `Reservado`
   - `lectores`: `["custodia"]`
   - `guardianes`: datos sensibles de las familias que custodian las imágenes
   - `sello_de_custodia`: **`VDP{lote7_a13_55vwrpzygc9u4w}`**

**Impacto**

- **Lectura no autorizada de fichas reservadas (BOLA en expansión de relaciones)**: la lectora `invitada` (y cualquier usuario con acceso a una ficha que enlace a una ficha restringida) puede leer información confidencial reservada exclusivamente para `custodia` (`guardianes`, ubicaciones y `sello_de_custodia`).
- **Abuso sistemático**: la falla afecta a cualquier ficha enlazada a través del parámetro `?corona=flor`, permitiendo eludir de forma repetible la lista de control de acceso (`lectores`).

**Remediación sugerida**

- **Causa principal (autorización en objetos enlazados)**: antes de expandir y serializar `enlazada` cuando se usa `?corona=flor`, verificar en el servidor que el lector autenticado esté incluido en `enlazada.lectores`; si no tiene permiso, devolver `enlazada: null` (o únicamente `{ "id": "..." }` si la referencia es pública, sin sus campos privados).
- **Refuerzo adicional**: aplicar el filtro de `lectores` directamente en la capa de consulta/serialización de fichas para que toda lectura de un registro pase por la misma comprobación de permisos, independientemente del endpoint o parámetro de expansión.

**Referencias**

- OWASP API Security Top 10 (2023) – API1:2023 Broken Object Level Authorization (BOLA).
- CWE-639: Authorization Bypass Through User-Controlled Key / CWE-200: Exposure of Sensitive Information to an Unauthorized Actor.
