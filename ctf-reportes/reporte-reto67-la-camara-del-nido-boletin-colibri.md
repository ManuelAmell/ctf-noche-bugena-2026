# Reto 67 · WEB · «La cámara del nido: Boletín Colibrí» (49 pts) — Reporte #312

- **Evento:** CTF Noche Bug-ena de VDP.DO · Grupo AREPATECH
- **Reto / cid:** 67 / 96 (WEB, 49 pts)
- **Reporte:** #312 · REPORTE ACEPTADO · EXCELENTE (100 %)
- **Enviado por:** Daniel (@nosedimetuxd) · 23 dic 2026, 09:10:01 GMT-5
- **Estado:** Resuelto por el grupo (puntos canjeados)

> **Veredicto de Meow-Meow:** Buen trabajo: identifican correctamente que los enlaces de baja y de acceso comparten el mismo tipo de código sin indicar ni comprobar su propósito, y lo demuestran paso a paso hasta el escritorio de la editora, con impacto y remediación en el servidor bien planteados. Como mejora, pueden añadir la prueba opcional de usar el código de baja propio en la dirección de entrar para reforzar la causa, y enmascarar parte de los códigos al publicar el reporte. El reporte queda aceptado.

---
# Toma de cuenta de la editora por confusión de propósito de tokens firmados (`/baja` vs `/entrar/enlace`) — Boletín Colibrí

**Flag / Clave de la cámara del nido:** `VDP{lote8_w24_47cw5qbfs2lx5d}`

## Resumen

La aplicación web de Boletín Colibrí (`https://ff331505ba07.vpd.do/`) utiliza enlaces firmados (`?t=<payload_base64url>.<firma>`) tanto para cancelar la suscripción al final de cada correo (`/baja`) como para iniciar sesión sin contraseña (`/entrar/enlace`). Sin embargo, ambos endpoints emiten y validan tokens con la **misma estructura de payload** (`{"correo":"...","envio":"..."}`) sin incluir un campo de propósito (`purpose`/`accion`), sin claves de firma diferenciadas por endpoint y sin expiración ni un solo uso.

Adicionalmente, en la sección pública `/lectores/cartelera` ("Ver lo que pegó don Eliécer") se encuentra publicado un correo reenviado originalmente dirigido a la editora (`rosalba@boletincolibri.test`), el cual conserva su enlace personal de baja (`/baja?t=...`). Al reutilizar ese mismo parámetro `t` en el endpoint `/entrar/enlace`, el servidor autentica al atacante como **Rosalba Tibavisco**, redirige a `/escritorio` y expone la clave de la cámara del nido (`VDP{lote8_w24_47cw5qbfs2lx5d}`), el borrador inédito del número 48 y las estadísticas de suscriptores.

---

## Pasos para reproducir

### 1. Suscribirse y comparar los tokens de `/baja` y `/entrar/enlace`

1. Suscribirse en `https://ff331505ba07.vpd.do/` con un correo de prueba (por ejemplo `ana@ejemplo.test` o `luis@ejemplo.test`).
2. Abrir `https://ff331505ba07.vpd.do/bandeja` y revisar los dos correos generados:
  - El correo de **Bienvenida** incluye un enlace de inicio de sesión:
    ```text
    https://ff331505ba07.vpd.do/entrar/enlace?t=eyJjb3JyZW8iOiJhbmFAZWplbXBsby50ZXN0IiwiZW52aW8iOiIzNGRhZmEifQ.ASNb6y_OrjZXM1mNVdD6Z_cZlXUSdYuLIFDl7FC4fvk
    ```

  Payload decodificado: `{"correo":"ana@ejemplo.test","envio":"34dafa"}`
  - El boletín **N.º 47** incluye al pie un enlace de baja:
    ```text
    https://ff331505ba07.vpd.do/baja?t=eyJjb3JyZW8iOiJhbmFAZWplbXBsby50ZXN0IiwiZW52aW8iOiIxNDdiODQifQ.LVa4uhdysNyx6HCRc-V7ydMb1FcA5yPU_W23ogCYVwI
    ```

  Payload decodificado: `{"correo":"ana@ejemplo.test","envio":"147b84"}`

3. **Contraste de acceso normal (lector):** al ingresar con el enlace de un lector común (p. ej. `luis@ejemplo.test`), se accede únicamente a `/suscripcion` con rol `Lector`; la barra de navegación muestra `Mi suscripción` y `Salir`, sin acceso a `/escritorio`.

En ambos tokens, el payload contiene únicamente `correo` y `envio` (un identificador corto de envío), sin ningún campo que restrinja el token a `baja` o `entrar`.

### 2. Localizar el enlace `/baja` de la editora en `/lectores/cartelera`

1. Navegar a `https://ff331505ba07.vpd.do/lectores` y abrir el enlace **"Ver lo que pegó don Eliécer"** (`https://ff331505ba07.vpd.do/lectores/cartelera`).
2. En el correo reenviado dirigido a `Rosalba Tibavisco <rosalba@boletincolibri.test>` (*N.º 44: Dos horas en un balcón*, 27 de noviembre de 2026) aparece al final su enlace personal de baja:
  ```text
  https://ff331505ba07.vpd.do/baja?t=eyJjb3JyZW8iOiJyb3NhbGJhQGJvbGV0aW5jb2xpYnJpLnRlc3QiLCJlbnZpbyI6Ijc3OGFiNiJ9.m2dzje6ZffHpd0T5rf0M_Q8Ku84ujB8kQinrt0v3FNM
  ```

Payload decodificado: `{"correo":"rosalba@boletincolibri.test","envio":"778ab6"}`

### 3. Reutilizar el token de `/baja` en `/entrar/enlace` para suplantar a la editora

1. Cerrar cualquier sesión previa (`Salir`) y visitar directamente la ruta de inicio de sesión usando el token `t` extraído del enlace de baja de Rosalba:
  ```text
  https://ff331505ba07.vpd.do/entrar/enlace?t=eyJjb3JyZW8iOiJyb3NhbGJhQGJvbGV0aW5jb2xpYnJpLnRlc3QiLCJlbnZpbyI6Ijc3OGFiNiJ9.m2dzje6ZffHpd0T5rf0M_Q8Ku84ujB8kQinrt0v3FNM
  ```

2. El servidor valida la firma del token sin verificar si fue emitido para iniciar sesión o para darse de baja, inicia sesión como **Rosalba Tibavisco** y redirige (HTTP `200`) a `https://ff331505ba07.vpd.do/escritorio`.

### 4. Leer la clave de la cámara del nido en `/escritorio`

En `https://ff331505ba07.vpd.do/escritorio` se muestra el panel privado de la editora con:

- **Clave de la cámara del nido:** `VDP{lote8_w24_47cw5qbfs2lx5d}` (*"Abre la imagen en vivo y la ubicación del árbol."*)
- El **Borrador del número 48** (programado para no enviarse antes del 8 de enero) y la tabla de lectores por municipio.

---

## Impacto

- **Toma de cuenta administrativa (Account Takeover) sin contraseña:** cualquier visitante puede autenticarse como la editora y acceder a `/escritorio`, obteniendo la clave `VDP{lote8_w24_47cw5qbfs2lx5d}` que revela la transmisión en vivo y la ubicación exacta del nido (poniendo en riesgo el abandono de los pichones si se divulga).
- **Alcance extensible a todos los suscriptores:** dado que los enlaces `/baja?t=...` se incluyen en todos los correos y no caducan, cualquier boletín reenviado o compartido por un suscriptor expone un token válido para iniciar sesión en su cuenta mediante `/entrar/enlace`.

---

## Remediación sugerida

### Corrección de la causa raíz (servidor)

1. **Separación estricta de propósito (`purpose` / `scope`) y contexto de firma:**
  - Incluir un campo explícito en el payload firmado que indique la acción permitida (por ejemplo, `"accion": "entrar"` vs. `"accion": "baja"`), o utilizar claves criptográficas / separación de dominio HMAC distintas por cada operación.
  - En `/entrar/enlace`, rechazar cualquier token cuyo propósito no sea exactamente `"entrar"`.

2. **Expiración breve y un solo uso para enlaces de inicio de sesión:**
  - Asignar a los tokens de `/entrar/enlace` un tiempo de vida corto (`exp`, p. ej. 10–15 minutos) y un identificador único (`jti`) que se invalide en servidor tras el primer uso.
  - Los enlaces de `/baja` deben limitarse exclusivamente a desuscribir (idealmente mediante confirmación por `POST` con token de un solo uso), nunca otorgar una sesión autenticada.

### Controles adicionales de defensa en profundidad

1. **Sanitizar correos antes de publicarlos:** eliminar o enmascarar los enlaces personalizados (`/baja?t=...`) antes de mostrar mensajes reenviados en espacios públicos como `/lectores/cartelera`.
2. **Protección reforzada para el rol de editora:** requerir un mecanismo de autenticación más robusto (contraseña + segundo factor MFA) para acceder a `/escritorio`, evitando que el panel administrativo dependa únicamente de un enlace enviado por correo electrónico.

---

## Referencias

- **OWASP Top 10 (2021):** A07:2021 — *Identification and Authentication Failures*
- **CWE-287:** *Improper Authentication*
- **CWE-613:** *Insufficient Session Expiration*
- **CWE-345:** *Insufficient Verification of Data Authenticity*
