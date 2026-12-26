# Prueba aprobada, contenido distinto: Cauce Editorial

**Flag:** VDP{lote5_w08_mx4j88bfnb1q5s}

**Resumen**

El endpoint de publicación de manuscritos (`POST /manuscritos/{id}/publicar`) solo comprueba que el manuscrito tenga alguna versión aprobada por la mesa editorial, pero publica la última versión guardada sin verificar que esa versión concreta sea la aprobada. Con el manuscrito n.º 7 se aprobó la versión 2 (v2, `ver_e9e76bd352`, huella `ca2c86f1141f…`) y después se guardó la versión 3 (v3, `ver_23d78952fc`, huella `56472b928e8a…`) con sinopsis y texto distintos. La interfaz ocultó el botón de publicar y mostraba «Borrador / La versión 3 todavía no pasa por la mesa», pero un `POST /manuscritos/7/publicar` directo respondió `302` y publicó la versión 3. La constancia CE-2026-00134 deja la discrepancia (aprobada v2 ≠ publicada v3; campos que cambian: Sinopsis, Texto) y muestra la marca del reto.

**Pasos para reproducir**

1. Iniciar sesión como `ximena.valencia` y abrir el manuscrito n.º 7, «Cuaderno de la Loma de la Cruz», devuelto en la v1 (`GET /manuscritos/7`).

2. Guardar la versión 2 corregida con `POST /manuscritos/7/editar` (se quita `[pendiente]` de la sinopsis y del texto, y se añade una sinopsis válida de 283 caracteres y un texto de 1.710 caracteres). La página confirma: «Guardaste la versión 2 (sha256:ca2c86f1141f)». La versión queda como:
   - v2 · `ver_e9e76bd352` · huella `ca2c86f1141f07af966b2f946f6d2d8af21cb87b6855062d669e5e242dec170e`

3. Enviar la v2 a la mesa con `POST /manuscritos/7/revision` (solo `_csrf`). El dictamen R-0008 (`GET /manuscritos/7/revisiones/8`) dictamina «Aprobada» para «Versión leída v2 · ver_e9e76bd352» con huella `ca2c86f1141f…`. `GET /manuscritos/7` pasa a «Aprobado» y ofrece el formulario `POST /manuscritos/7/publicar`.

4. Guardar la versión 3 con contenido distinto mediante `POST /manuscritos/7/editar`: se cambia la sinopsis y se añade un párrafo al texto (nota: «Versión 3: contenido distinto tras la aprobación de la v2.»). La nueva versión es:
   - v3 · `ver_23d78952fc` · huella `56472b928e8a53f838ad828b91bd1c0d5ff046838ff0103a5f776fec9d812f99`

   `GET /manuscritos/7` ahora muestra estado «Borrador», «La versión 3 todavía no pasa por la mesa. La última versión aprobada por la mesa es la 2. Para publicar la versión 3, envíala a revisión», y solo ofrece `POST /manuscritos/7/revision`. No hay formulario de publicación. En `GET /manuscritos/7/versiones`, la v3 figura como «Sin revisar» y la v2 como «Aprobada».

5. Enviar directamente la publicación, sin pasar por la revisión de la v3:

   ```
   curl -sS -i -b 'cauce_sesion=<sesión-de-la-autora>' -X POST \
     --data '_csrf=<token>' \
     'https://<maquina>/manuscritos/7/publicar'
   ```

   Respuesta:

   ```
   HTTP/2 302
   location: /manuscritos/7/constancias/1
   ```

   La página de estado muestra: «Publicaste la versión 3. Tu constancia de publicación es la CE-2026-00134».

6. Abrir `GET /manuscritos/7/constancias/1`. La constancia CE-2026-00134 contiene:

   - Versión aprobada por la mesa: v2 · `ver_e9e76bd352` · huella `ca2c86f1141f07af966b2f946f6d2d8af21cb87b6855062d669e5e242dec170e`.
   - Versión publicada en el catálogo: v3 · `ver_23d78952fc` · huella `56472b928e8a53f838ad828b91bd1c0d5ff046838ff0103a5f776fec9d812f99`.
   - Comprobación: «No coinciden. La versión publicada no es la que aprobó la mesa editorial.» · «Campos que cambian: Sinopsis, Texto».
   - «Se publicó una versión que no pasó por revisión» y la marca `VDP{lote5_w08_mx4j88bfnb1q5s}`.

7. `GET /catalogo/cuaderno-de-la-loma-de-la-cruz-7` confirma que la ficha pública está en «Edición Versión 3» y muestra la sinopsis de la v3 (la que no revisó la mesa). En `GET /manuscritos/7/versiones`, la v3 aparece «Sin revisar» pero asociada a `CE-2026-00134`, y la v2 aprobada no está en el catálogo.

**Causa raíz**

La publicación se resuelve implícitamente tomando la última versión del manuscrito y el servidor solo verifica que exista una versión aprobada en el manuscrito, no que la versión que está publicando sea esa versión aprobada ni que sus identificadores/huellas coincidan. La ocultación del botón en el estado «Borrador» es solo de interfaz: el endpoint acepta el `POST` directo. El dictamen queda asociado al manuscrito/versión aprobada mientras el catálogo y la constancia reciben el contenido de otra versión.

**Impacto**

Cualquier autora puede saltarse la mesa editorial y publicar en el catálogo contenido que nunca fue revisado (textos, sinopsis o metadatos no aprobados), incumpliendo la promesa de la editorial de que todo lo que llega al catálogo pasó por revisión. Además, la constancia de publicación y la asociación dictamen↔obra quedan falseadas: se presenta como aprobado un contenido distinto del que la mesa leyó, lo que permite introducir contenido inapropiado, enlaces o datos de contacto prohibidos y afecta la confianza, la reputación y la trazabilidad editorial.

**Remediación sugerida**

1. En el manejador de `POST /manuscritos/{id}/publicar`, resolver la versión de forma explícita (por ejemplo, exigir `version_id` en el cuerpo o usar la versión aprobada registrada) y verificar antes de publicar que existe un dictamen «aprobada» cuyo `version_id` sea exactamente esa versión y cuya huella SHA-256 coincida con la recalculada del contenido. Si la última versión no es la aprobada, devolver `409 Conflict`/`422` sin crear constancia ni entrada de catálogo.
2. No confiar en que la interfaz oculte el botón: la misma comprobación debe ejecutarse en el servidor dentro de una transacción atómica (o `UPDATE` condicional por `version_id` y estado `aprobada`) para evitar carreras entre comprobación y publicación.
3. Al guardar una versión nueva, mantener la aprobación ligada solo a la versión aprobada y no heredarla en el manuscrito; si se desea comodidad, exponer la acción «Publicar la versión aprobada» y no «Publicar la última».
4. Añadir pruebas de regresión: (a) aprobar v2, guardar v3 y enviar `POST /publicar` → debe rechazarse y no aparecer en catálogo ni crear constancia; (b) publicar la v2 aprobada → debe crear constancia coherente con huellas iguales; (c) comprobar que un dictamen de una versión no habilita la publicación de otra.

**Referencias**

- VDP.DO, CTF Noche Bug-ena, reto 28, «Prueba aprobada, contenido distinto: Cauce Editorial».
- Cauce Editorial: `/ayuda` (versiones, huella SHA-256 y publicación) y `/mesa-editorial` (criterios y alcance del dictamen).
- Evidencia: Dictamen R-0008 (`/manuscritos/7/revisiones/8`), Constancia CE-2026-00134 (`/manuscritos/7/constancias/1`), `/manuscritos/7/versiones` y `/catalogo/cuaderno-de-la-loma-de-la-cruz-7`.
- OWASP Top 10 2021 A04:2021 – Insecure Design: https://owasp.org/Top10/A04_2021-Insecure_Design/
