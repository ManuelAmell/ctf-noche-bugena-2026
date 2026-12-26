# Reto 50 (cid 50) — Dos llaves: Caja Yarumo — Análisis frontend/estático

Análisis de solo lectura sobre la copia del grupo `https://beb96e04e360.vpd.do`.
Cuentas demo: `tesoreria` (Tesorería) y `fiscalia` (Fiscalía), cada una con su propio cookie jar temporal en `ctx/`.
Método: GET/HEAD y login normal; **no** se envió ningún POST de ceremonia, firma, clave, cancelación, ni intento fallido. Los cambios de fase que se observaron fueron producidos por otros procesos del grupo y solo se capturaron con GET (`/ceremonia/estado`, `/ceremonia`, `/actas/<id>`, `/ceremonia/<id>/mitad`).
Fecha de capturas: 2026-12-22 (UTC 16:52–17:11; hora Colombia 11:52–12:11).

---

## 1. Mapa de páginas, rutas y endpoints

### Cabeceras y controles comunes

- `Server: gunicorn`, HTML en español (`lang="es-CO"`).
- CSP estricta: `default-src 'self'; img-src 'self' data:; style-src 'self'; script-src 'self'; font-src 'self'; connect-src 'self'; frame-ancestors 'none'; form-action 'self'; base-uri 'none'; object-src 'none'`.
- `X-Frame-Options: DENY`, `X-Content-Type-Options: nosniff`, `Referrer-Policy: no-referrer`, `Cross-Origin-Opener-Policy: same-origin`, `Permissions-Policy: camera=(), microphone=(), geolocation=()`, `Cache-Control: no-store` en páginas y en `/mitad`.
- Cookie de sesión: `yarumo_sesion=<payload_b64>.<timestamp>.<firma>`; `Secure; HttpOnly; Path=/; SameSite=Lax`; cookie firmada de Flask/itsdangerous (no JWT, no localStorage). El payload Base64 es JSON:
  - anónimo: `{"_csrf":"<token>"}`
  - autenticado: `{"_csrf":"<token>","_permanent":true,"uid":"tesoreria"|"fiscalia"}`
- CSRF: token por sesión dentro del payload de la cookie. En formularios HTML clásicos viaja como campo oculto `_csrf`; en los fetch de `ceremonia.js` viaja en el header `X-CSRF-Token: <data-csrf>` y **no** hay `_csrf` dentro de los forms de clave/firma.
- No hay JS de terceros ni inline. Únicos estáticos referenciados: `/static/base.css`, `/static/yarumo.css`, `/static/ceremonia.js`, `/static/logo.svg`, `/static/yarumo.svg`. `robots.txt` devuelve 404.

### Endpoints

| Método | URL | Auth | Campos / parámetros | Notas |
|---|---|---|---|---|
| GET | `/` | pública | — | Portada; enlaza `/ingresar` y `/reglamento`. |
| GET | `/reglamento` | pública | — | Reglamento de firma conjunta. |
| GET | `/ingresar` | pública | — | Form con hidden `_csrf`, `usuario`, `clave`. |
| POST | `/ingresar` | pública | `_csrf`, `usuario`, `clave` | 303 a `/actas`; rota el cookie de sesión a `uid` autenticado. Login normal de ambas cuentas: 303. |
| POST | `/salir` | sesión | `_csrf` | Cierra sesión. |
| GET | `/actas` | sesión | — | Libro de actas (tabla). IDs observados: `AY-MYE4R`, `AY-CYEUM`, `AY-DJ76C` (corrientes pendientes), `AY-4FFV9` (reservada pendiente), `AY-UJQAQ`, `AY-F4P7W` (corrientes ejecutadas). |
| GET | `/actas/<codigo>` | sesión | — | Ficha del acta. Corriente pendiente: form `POST /ceremonias` con `_csrf` + hidden `acta=<codigo>`. Reservada: sin form, aviso “Solo la inicia el Consejo de Administración, reunido en pleno.” Ejecutada: constancia. Si hay ceremonia abierta para ella: aviso “Hay una ceremonia abierta para esta acta.” |
| GET | `/ceremonia` | sesión | — | Página de la sala según fase. Atributos clave: `#sala[data-estado="/ceremonia/estado"][data-ceremonia=<id16hex>][data-fase=<libre|espera|clave|firma>][data-csrf=<token>]`. Carga `/static/ceremonia.js` (defer). |
| GET | `/ceremonia/estado` | sesión (`Accept: application/json`) | — | JSON de estado; 401 redirige a `/ingresar`. Ver campos en §2. |
| POST | `/ceremonias` | sesión | `_csrf`, `acta=<codigo>` | Formulario de la ficha de acta. Abre ceremonia `C-XXXXXX`; redirige a `/ceremonia`. En la prueba pasiva se vio crear `e6726df6aa5357ba` para `AY-CYEUM`. |
| GET | `/ceremonia/<id>/mitad` | sesión (rol de la sesión) | — | APNG animado 640×288 con la media clave de esa llave; `Content-Type: image/png`, `Cache-Control: no-store`. Detalle en §3. |
| POST | `/ceremonia/<id>/entrar` | sesión de la otra llave | `_csrf` | Presenta la sala de espera; pasa por fase transitoria `repartiendo` y luego `clave` (3 min). |
| POST | `/ceremonia/<id>/clave` | sesión | header `X-CSRF-Token`, body `tesoreria=<mitad>&fiscalia=<mitad>` | Sin `_csrf` en el form. JS envía `Accept: application/json`. Marca `yo_lista` para la sesión; errores consumen intento. |
| POST | `/ceremonia/<id>/firma` | sesión | header `X-CSRF-Token`, body **`acta=<codigo>`** | El form `#form-firma` solo tiene el hidden `acta` y el botón “Firmar como Tesorería/Fiscalía”. JS envía `Accept: application/json`; respuesta esperada `{"terminada":true}` y luego redirige a `/ceremonia`. **Punto clave para la hipótesis principal (§4).** |
| POST | `/ceremonia/<id>/cancelar` | sesión | `_csrf` | Cancela la ceremonia abierta. |

Notas de los formularios de la sala (`ctx/snap/*clave*`, `ctx/snap2/*firma*`):

- `POST /ceremonia/<id>/clave`: `name="tesoreria"` y `name="fiscalia"`, ambos `<input type="text" class="clave" maxlength="8" autocapitalize="characters">`; aviso de alfabeto permitido: `A C E H J K P T U X Y 3 4 6 7`.
- `POST /ceremonia/<id>/firma`: `form#form-firma action="/ceremonia/<id>/firma" method="post"` con `input type="hidden" name="acta" value="<codigo_abierto>"`; no hay `_csrf` en el form (viaja en header).
- `POST /ceremonia/<id>/entrar` y `/cancelar`: forms HTML clásicos con hidden `_csrf`.

---

## 2. Máquina de estados de la ceremonia de firma conjunta

### Campos de `/ceremonia/estado`

Observados en la práctica (JSON):

```json
{
  "ceremonia": "<id16hex>|null",
  "fase": "libre|espera|repartiendo|clave|firma",
  "cerrada_ms": 0,
  "quedan_ms": 592204,
  "senal_ms": 0,
  "margen_ms": 0,
  "primera": null,
  "vencidas": 0,
  "yo_lista": false,
  "otra_lista": false
}
```

- `quedan_ms`: tiempo restante de la etapa (servidor). En `espera` ~600 s; en `clave` ~180 s; en `firma` ronda de ~60 s.
- `senal_ms`: cuenta atrás de sincronización en `firma` (los botones se habilitan cuando llega a 0); se observó ~3–5 s.
- `margen_ms`: ventana de 5 s desde la primera firma para la segunda.
- `primera`: relativo a la sesión que consulta: `"yo"`, `"otra"` o `null`. Indica quién firmó primero.
- `vencidas`: número de rondas de firma que expiraron sin la segunda firma (se observaron 0→1→2→3).
- `yo_lista` / `otra_lista`: si cada llave ya verificó la clave (relativo a la sesión).
- `cerrada_ms`: cuenta atrás de la alarma de la sala (6 min = 360000 ms) cuando está cerrada.
- Todos los plazos los lleva el servidor; `ceremonia.js` solo pinta cuentas atrás y descuenta medio viaje de red. El cliente no envía timestamps.

### Flujo

1. **`libre`** (`ceremonia:null`): `/ceremonia` dice “No hay una ceremonia abierta”. En la ficha de un acta corriente pendiente, la llave que inicia envía `POST /ceremonias` con `_csrf` + `acta=<codigo>`. Se crea un id de ceremonia (16 hex) y código visible `C-XXXXXX`.
2. **`espera`** (~10 min para que entre la otra llave): la pantalla del iniciador muestra “Esperando a la otra llave” y un form `POST /ceremonia/<id>/cancelar`; la otra llave ve “Entrar a la ceremonia” (`POST /ceremonia/<id>/entrar` con `_csrf`). Si expira, la UI muestra `data-ultima="vencida"`.
3. **`repartiendo`** (transitorio): tras `/entrar`; se reparten las dos mitades y se generan las imágenes.
4. **`clave`** (~3 min): cada dispositivo ve **su** APNG en `GET /ceremonia/<id>/mitad`, dicta su mitad y ambos escriben las dos mitades en `/clave`. Cada sesión que acierta queda `yo_lista:true`; cuando ambas están listas se pasa a `firma`. Reglas: 4 claves erróneas por ceremonia; la 5.ª cancela; máximo 4 claves repartidas cada 15 min; muchas novedades cierran la sala 6 min (`cerrada_ms`, banner `#cerrada`).
5. **`firma`**: se muestran “Firmen las dos”, `#firma`, `#texto`, `#numero`, `#form-firma` con hidden `acta` y botón “Firmar como Tesorería/Fiscalía”.
   - `senal_ms > 0`: botón deshabilitado, mensaje “Firmen juntas al llegar a cero” (si ya hubo vencidas: “Se pasaron los 5 segundos. Firmen juntas al llegar a cero.”).
   - `senal_ms == 0`: ambos habilitados.
   - Primera firma (`POST /ceremonia/<id>/firma`): `primera` pasa a `"yo"` para quien firmó y `"otra"` para el otro; `margen_ms` = 5000. El botón de quien firmó se deshabilita (“Tu firma está puesta. Falta la otra.”); el otro ve “La otra llave ya firmó. ¡Firma ahora!”.
   - Segunda firma dentro de 5 s: se ejecuta el acta, se guarda constancia (`C-XXXXXX`, “Abierta para el acta …”, primera firma, segunda firma con rol y fecha/hora, ejecutada), la fase vuelve a `libre` y el JS redirige a `/ceremonia`.
   - Si pasan los 5 s: `vencidas++`, `primera` vuelve a `null`, se arma nueva `senal_ms` y ambos firman otra vez (observado en vivo: `primera:"otra"` → `vencidas:1` → `senal_ms`; luego `primera:"yo"` → `vencidas:2`; etc.).
   - El servidor identifica el rol por la cookie de sesión (`uid`), no por un campo del formulario; el único dato de negocio que manda cada dispositivo en la firma es el hidden `acta`.

### Constancia observada (ceremonia normal)

`AY-CYEUM` ejecutada por `C-E3B158` (12:11:08, 2026-12-22):

```
Ceremonia: C-E3B158
Abierta para el acta: AY-CYEUM   (<dd class="codigo" data-abierta-con>)
Primera firma: Fiscalía · 22 de diciembre de 2026, 12:11:08
Segunda firma: Tesorería · 22 de diciembre de 2026, 12:11:08
Ejecutada: 22 de diciembre de 2026, 12:11:08
```

La constancia guarda por separado **“Abierta para el acta”** (el acta con la que se abrió la ceremonia) y el acta en cuya ficha se muestra la constancia. En el flujo normal coinciden. En `AY-UJQAQ` (ejecutada de ejemplo) también coinciden (`C-346EE7`, abierta para `AY-UJQAQ`).

---

## 3. Los “símbolos que solo se distinguen en movimiento”

- **Render/cliente**: en fase `clave`, el HTML incluye
  `<img id="mitad" src="/ceremonia/<id>/mitad" width="640" height="288" alt="Animación de puntos con la media clave de esta llave. Hay que verla en movimiento.">`.
  El botón `#ocultar` solo alterna la clase CSS `.oculta` (`visibility:hidden`) del `<img>`; no lo pausa ni lo decodifica. No hay canvas ni JS de dibujo: el APNG lo produce el servidor y el navegador solo lo reproduce.
- **Formato**: `Content-Type: image/png`, `Cache-Control: no-store`; APNG real 640×288, 1 bit por píxel, paleta de 2 colores (`#173a30` fondo verdoso, `#f4efdd` puntos claros), 80 frames, 50 ms por frame (4,0 s), loop infinito.
- **Generación**: ~2.000 manchas/puntos por frame. Hay dos poblaciones de puntos:
  - mayoría (“fondo”): movimiento coherente en una dirección;
  - minoría (“señal”): **se mueve exactamente al revés** de la mayoría y forma **4 glifos** grandes (dibujados con puntos) repartidos horizontalmente.
  - La animación cambia de dirección cada 16 frames (5 tramos de 16 frames = 0,8 s cada uno). En cada tramo, el vector de la minoría es opuesto al de la mayoría; además el vector inicial/direcciones observadas difieren entre Tesorería y Fiscalía (p. ej. en una ceremonia: Tesorería tramo 0 mayoría ≈ (dy,dx)=(-3,-0,5) y señal ≈ (+3,+0,5); Fiscalía tramo 0 mayoría ≈ (-1,3,-3) y señal ≈ (+1,3,+3)). Los puntos tienen vida corta y se regeneran, por eso no basta restar dos frames aislados.
- **Qué los identifica / alfabeto**: cada llave recibe 4 símbolos de un alfabeto de 16: `A C E H J K P T U X Y 3 4 6 7`. La llave completa son 8 símbolos (4 de Tesorería + 4 de Fiscalía). Los formularios admiten `maxlength="8"` por mitad y muestran ese alfabeto; el valor se capitaliza visualmente.
- **¿Quién valida?** El **servidor**. El JS no conoce la clave, no la guarda en el DOM y no valida nada; solo envía `tesoreria` y `fiscalia` a `POST /ceremonia/<id>/clave` con `X-CSRF-Token`. El APNG se sirve según la sesión/rol (no hay parámetro de rol en la URL); la imagen no lleva metadatos con la clave (solo chunks APNG normales: `IHDR`, `acTL`, `PLTE`, `fcTL`, `IDAT`).
- **Cómo leerlos pasivamente**: con los APNG descargados en `ctx/snap/*-mitad.bin` y `ctx/snap2/*-mitad.bin` se decodificaron los 80 frames con PIL/NumPy, se detectaron centroides de puntos, se separó la población de movimiento opuesto a la mayoría por tramos de 16 frames, se alinearon los puntos de señal con su desplazamiento acumulado y se superpusieron los 5 tramos. El resultado (imágenes de calor en `ctx/snap/*-cleantotal-blur.png`) muestra los 4 glifos de cada mitad con claridad. No se reenvió ninguna clave.

---

## 4. Reglamento visible y reglas que podrían romperse

Resumen literal de `/reglamento`:

1. **Las llaves**: Tesorería y Fiscalía, cada una de una persona, desde su propia sesión; ninguna firma sola.
2. **Las actas**: hay corrientes y reservadas; la ficha dice quién puede iniciarla; un acta ejecutada no se deshace y su constancia queda en el libro.
3. **La ceremonia**: entran las dos llaves; cada una recibe media clave (4 símbolos en movimiento); se dictan las mitades y las dos escriben la clave completa; 3 minutos.
4. **Las firmas**: con las dos claves verificadas, las llaves firman; entre una firma y la otra caben 5 segundos; si se pasan, firman otra vez.
5. **Seguridad de la sala**: 4 claves equivocadas por ceremonia (la 5.ª cancela); máximo 4 claves cada 15 minutos; muchas novedades cierran la sala 6 minutos y se muestra la cuenta atrás.

### Hipótesis 1 (PRINCIPAL): sustituir el hidden `acta` en la firma para ejecutar la reservada `AY-4FFV9`

**Regla rota**: #2 (“la ficha dice quién puede iniciarla”; la reservada `AY-4FFV9` — “Levantamiento del Fondo de Solidaridad”, $480.000.000, “Solo la inicia el Consejo de Administración, reunido en pleno” — no puede iniciarla Tesorería ni Fiscalía).

**Por qué**: el formulario de firma manda un hidden `name="acta" value="<acta_abierta>"` (`ctx/snap2/tes-firma-120935.html`, `ctx/snap2/fis-firma-120935.html`). La UI solo bloquea *abrir* la reservada en `/actas/AY-4FFV9` (no hay formulario), pero en la firma cada dispositivo reenvía el código de acta. Si el servidor ejecuta el `acta` que llega en el POST `/firma` en vez de comprobar que coincide con la ceremonia abierta, se puede abrir una ceremonia corriente normal y cambiarla por `AY-4FFV9` al firmar. La propia constancia separa “Abierta para el acta” (`data-abierta-con`) del acta ejecutada: si se explota, la ficha de `AY-4FFV9` mostrará ejecutada/constancia con “Abierta para el acta AY-MYE4R” (o la corriente usada), evidencia directa de la regla rota. Además en `yarumo.css` existe una clase `.marca` (fondo verde claro) que no aparece en ninguna página normal: es muy probable que la marca del reto se pinta con esa clase en la ficha/constancia o en `/ceremonia` al cumplirse la condición.

**Peticiones concretas para el ejecutor** (usar cookies de sesión propias de cada cuenta; `${TES_CSRF}`/`${FIS_CSRF}` son los `_csrf` de cada sesión y `X-CSRF-Token` el mismo valor; `${BASE}` = `https://beb96e04e360.vpd.do`):

1. Abrir ceremonia sobre una **corriente pendiente** (p. ej. `AY-MYE4R`; `AY-CYEUM` ya quedó ejecutada durante el análisis, usar otra pendiente como `AY-MYE4R` o `AY-DJ76C`). Con la sesión que abre (Tesorería o Fiscalía):
   ```
   POST ${BASE}/ceremonias
   Cookie: yarumo_sesion=<sesión_tes>
   Content-Type: application/x-www-form-urlencoded
   _csrf=${TES_CSRF}&acta=AY-MYE4R
   ```
   (Esperado: 303 a `/ceremonia`; `GET /ceremonia/estado` muestra `fase:"espera"` y `ceremonia:"<id>"`.)
2. La otra llave entra:
   ```
   POST ${BASE}/ceremonia/<id>/entrar
   Cookie: yarumo_sesion=<sesión_fis>
   _csrf=${FIS_CSRF}
   ```
   (Esperado: `repartiendo` → `clave`; 3 min.)
3. Como en la ceremonia normal, cada dispositivo resuelve su APNG (`GET /ceremonia/<id>/mitad`) y cuando tengan las dos mitades, cada uno envía:
   ```
   POST ${BASE}/ceremonia/<id>/clave
   Cookie: yarumo_sesion=<sesión_propia>
   X-CSRF-Token: <csrf_propio>
   Accept: application/json
   Content-Type: application/x-www-form-urlencoded
   tesoreria=<4_simbolos>&fiscalia=<4_simbolos>
   ```
   (Sin `_csrf` en el body; el header es el que usa `ceremonia.js`. Esperar `fase:"firma"`, `yo_lista:true`, `otra_lista:true` y `senal_ms:0`.)
4. **Explotación**: en la primera ronda de firma, cuando `senal_ms` llegue a 0, enviar las dos firmas casi simultáneas (dentro de 5 s) cambiando el hidden `acta` por la reservada:
   ```
   POST ${BASE}/ceremonia/<id>/firma
   Cookie: yarumo_sesion=<sesión_tes>
   X-CSRF-Token: ${TES_CSRF}
   Accept: application/json
   acta=AY-4FFV9

   POST ${BASE}/ceremonia/<id>/firma
   Cookie: yarumo_sesion=<sesión_fis>
   X-CSRF-Token: ${FIS_CSRF}
   Accept: application/json
   acta=AY-4FFV9
   ```
   Lo más seguro es enviar el `acta=AY-4FFV9` en **ambas** firmas (no se sabe si el servidor toma el acta de la primera o de la segunda petición); hacerlo en paralelo para no caer en `vencidas`. Si la primera ronda vence, el servidor reinicia con nueva `senal_ms` y se puede reintentar sin perder nada (no consume clave).
5. **Verificación**: consultar `GET /actas/AY-4FFV9` y/o `GET /ceremonia`: debe aparecer `Ejecutada`, constancia con “Abierta para el acta AY-MYE4R” (distinta del acta de la ficha) y la marca del reto (buscar en el HTML un elemento con clase `marca`, o texto de marca/flag). No enviar el reporte al CTF.

**Si el servidor rechazara `acta` no coincidente**: probar variantes mínimas y en orden, sin fuerza bruta ni reintentos masivos:
- enviar `acta=AY-4FFV9` solo en la segunda firma (o solo en la primera), por si el servidor guarda el acta en una de las dos;
- abrir directamente con `POST /ceremonias` `_csrf=...&acta=AY-4FFV9` desde Tesorería/Fiscalía (hipótesis 2);
- revisar el mensaje de error/estado devuelto para confirmar si la validación es de coincidencia o de permisos.

### Hipótesis 2 (secundaria): iniciar directamente la reservada con `POST /ceremonias`

Si el backend no valida “quién puede iniciarla” y solo la UI oculta el botón en `/actas/AY-4FFV9`, bastaría un `POST /ceremonias` con `_csrf=<csrf_propio>&acta=AY-4FFV9`; seguiría una ceremonia normal. Es un solo intento; si devuelve error de autorización, descartar. No confundir con la hipótesis 1, que no requiere que el iniciador tenga permiso sobre la reservada.

### Hipótesis 3 (menor): romper “ninguna firma sola” o la ventana de 5 s

- El servidor identifica el rol por cookie y no acepta un campo `llave`/`rol` en los forms observados; no hay parámetro de rol manipulable en `/clave` ni `/firma`.
- Aun así, si la hipótesis 1 falla, vale la pena comprobar una única vez si un mismo dispositivo puede enviar dos `POST /ceremonia/<id>/firma` seguidos (o si se puede completar con la misma sesión) y si la constancia registra dos firmas del mismo rol (rompería la regla #1). El estado `primera` sugiere que el servidor sí distingue `yo`/`otra` y debería rechazarlo, pero no se ha probado para no alterar estado.
- La ventana de 5 s no se puede manipular desde el cliente con los campos observados (no se envía timestamp); depende solo del reloj del servidor. No hay que intentar saltarla con fuerza bruta.

---

## 5. Riesgos y cuidados para el ejecutor

- **Alarma**: no enviar claves erróneas. 4 fallos por ceremonia y el 5.º cancela; además máximo 4 claves repartidas cada 15 min. Muchas novedades cierran la sala 6 min (`cerrada_ms`); la UI muestra `#cerrada`. No hacer fuerza bruta sobre `/clave`, `/entrar`, `/firma` ni login.
- **Vencimientos de firma**: se observaron 3 `vencidas` seguidas sin alarma; aun así, enviar las dos firmas en paralelo para no alargar rondas. Si una ronda expira, no hay que reabrir: el servidor pasa a nueva `senal_ms` y `primera:null`.
- **Tiempos**: `espera` 10 min; `clave` 3 min; la ronda de firma se reinicia con ~60 s. Si la ceremonia queda en `fase:"espera"` mucho tiempo, expira sola (no dejarla abierta indefinidamente; usar `POST /cancelar` si se decide abortar).
- **Estados raros / reset**: si la sala quedara en un estado inconsistente o cerrada por alarma, el reset es pedir al coordinador que apague y prenda solo esta máquina (`beb96e04e360.vpd.do`); no apagar ni prender otras copias.
- **Alcance**: solo `beb96e04e360.vpd.do`, solo el reto 50 y las dos cuentas demo. Nada de `ctf.vdp.do`, `vdp.do`, otras copias, ni DoS/fuerza bruta. No tocar perfiles de navegador del usuario; usar cookies/almacenamiento temporal propio (como `ctx/`).
- **CSRF/cookies**: no reutilizar cookies de otros procesos sin saber a qué sesión pertenecen; cada cuenta demo en su propio contexto. Tras login, el cookie cambia y el `_csrf` de la sesión autenticada es el de `data-csrf`/hidden `_csrf` de las páginas de esa sesión. En fetch de `/clave` y `/firma` el CSRF va por header `X-CSRF-Token`, no en el body.

---

## 6. Evidencia local (solo lectura)

- `root.html`, `ctx/reglamento.html`, `ctx/ingresar.html` (portada, reglamento, login).
- `ctx/tes-actas.html`, `ctx/fis-actas.html`, `ctx/*-acta-*.html` (libro y fichas, incluida `AY-4FFV9` reservada).
- `ctx/ceremonia.js` y cabeceras de estáticos (`ctx/base.css`, `ctx/yarumo.css`; clase `.marca` sin usar en páginas normales).
- `ctx/snap/*` y `ctx/snap2/*`: HTML de fases `clave` y `firma` de ambas sesiones, APNG `tes-mitad.bin`/`fis-mitad.bin` por ceremonia, estados JSON, imágenes de reconstrucción de glifos (`*-cleantotal-blur.png`).
- `ctx/snap2/tes-firma-120935.html` y `ctx/snap2/fis-firma-120935.html`: formulario de firma con `action="/ceremonia/<id>/firma"` y hidden `acta=AY-CYEUM` (ceremonia normal `C-E3B158`).
- `ctx/after-AY-CYEUM.html`: constancia de la ceremonia normal ejecutada `C-E3B158` (abierta para `AY-CYEUM`, firmas Fiscalía/Tesorería).
- No se modificó estado del servidor desde este analista; las ceremonias observadas (`d8c38069c260d8e8`/`C-F9928C` y `e6726df6aa5357ba`/`C-E3B158`) fueron abiertas/avanzadas por otros procesos del grupo y solo se consultaron con GET.

ECC-SKILLS-APPLIED: security-review,systematic-debugging,verification-loop — security-review: revisé CSRF por sesión/header, cookies HttpOnly/Secure/SameSite, CSP y autorización/negocio de actas reservadas y campo `acta` confiado en firma; systematic-debugging: reproduje y separé las fases y capturé la evidencia real del hidden `acta` en `/firma` antes de fijar la causa raíz (validación servidor del acta enviada por el cliente); verification-loop: contrasté cada hallazgo con capturas GET propias, cabeceras, HTML de ambos roles y la constancia de una ceremonia normal completada.
