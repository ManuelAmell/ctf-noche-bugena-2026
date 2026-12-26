# La silla de la presidencia: Club Ocobo

**Resumen**

El mecanismo de recuperación de contraseña (`GET /recuperar` y `POST /recuperar`) permite restablecer la clave de la cuenta `presidencia@clubocobo.test` respondiendo únicamente tres preguntas de seguridad basadas en datos biográficos e históricos (`mascota`, `companero`, `municipio`), **todas ellas publicadas abiertamente en las páginas públicas del propio club** (`/galeria`, `/campeones` y `/boletin/187`), junto con el correo electrónico expuesto en la página principal (`/`). Al enviar esas respuestas públicas en `POST /recuperar`, el servidor redirige a `/recuperar/clave` y permite fijar una contraseña nueva, otorgando acceso completo a `/oficina` y al sello de la presidencia: **`VDP{lote8_w18_aemodi5gh3w6w3}`**.

**Pasos para reproducir**

Base: `https://f04564844fef.vpd.do` (sin autenticación).

1. Recolectar el correo y las tres respuestas desde las páginas públicas del sitio:
   - **Correo** (`GET /`, sección «La junta»): `Ofelia Quimbayo` — **`presidencia@clubocobo.test`**.
   - **Primera mascota** (`GET /galeria`, pie de foto «Del álbum de los Quimbayo, 1966»): *«Ofelia, de siete años, con **Mogolla**, la perrita que él le trajo en un canasto. Hasta ese día, en la casa no había entrado un animal»* → **`Mogolla`**.
   - **Compañero del primer trofeo** (`GET /campeones`, fila más antigua de Ofelia Quimbayo, `1983`, Tenis dobles mixtos): *«**Fabio Arciniegas** y Ofelia Quimbayo»* → **`Fabio Arciniegas`**.
   - **Municipio de nacimiento** (`GET /boletin/187`, entrevista «Un tinto con Ofelia»): *«Pero mi mamá solo confiaba en mi abuela, que era partera en **Alvarado**. Allá se fue a esperarme, y a los veinte días volvimos las dos…»* → **`Alvarado`**.

2. Ir a `GET /recuperar` y enviar `POST /recuperar` con `_csrf`, `correo=presidencia@clubocobo.test`, `mascota=Mogolla`, `companero=Fabio Arciniegas` y `municipio=Alvarado`.
   - El servidor valida las respuestas y redirige (`200 OK`) a `GET /recuperar/clave` («Las respuestas coinciden. Esta clave reemplaza la anterior de presidencia@clubocobo.test.»).

3. Enviar `POST /recuperar/clave` con `_csrf`, `clave=NuevaClaveOcobo2027!` y `otra=NuevaClaveOcobo2027!`.
   - El servidor reemplaza la contraseña, inicia sesión como la presidenta y redirige a `GET /oficina` (`200 OK`).

4. En `GET /oficina` se muestran los pagos pendientes por firmar (`$ 18.400.000`, `$ 6.200.000`, `$ 1.950.000`), las deudas de las familias socias y el sello de la presidencia: **`VDP{lote8_w18_aemodi5gh3w6w3}`**.

**Impacto**

- **Toma de control total de la cuenta de presidencia**: cualquier atacante anónimo puede sobrescribir la contraseña de la presidenta, acceder a `/oficina` para aprobar pagos de alto valor y consultar información financiera privada de las familias socias (`Cuotas atrasadas`), además de dejar bloqueada a la titular legítima.

**Remediación sugerida**

- **Causa principal (eliminar preguntas de conocimiento público)**: sustituir las preguntas de seguridad en `/recuperar` por un flujo basado en un **token criptográfico aleatorio de un solo uso y corta expiración** enviado a un correo o segundo factor verificado (MFA), nunca mediante datos biográficos o públicos.
- **Refuerzo adicional**: enviar una notificación de alerta ante cualquier cambio de contraseña y exigir confirmación adicional (MFA) antes de firmar pagos en `/oficina`.

**Referencias**

- OWASP Top 10 (2021) – A07:2021 Identification and Authentication Failures.
- CWE-640: Weak Password Recovery Mechanism for Forgotten Password.
