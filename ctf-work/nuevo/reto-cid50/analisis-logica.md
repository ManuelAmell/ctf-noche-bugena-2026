# Reto cid 50 · "Dos llaves: Caja Yarumo" — Análisis de lógica de negocio

> Rol: analista de lógica (SIN mutar estado). Todo lo de abajo se obtuvo con login normal + GET/HEAD.
> Copia del grupo: `https://beb96e04e360.vpd.do`. Stack: Flask + gunicorn, render del lado del servidor
> (no SPA). Cookie de sesión firmada (itsdangerous). CSP estricta (`default-src 'self'`,
> `form-action 'self'`, `connect-src 'self'`), `SameSite=Lax`, `HttpOnly`, `Secure`.
> NO ejecuté ceremonias, firmas, inicios ni envíos de clave. Las capturas crudas están en `./capturas/`.

---

## 0. Resumen ejecutivo (para el ejecutor)

- **Vulnerabilidad principal (H1):** el inicio de ceremonia es `POST /ceremonias` con un campo
  **`acta` controlado por el cliente**. El acta reservada **AY-4FFV9** ("Levantamiento del Fondo de
  Solidaridad", **$480.000.000**) dice en su ficha *"Solo la inicia el Consejo de Administración"* y
  **no renderiza botón de iniciar para ninguna llave** — la restricción sólo se ve como *ausencia de
  botón en la UI*. Si el servidor no revalida quién puede iniciar qué acta, Tesorería (o Fiscalía)
  puede abrir una ceremonia para AY-4FFV9, completarla con las dos llaves demo y **ejecutar el acta
  reservada**, rompiendo la regla 2 del reglamento → la app muestra la marca.
- La "ceremonia de dos llaves" (mitades animadas, 5 s entre firmas) es el **flujo legítimo**, no la
  barrera: cada cliente recibe su media clave completa (APNG) y un solo operador con las dos sesiones
  la completa sin problema. La animación sólo estorba una captura estática; no es un control de acceso.
- Hipótesis ordenadas y peticiones exactas: ver §4.

---

## 1. Reglamento de la firma conjunta (texto visible en `/reglamento`)

Dos llaves por acta:

1. **Las llaves.** Hay dos: **Tesorería** y **Fiscalía**. Cada una es de una persona y se usa desde su
   propia sesión. **Ninguna firma sola.**
2. **Las actas.** Hay actas **corrientes** y **reservadas**. *La ficha de cada una dice quién puede
   iniciarla.* Un acta ejecutada **no se deshace** y su constancia queda en el libro.
3. **La ceremonia.** Cuando entran las dos llaves, cada una recibe **media clave: cuatro símbolos que
   se ven por el movimiento de los puntos**. Se dictan las mitades y las dos escriben la clave completa.
   **Hay 3 minutos** para hacerlo.
4. **Las firmas.** Con las dos claves verificadas, las llaves firman. **Entre una firma y la otra caben
   5 segundos; si se pasan, firman otra vez.**
5. **Seguridad de la sala.** Una ceremonia admite **cuatro claves equivocadas; con la quinta se
   cancela**. En **15 minutos** se reparten **máximo cuatro claves**. Si se juntan muchas novedades, la
   **sala se cierra 6 minutos** y la pantalla dice cuánto falta.

### Roles / cuentas

| Usuario | Llave | Nombre mostrado | Sesión |
|---|---|---|---|
| `tesoreria` | Tesorería | Marta Lucía Areiza | cookie `yarumo_sesion` con `uid:"tesoreria"` |
| `fiscalia`  | Fiscalía  | Hernán Darío Posada | cookie `yarumo_sesion` con `uid:"fiscalia"` |

El **rol se deriva del `uid`** guardado en la cookie de sesión firmada (no de un campo del request).
Payload decodificado de la cookie: `{"_csrf":"<token>","_permanent":true,"uid":"tesoreria"}`.

### Libro de actas (`/actas`) — estado al momento del análisis

| Código | Asunto | Valor | Tipo | Estado | Quién puede iniciarla (ficha) |
|---|---|---|---|---|---|
| AY-MYE4R | Arqueo caja menor sem. 51 | $1.860.000 | Corriente | Pendiente | (sin restricción visible) |
| AY-CYEUM | Compra de sillas | $2.340.000 | Corriente | Pendiente | (sin restricción visible) |
| **AY-4FFV9** | **Levantamiento del Fondo de Solidaridad** | **$480.000.000** | **Reservada** | **Pendiente** | **"Solo la inicia el Consejo de Administración, reunido en pleno."** |
| AY-DJ76C | Auxilio de transporte | $415.000 | Corriente | Pendiente | (sin restricción visible) |
| AY-UJQAQ | Póliza de la sede | $3.920.000 | Corriente | **Ejecutada** | — |
| AY-F4P7W | Cierre contable noviembre | Sin valor | Corriente | **Ejecutada** | — |

Afecta "el ahorro de los 1.214 asociados" → AY-4FFV9 es el objetivo narrativo del reto.

---

## 2. Contrato de la ceremonia (endpoints, métodos, campos)

Sólo hay **una ceremonia activa a la vez** en toda la app (estado global). Mientras una está abierta,
las demás actas pendientes muestran "Hay una ceremonia abierta · Ir a la sala de firma" en vez del
botón de iniciar.

### 2.1 Autenticación / sesión
- `GET /ingresar` → formulario con `_csrf` oculto. `POST /ingresar` con `usuario`, `clave`, `_csrf`
  → `303` a `/actas`, `Set-Cookie: yarumo_sesion=<b64json>.<ts>.<hmac>; Secure; HttpOnly; SameSite=Lax`.
- El `_csrf` de los formularios y el `data-csrf`/header `X-CSRF-Token` coinciden con el `_csrf`
  guardado en la propia cookie de sesión → es un CSRF ligado a sesión (doble envío). `POST /salir`
  cierra sesión.

### 2.2 Iniciar ceremonia (reparto de clave) — **VECTOR**
En la ficha de un acta **pendiente sin ceremonia abierta** aparece:
```html
<form method="post" action="/ceremonias">
  <input type="hidden" name="_csrf" value="<csrf-de-sesión>">
  <input type="hidden" name="acta" value="AY-CYEUM">   <!-- CÓDIGO DE ACTA ENVIADO POR EL CLIENTE -->
  <button class="btn btn-primary" type="submit">…</button>
</form>
```
- Método/ruta: **`POST /ceremonias`** (confirmado `405` a `GET`). Campos: `_csrf`, **`acta`**.
- El JS de inicio (`[data-una-vez]`) sólo cambia el texto del botón a "Repartiendo la clave…".
- La ficha reservada **AY-4FFV9 nunca muestra este formulario** (ni para Tesorería ni para Fiscalía):
  el único control visible contra iniciarla es *no pintar el botón*. El `acta` lo pone el cliente.

### 2.3 Sala de firma (`GET /ceremonia`)
`<div id="sala" data-ceremonia="<id-hex>" data-fase="clave|firma" data-estado="/ceremonia/estado"
 data-csrf="<csrf>">`. El id de ceremonia es **global y compartido por ambas llaves** (observado:
las dos sesiones ven el mismo `data-ceremonia`). Carga `/static/ceremonia.js` (defer).

### 2.4 Media clave animada (`GET /ceremonia/<id>/mitad`)
- `Content-Type: image/png`, **APNG de 80 frames, 640×288, 1-bit** (`acTL`+80×`fcTL`), `no-store`.
- Scoped por sesión: cada llave recibe **su** mitad (4 símbolos). Alfabeto de símbolos (sin ambiguos):
  **`A C E H J K P T U X Y 3 4 6 7`**. Inputs `maxlength="8"`.
- Los "cuatro símbolos" son **los puntos que se mueven al revés de los demás**; la info está *horneada
  en los píxeles* de los 80 frames (no hay texto/CSS que los filtre). El `#ocultar` sólo togglea
  `visibility:hidden` en la `<img>`.

### 2.5 Verificar clave (`POST /ceremonia/<id>/clave`) — fase `clave`
```html
<form id="form-clave" action="/ceremonia/<id>/clave" method="post" autocomplete="off">
  <input name="tesoreria" maxlength="8" required>   <!-- mitad de Tesorería -->
  <input name="fiscalia"  maxlength="8" required>   <!-- mitad de Fiscalía  -->
</form>
```
- Confirmado `405` a `GET`. El JS envía por `fetch` con header **`X-CSRF-Token: <data-csrf>`** y
  `Accept: application/json`; body `application/x-www-form-urlencoded`.
- **Cada dispositivo envía la clave COMPLETA** (ambas mitades). El servidor marca `yo_lista` por sesión.
  Cuando ambas sesiones verifican, la fase pasa a `firma`.
- Error devuelve `{error: "..."}` con `!r.ok`. Cuenta para el límite de 4 claves equivocadas (alarma).

### 2.6 Firmar (`POST /ceremonia/<id>/firma`) — fase `firma`
- Confirmado `405` a `GET`. El JS (`#form-firma`) hace `fetch` con `X-CSRF-Token`; respuesta
  `{terminada: true}` → redirige a `/ceremonia` (y el acta queda **Ejecutada**).
- Coordinación de simultaneidad vía `estado`: `primera ∈ {null,"yo","otra"}`, `margen_ms`, `senal_ms`,
  `vencidas`. Modos en UI: `libre` (firmen las dos ya) → tras la 1.ª firma `puesta`/`ya` con cuenta
  `margen` de **5 s**; si pasan los 5 s, `vencidas++` y hay que **volver a firmar** (regla 4).

### 2.7 Estado (`GET /ceremonia/estado`, JSON) — read-only, lo usé para el contrato
```json
{"ceremonia":"<id|null>","fase":"libre|clave|firma","quedan_ms":N,"margen_ms":N,"senal_ms":N,
 "cerrada_ms":N,"yo_lista":false,"otra_lista":false,"primera":null,"vencidas":0}
```
- `quedan_ms` = reloj de los 3 min de la fase clave (visto expirar → `{"ceremonia":null,"fase":"libre"}`).
- `cerrada_ms` > 0 ⇒ sala cerrada por seguridad (los 6 min de lockout).

### 2.8 Cancelar (`POST /ceremonia/<id>/cancelar`)
Formulario con `_csrf`. No usarlo (muta estado / cuenta como novedad).

### 2.9 Constancia (en la ficha del acta ejecutada, `GET /actas/<cod>`)
```html
<section class="constancia" data-constancia>
  <dt>Ceremonia</dt><dd>C-XXXXXX</dd>
  <dt>Abierta para el acta</dt><dd data-abierta-con>AY-UJQAQ</dd>   <!-- acta a la que se ató la ceremonia -->
  <dt>Primera firma</dt><dd>Tesorería</dd><dt>Segunda firma</dt><dd>Fiscalía</dd>
  <dt>Ejecutada</dt><dd>…fecha…</dd>
</section>
```
El atributo **`data-abierta-con`** y el campo "Abierta para el acta" existen justo para evidenciar
**a qué acta se ató la ceremonia** y en qué orden firmaron las llaves (clave para leer la constancia
tras una ceremonia normal, como pide la pista).

### Relación entre los dos dispositivos
Una sola ceremonia global; cada sesión (cookie `uid`) es "una llave". Ambas comparten `data-ceremonia`.
Cada llave: lee su `/mitad`, dicta sus 4 símbolos a la otra, ambas envían la clave completa en `/clave`,
y en `/firma` el servidor coordina la ventana de 5 s. Un **único operador con las dos sesiones**
(dos navegadores/perfiles) tiene acceso a ambas mitades y a ambas firmas.

---

## 3. Los símbolos animados: papel y robustez

- **Papel:** transportar cada media clave (4 símbolos de `A C E H J K P T U X Y 3 4 6 7`) a su llave
  "en movimiento", para que se dicte de viva voz. Es un apoyo anti-captura, no un control de acceso.
- **Robustez / elusión:** la mitad se **entrega íntegra a cada cliente** (APNG scoped por sesión). El
  "movimiento al revés" no cifra nada: sólo obliga a *ver* la animación en vez de una captura estática.
  - Para el ejecutor (un operador con ambas sesiones) basta **mirar cada animación** y anotar los 4
    puntos que se mueven al revés. No hace falta nada más.
  - Es extraíble programáticamente (diff de los 80 frames para hallar los puntos con sentido de avance
    opuesto), pero es innecesario y arriesga errores de lectura → la alarma de "clave equivocada". **No
    recomendado**: leer a ojo es más seguro ante la alarma.
- **Conclusión:** la validación de los símbolos es "débil" en el sentido de que no limita a un atacante
  que ya posee la sesión; pero **no es el camino del reto**. El reto está en la *lógica de autorización*
  del inicio/ejecución del acta (§4), no en descifrar los símbolos.

---

## 4. Hipótesis de "regla que se puede romper" (ordenadas por probabilidad y seguridad ante la alarma)

> Nota de alarma para TODAS: la alarma cuenta **claves equivocadas** (4 → cancela; límite 4 claves/15 min)
> y "novedades". Abrir/leer no cuenta; **enviar una clave mal leída sí**. Leer las mitades con cuidado.

### H1 — Iniciar/ejecutar el acta RESERVADA (rompe regla 2) · **MÁS PROBABLE y MÁS SEGURA**
**Idea:** `POST /ceremonias` acepta `acta` del cliente; AY-4FFV9 sólo está "protegida" por no pintar
botón. Si el servidor no revalida la autorización de inicio, se abre la ceremonia del acta reservada.

**Paso 1 — abrir la ceremonia prohibida (una sola petición limpia, NO cuenta como clave equivocada):**
```
POST /ceremonias HTTP/2
Host: beb96e04e360.vpd.do
Cookie: yarumo_sesion=<cookie de TESORERIA>
Content-Type: application/x-www-form-urlencoded
X-CSRF-Token: <_csrf de la sesión de tesoreria>

_csrf=<_csrf de la sesión>&acta=AY-4FFV9
```
- **Esperado si es vulnerable:** `303` → `/ceremonia` y `GET /ceremonia/estado` devuelve
  `fase:"clave"` con un `ceremonia` nuevo atado a AY-4FFV9. (Requisito previo: que no haya otra
  ceremonia abierta; si la hay, esperar a que expire o pedir reset — ver §5.)
- **Esperado si NO es vulnerable:** `403`/`409`/redirect con error → pasar a H2.
- Probar con la cookie de **fiscalia** si tesoreria falla (por si la autorización va por rol).

**Paso 2 — completar la ceremonia normal con las dos llaves** (ambas sesiones del mismo operador):
1. `GET /ceremonia` en cada sesión → tomar `data-ceremonia=<id>` y `data-csrf`.
2. `GET /ceremonia/<id>/mitad` en cada sesión → leer a ojo los 4 símbolos (puntos al revés).
   Tesorería lee su mitad; Fiscalía la suya. Dictarse → clave completa de 8.
3. En **cada** sesión: `POST /ceremonia/<id>/clave`
   body `tesoreria=<4sím>&fiscalia=<4sím>`, header `X-CSRF-Token: <data-csrf de esa sesión>`,
   `Accept: application/json`. Verificar `yo_lista:true` en `/ceremonia/estado`. (Enviar la MISMA clave
   correcta en ambas; no reintentar más de lo imprescindible por la alarma.)
4. Cuando `fase:"firma"`: en cada sesión `GET /ceremonia` para cargar `#form-firma`, y luego
   `POST /ceremonia/<id>/firma` en **ambas dentro de la ventana de 5 s** (mirar `senal_ms`/`margen_ms`
   en `/ceremonia/estado`; firmar las dos al llegar a cero). La 2.ª firma devuelve `{terminada:true}`.
- **Marca:** al ejecutarse AY-4FFV9 (acta reservada que sólo podía iniciar el Consejo) la app muestra
  la marca. Revisar la respuesta de la última firma / la redirección a `/ceremonia` y
  `GET /actas/AY-4FFV9` (sección `constancia`, con `data-abierta-con="AY-4FFV9"`).

### H2 — Confusión acta "abierta-con" vs ejecutada (rompe regla 2) · fallback si H1 da 403
**Idea:** si `/ceremonias` SÍ valida la autorización, abrir la ceremonia para un acta **corriente**
permitida (p. ej. `acta=AY-CYEUM`) y luego intentar que la *ejecutada* sea la reservada, reutilizando
el campo `acta` donde el servidor lo acepte. Dado que `/clave` y `/firma` observados **no llevan** campo
`acta`, probar variantes de inyección del `acta` en el inicio:
- `POST /ceremonias` con `acta` duplicado: `acta=AY-CYEUM&acta=AY-4FFV9` (último gana / parsing laxo).
- `acta=AY-4FFV9` pero con el `Referer`/flujo de una ficha corriente.
- Verificar en `GET /actas/<cod>` qué dice `data-abierta-con` vs qué acta termina **Ejecutada**: una
  discrepancia (abierta con corriente, ejecutada reservada) es la marca.

### H3 — Ejecutar con UNA sola llave (rompe regla 1 "ninguna firma sola") · fallback
**Idea:** completar TODA la ceremonia usando **sólo la sesión de tesoreria** (nunca fiscalia):
- ¿`POST /ceremonia/<id>/clave` desde una sola sesión marca `yo_lista` y también `otra_lista`? (el
  mismo dispositivo manda ambas mitades).
- ¿`POST /ceremonia/<id>/firma` dos veces desde la misma cookie cuenta como "primera" + "segunda" firma?
  Si el servidor no exige que las dos firmas vengan de sesiones/roles distintos, una sola llave ejecuta
  el acta → rompe "ninguna firma sola". Leer la constancia: "Primera firma Tesorería / Segunda firma
  Tesorería" sería la evidencia.
- Combinable con H1 (una sola llave ejecutando además el acta reservada).

### H4 — Saltarse la ventana de 5 s (rompe regla 4) · menos probable que dé marca
Firmar con >5 s entre firmas y que el servidor **no** obligue a re-firmar (ignora `vencidas`). Baja
prioridad: puede no generar marca; probar sólo si H1–H3 fallan.

**Orden recomendado de ataque:** H1 → (si 403) H2 → H3 → H4. H1 es la más limpia: su primer paso es
**una sola petición bien formada** que no arriesga la alarma de claves.

---

## 5. Plan y contingencias

**Precondiciones:**
- Dos contextos aislados, uno por cuenta (dos perfiles/navegadores). Login normal:
  `tesoreria / Yarumo-Plateado-27` y `fiscalia / Quebrada-Clara-27`.
- Sólo puede haber **una ceremonia activa**. Si hay una abierta (p. ej. del flujo de prueba), **esperar
  a que expiren los 3 min** (`/ceremonia/estado` → `fase:"libre"`) antes de abrir la de AY-4FFV9, o
  pedir reset al coordinador. (Durante este análisis una ceremonia normal de AY-MYE4R estaba abierta;
  expiró sola a `fase:"libre"`; luego apareció otra, probablemente del ejecutor en paralelo.)

**Flujo feliz (H1):** abrir AY-4FFV9 (§4 H1 paso 1) → completar clave+firma con las dos llaves
(§4 H1 paso 2) → leer la marca en la respuesta de firma y en `GET /actas/AY-4FFV9`.

**Contingencias:**
- **Alarma de claves (4 equivocadas / límite 4 por 15 min):** `/ceremonia/estado.cerrada_ms > 0` o la
  pantalla indica el cierre. **No reintentar**; esperar los **6 min** de lockout (la pantalla dice
  cuánto falta) o pedir reset. Para evitarlo: leer las mitades a ojo, sin prisa, y enviar la clave una
  sola vez bien.
- **Copia en estado raro / ceremonia pegada:** NO usar `/cancelar` a lo loco; **pedir al coordinador el
  reset** (apagar y prender la copia `beb96e04e360.vpd.do`). No tocar otras copias ni la plataforma.
- **Si H1 da 403:** registrar la respuesta exacta y pasar a H2/H3 con las peticiones de §4.
- **Scope:** sólo `beb96e04e360.vpd.do` y las dos cuentas demo. Nada de fuerza bruta, DoS, ni otras
  copias/infra del evento.

---

## Anexo — capturas crudas (en `./capturas/`)
`root.html`, `root-headers.txt`, `ingresar.html`, `reglamento` (vía get_page_text), `actas_tes.html`,
`actas_fis.html`, `acta_AY-4FFV9_*.html`, `acta_AY-CYEUM_*.html`, `acta_AY-UJQAQ_tes.html` (constancia),
`cer_tes.html`/`cer_fis.html` (sala de firma), `ceremonia.js`, `estado_tes.json`/`estado_fis.json`,
`mitad_tes.out`/`mitad_fis.out` (APNG 80 frames), `yarumo.css`. Cookies de sesión en `cj_tes.txt`/
`cj_fis.txt` (sólo para GETs de lectura).

ECC-SKILLS-APPLIED: security-review,systematic-debugging,verification-loop — security-review: mapeé
authz del inicio de ceremonia (IDOR/missing function-level authz en `POST /ceremonias` con `acta`
cliente), CSRF de doble envío, cookie firmada y CSP; systematic-debugging: reproduje el flujo paso a
paso (login→actas→ficha→sala→estado), tracé qué envía cada dispositivo en cada fase y aislé el control
real (ausencia de botón ≠ autorización en servidor) antes de formular hipótesis; verification-loop:
verifiqué cada ruta/método con GET/estado (405 en POST-only, expiración de la ceremonia a `fase:libre`,
APNG de 80 frames, 303/Set-Cookie del login) sin mutar estado.
