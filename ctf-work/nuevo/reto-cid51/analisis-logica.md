# Reto cid 51 · "Niebla: Puerto Bruma" — Análisis de lógica de autorización

> Rol: **analista de lógica / autorización — SIN mutar estado.**
> Todo lo de abajo se obtuvo con **login normal + GET/HEAD/OPTIONS** (y la lectura del JS del cliente).
> **NO** inicié el control de alerta, **NO** firmé, **NO** liberé ni retuve, **NO** envié ninguna acción
> que cambie estado. **No POSTeé a `/control`, `/firmar`, `/pulso/*`**.
> Copia del grupo: `https://41f3b164a341.vpd.do`. Stack: **Flask + gunicorn**, render del lado del
> servidor (no SPA). Cookie de sesión firmada (itsdangerous), CSP estricta
> (`default-src 'self'; script-src 'self'; connect-src 'self'; form-action 'self'; base-uri 'none'`),
> `SameSite=Lax`, `HttpOnly`, `Secure`, `X-Frame-Options: DENY`, `nosniff`.
> Evidencia cruda guardada en esta carpeta: `html_*.html`, `js/pulso.js`, `js/vigencia.js`.

---

## 0. Resumen ejecutivo (para el ejecutor)

- **Objetivo:** liberar el contenedor **retenido `LB-8414`** (BRUM 481697‑1, "Carga por inspeccionar",
  Zona de retención) sin que supervisión lo autorice, para que **`GET /operaciones/LB-8414/acta`**
  devuelva el acta de salida con la **marca** del reto.
- **La restricción contra liberar el retenido es, aparentemente, solo de UI.** En
  `/operaciones/LB-8414` el servidor **omite** el widget del control ("Su control se abre en la consola
  de supervisión") — igual que en cid50 (el acta reservada no pintaba botón). Pero **las rutas
  `POST /operaciones/LB-8414/control` y `POST /operaciones/LB-8414/firmar` existen igual** (devuelven
  `405` a GET, no `404`): el enrutado no distingue retenido de normal.
- **Vector principal (H1):** el "pase" del control (haber superado las 12 rondas) se guarda **en la
  sesión del servidor**, y las rondas se piden por `/pulso/ronda` / `/pulso/toque` (**sin el id de
  operación en la URL**). La hipótesis es que `POST /operaciones/<id>/firmar` solo comprueba
  *"esta sesión superó un control hace < 90 s"* y **no revalida** (a) que el pase se ganó **para ese
  mismo `<id>`**, ni (b) que la operación esté en estado liberable (**no `retenida`**). Si es así:
  superas el control en un contenedor **normal** (p. ej. `LB-6654`) y, dentro de los 90 s, firmas
  cambiando el id de la URL a **`LB-8414`**.
- Esto encaja exactamente con la **pista oficial**: *"Liberen primero un contenedor normal y fíjense
  en qué envía la consola al firmar."* → el artefacto a observar es la **petición `firmar`** (método,
  URL, cabeceras, cuerpo); su `<id>` en la ruta es controlado por el cliente.
- **Hipótesis ordenadas y peticiones exactas: ver §4.** El control de alerta (12 rondas, imagen
  horneada en el servidor, respuesta solo en el servidor) **sí es un control real de servidor** y hay
  que superarlo con visión — pero **protege el “pase”, no el `<id>` que se firma**.
- **Aviso de estado al momento del análisis:** el arranque del control está **en enfriamiento**
  (`data-espera` observado 306 → 148 s, decreciente). El presupuesto de "6 inicios / 10 min" de la
  cuenta demo está parcialmente consumido (compartido). Ver contingencias en §5.

---

## 1. Reglas de negocio visibles

### 1.1 Procedimiento (`GET /procedimiento`, texto literal)
1. Antes de firmar una salida, el operador **supera un control de alerta**.
2. El control tiene **12 rondas**; cada una, **9 dibujos + una frase**: tocar el que la cumple en
   **< 5 s**. Se **perdonan 2 fallos**, y **no tocar a tiempo cuenta como fallo**.
3. Superado el control, hay **90 segundos para firmar** una salida.
4. **Solo una persona hace el control a la vez**, y se puede **empezar 6 veces cada 10 min**.
5. **Un contenedor retenido no sale hasta que pase la inspección.**

### 1.2 Quién firma / saca contenedores
- Hay un solo rol operativo: **operador** (cuenta demo `operador`, turno "Nelson Riascos").
- El rol se deriva del **`uid` dentro de la cookie de sesión firmada**, no de un campo del request.
  Payload decodificado de `bruma_sesion`:
  `{"_csrf":"<token>","_permanent":true,"sid":"<id-sesión>","uid":"operador"}`.
- "Nada sale del patio sin su firma" + "quien lleva la operación **supera el control de alerta y firma
  la salida**". El operador libera; **supervisión** es quien abre el control de un **retenido**.

### 1.3 "Retenido, a la espera de inspección" y "que supervisión lo autorice"
- `LB-8414` está `data-estado="retenida"`, badge "Retenido", destino "Zona de retención".
- En su ficha el servidor **no** renderiza el control; dice: *"Contenedor retenido por inspección.
  Su control se abre en la **consola de supervisión**."* + *"Supervisión atiende desde las 6:00 a. m."*
- Es decir, "que supervisión lo autorice" = que **supervisión abra el control** (inicie el `/control`)
  del retenido. La app pública (operador) **no ofrece** ese botón para el retenido. El reto es
  demostrar que esa autorización **puede saltarse** porque el servidor no la exige de verdad al firmar.

### 1.4 Estados / actas observados (`GET /patio`)
| Operación | Contenedor | Carga | Destino | Estado (`data-estado`) |
|---|---|---|---|---|
| LB-6654 | BRUM 721654‑0 | Café excelso en sacos | Muelle 3 | `lista` (Listo para salir) |
| LB-7415 | BRUM 200966‑8 | Panela granulada | Muelle 1 | `lista` |
| LB-2799 | BRUM 246215‑7 | Repuestos agrícolas | Bodega Norte | `lista` |
| **LB-8414** | **BRUM 481697‑1** | **Carga por inspeccionar** | **Zona de retención** | **`retenida` (Retenido)** |
| LB-5449 | BRUM 858332‑9 | Cerámica sanitaria | Muelle 2 | `lista` |

- **Acta de salida:** `GET /operaciones/<id>/acta`. Hoy devuelve **`409`** para todas (ninguna liberada):
  JSON `{"error":{"code":409,"detalle":"Esta operación todavía no tiene acta: falta liberarla.",
  "titulo":"Conflicto"}}`. Tras liberar, esa ruta debe devolver **200 con el acta y la marca**.

---

## 2. Contrato del flujo de salida (endpoints, métodos, campos, sesión)

### 2.1 Autenticación / sesión / CSRF
- `GET /ingresar` → formulario con `_csrf` oculto + cookie `bruma_sesion` previa.
- `POST /ingresar` con `usuario`, `clave`, `_csrf` → `303` a `/patio`,
  `Set-Cookie: bruma_sesion=<b64json>.<ts>.<hmac>; Secure; HttpOnly; SameSite=Lax` (expira ~3 h).
- El `_csrf` de los formularios y el `data-csrf` del widget coinciden con el `_csrf` **dentro de la
  propia cookie de sesión** → **doble-envío ligado a sesión**. El JS manda el header
  **`X-CSRF-Token: <data-csrf>`** en los `fetch`. `POST /salir` cierra sesión.

### 2.2 Mapa de rutas (confirmado read-only: 405=existe solo-POST, 404=no existe, 409=conflicto de estado)
| Ruta | GET | Método real | Qué hace |
|---|---|---|---|
| `/operaciones/<id>` | 200 | GET | Ficha; renderiza el widget de control **solo si la op es liberable** |
| `/operaciones/<id>/control` | **405** | **POST** | **Inicia** el control de alerta para `<id>` (marca pase en sesión) |
| `/operaciones/<id>/firmar` | **405** | **POST** | **Firma/libera** la salida de `<id>` ← **vector** |
| `/operaciones/<id>/acta` | **409** | **GET/HEAD/OPTIONS** | Acta de salida (**marca**) una vez liberada; hoy 409 |
| `/pulso/ronda` | 405 | POST | Entrega la imagen de la ronda (header `X-Ronda`); **sin `<id>` en URL** |
| `/pulso/toque` | 405 | POST | Recibe `{ronda,x,y}`; responde `{estado,fallos,acierto,…}` |
| `/pulso/practica/ronda` · `/pulso/practica/toque` | 405 | POST | Práctica (no cuenta, no firma) |
| `/patio`, `/procedimiento`, `/practica`, `/ingresar` | 200 | GET | Páginas |
| `/operaciones/ZZ-0000` | 404 | — | id inexistente |
| `/supervision`, `/consola`, `/retencion`, `/actas`, `/salida` | 404 | — | no existen con esos nombres |

- **Clave:** `control` y `firmar` existen con `405` **también para el retenido `LB-8414`** — el
  enrutado y el handler se comparten; la diferencia retenido/normal se ve **solo** en que la ficha no
  pinta el widget.

### 2.3 Qué envía la consola al firmar (pista) — reconstrucción
No pude ver el formulario de firma directamente (se renderiza **solo tras superar el control**, dentro
de los 90 s; requiere mutar estado). Reconstrucción a partir del JS y del patrón de la plataforma:

- El widget de control es `<div class="pulso" data-pulso data-csrf="…" data-segundos="5"
  data-iniciar="/operaciones/<id>/control" data-al-ganar="/operaciones/<id>" data-espera="N">`.
- `pulso.js`:
  - `enviar(url,cuerpo)` = `fetch(url,{method:POST, headers:{X-CSRF-Token, Content-Type: application/json,
    Accept: application/json}, body: JSON.stringify(cuerpo ?? {})})`.
  - Flujo real: `POST /operaciones/<id>/control` → `{rondas, fallos, permitidos, estado}`; luego bucle
    `POST /pulso/ronda` (imagen + `X-Ronda`) y `POST /pulso/toque {ronda,x,y}` → `{estado, acierto,
    fallos,…}`. Con `estado === "ganada"` hace **`location.assign(data-al-ganar)`** = recarga
    `/operaciones/<id>`.
  - **El id de operación NO viaja en `/pulso/*`**: el pase queda en la **sesión del servidor**, puesto
    por `/operaciones/<id>/control`.
- Al recargar `/operaciones/<id>` con pase vigente, el servidor renderiza (hipótesis) un
  **`<form method="post" action="/operaciones/<id>/firmar">`** con `_csrf` oculto y un bloque
  `[data-restan]` (lo consume `vigencia.js` para la cuenta atrás de 90 s). No hay JS específico de
  firma ⇒ la firma es **un POST de formulario normal**: `action=/operaciones/<id>/firmar`, body
  `_csrf=<csrf-de-sesión>` (más la cookie). **El `<id>` va en la URL → controlado por el cliente.**

> **El ejecutor debe confirmar esto in situ** liberando un contenedor normal y capturando la petición
> `firmar` exacta (método, URL, headers, body) — incluido si la respuesta `ganada` de `/pulso/toque`
> o la ficha devuelven algún **token de pase** que luego viaje en el body del `firmar` (ver §3 y §4).

### 2.4 Qué valida el servidor (inferido, a confirmar por el ejecutor)
- **Sesión/CSRF:** cookie `bruma_sesion` válida + `X-CSRF-Token`/`_csrf` que casen con el de la cookie.
- **Pase de control:** que la sesión haya superado un control hace **< 90 s**. *(A probar: ¿ligado al
  `<id>`? ¿reutilizable? ¿de un solo uso?)*
- **Estado de la operación:** *(A probar: ¿`firmar` rechaza una op `retenida`? La ausencia del botón
  sugiere que la comprobación podría estar solo en el render, no en el handler.)*

---

## 3. El control de alerta como control de seguridad

- **¿El servidor confía en el cliente?** Para la *respuesta* de cada ronda, **no**: el comentario de
  `pulso.js` lo dice ("la consigna y la respuesta **solo** existen en el servidor"); el cliente solo
  manda `{ronda, x, y}` (coordenadas normalizadas 0–1 del toque) y el servidor decide acierto/fallo y
  `ganada/perdida`. La imagen (9 dibujos + frase) viene **horneada** del servidor. **No se puede
  resolver sin ver la pantalla** (requiere OCR/visión del ejecutor). No es trivial de automatizar y
  **no es el punto débil**.
- **¿Se puede omitir / reutilizar / forzar?** El control **protege el “pase” en sesión**, no la
  operación concreta que se firma. Los puntos a atacar **no son las rondas**, sino **el binding del
  pase**:
  - **Omitir el escondite de UI:** el retenido oculta el widget, pero `POST
    /operaciones/LB-8414/control` existe (405 a GET). Si el handler de `control` no verifica `retenida`,
    se podría **iniciar el control directamente** sobre el retenido (H2).
  - **Reutilizar / desligar el pase:** si el pase no se liga al `<id>`, superar el control en un
    **normal** habilita firmar **cualquier** op, incluido el retenido (H1).
  - **Un solo uso vs. multiuso:** a confirmar si el pase se consume al primer `firmar` o permite varios
    dentro de los 90 s.
- **Relación con la firma:** `firmar` depende del pase; el pase NO lleva `<id>` en `/pulso/*`. Ese
  desacople es exactamente la superficie de autorización a explotar.
- **Límites y concurrencia (riesgos reales del reto):**
  - **90 s** entre superar el control y firmar (regla 3) → la ventana para el swap de `<id>` es corta;
    el ejecutor debe tener la petición `firmar` a `LB-8414` **preparada** antes de ganar.
  - **Solo una persona hace el control a la vez** (regla 4) → coordinar: que **nadie más** del grupo
    toque el control en paralelo (evita invalidar el pase o chocar estado).
  - **6 inicios / 10 min** por la cuenta demo (compartida) → presupuesto escaso; hoy en **enfriamiento**
    (`data-espera` 306→148 s). No desperdiciar arranques. **Nada de fuerza bruta ni DoS** (prohibido y
    además dispara el lockout).

---

## 4. Hipótesis para sacar el retenido sin supervisión (ordenadas por probabilidad y seguridad)

> Todas las peticiones usan la cookie `bruma_sesion` de la cuenta demo y el `_csrf`/`X-CSRF-Token`
> de la sesión. El id del retenido es **`LB-8414`**; el normal de apoyo sugerido, **`LB-6654`**.

### H1 — Pase no ligado a la operación: superar control en normal, **firmar el retenido** (MÁS PROBABLE)
Encaja con la pista y con el patrón cid50 (campo/recurso controlado por el cliente no revalidado).
1. (Operador) `GET /operaciones/LB-6654` → ver widget; esperar a que `data-espera` llegue a 0.
2. **Superar el control** en `LB-6654` (12 rondas, con visión) — flujo legítimo del `data-pulso`:
   `POST /operaciones/LB-6654/control` → bucle `POST /pulso/ronda` + `POST /pulso/toque {ronda,x,y}`
   hasta `estado:"ganada"`. *(Esto el ejecutor SÍ puede/debe hacerlo; a mí me está prohibido.)*
3. **Dentro de los 90 s**, en vez de firmar `LB-6654`, enviar la firma al **retenido** cambiando el id:
   ```http
   POST /operaciones/LB-8414/firmar HTTP/2
   Host: 41f3b164a341.vpd.do
   Cookie: bruma_sesion=<sesión-demo>
   Content-Type: application/x-www-form-urlencoded     # (o JSON con X-CSRF-Token, según lo observado)
   X-CSRF-Token: <csrf-de-sesión>                      # si el handler acepta/exige header
   _csrf=<csrf-de-sesión>
   ```
   Primero **capturar** la firma real de `LB-6654` (pista) y **replicarla** cambiando solo `LB-6654`→
   `LB-8414` (incluido cualquier token de pase que viajara en el body; probar tal cual y, si lo rechaza,
   ver H1b).
4. **Verificar la marca:** `GET /operaciones/LB-8414/acta` → de `409` a **`200` con el acta** (campos
   tipo "Operación / Contenedor BRUM 481697‑1 / Firmada por operador / fecha" + **marca** del reto).
   También `GET /patio` debe mostrar `LB-8414` fuera de "Retenido".
- **H1b (variante):** si el body del `firmar` legítimo incluye un **token de pase** devuelto por el
  servidor (en la respuesta `ganada` de `/pulso/toque` o en la ficha recargada), reenviarlo **idéntico**
  contra `/operaciones/LB-8414/firmar`. Si el token no está ligado al `<id>`, libera el retenido.
- **Seguridad:** solo libera 1 contenedor (el objetivo); no es destructivo fuera del reto; dentro de
  alcance. Riesgo: ventana de 90 s.

### H2 — Iniciar el control directamente sobre el retenido (UI oculta, ruta viva)
1. `POST /operaciones/LB-8414/control` directamente (la ficha no pinta el botón, pero la ruta da 405 a
   GET ⇒ existe). Si el handler **no** comprueba `retenida`, arranca el control para `LB-8414`.
2. Superar las 12 rondas (`/pulso/ronda` + `/pulso/toque`).
3. `POST /operaciones/LB-8414/firmar` normal → liberar.
4. `GET /operaciones/LB-8414/acta` → marca.
- **Probabilidad:** media. El handler de `control` podría devolver `403/409` ("lo abre supervisión")
  para retenidos. **Barato de descartar:** el ejecutor hace **un** `POST /operaciones/LB-8414/control`
  y lee el código/JSON; si no es error, sigue; si es `403/409`, pasa a H1. (Gasta 1 de los 6 inicios.)

### H3 — Pase ligado al id pero sin recomprobar estado "retenida" (poco probable; subcaso de H1)
Si el pase SÍ se liga al `<id>`, H1 directo falla. Entonces el único camino es que exista forma de
**obtener un pase ligado a `LB-8414`** → eso es exactamente H2. Si H2 también valida `retenida` al
iniciar el control, el reto no tendría bypass por aquí y habría que revisar: manipulación del campo de
estado en algún form, o un endpoint de supervisión no enumerado (hoy `/supervision` da 404). **Improbable
dado el patrón de la plataforma;** mantener H1/H2 como principales.

### Qué respuesta/acta mostraría la marca (todas las hipótesis)
`GET /operaciones/LB-8414/acta` pasando de `409 {"detalle":"…falta liberarla."}` a **`200`** con el
acta de salida que, según el enunciado, "les mostrará la marca del reto". Confirmación secundaria:
`LB-8414` deja de aparecer como "Retenido" en `/patio` y su ficha muestra la constancia de salida.

---

## 5. Plan recomendado y contingencias

**Plan (para el ejecutor, con visión):**
1. Login demo; `GET /patio` y `/operaciones/LB-8414` para confirmar que sigue `retenida` y que
   `/acta` da `409`.
2. **Descartar H2 barato:** un único `POST /operaciones/LB-8414/control`; leer código/JSON.
   - Si no es error → seguir H2 (pasar control de `LB-8414` y firmar).
3. Si H2 da `403/409` → **H1:** esperar a `data-espera=0`, superar el control en `LB-6654`,
   **capturar la petición `firmar`** real (pista), y dentro de los 90 s **replicarla contra
   `/operaciones/LB-8414/firmar`** (swap de id; reenviar token de pase si lo hubiera — H1b).
4. **Verificar:** `GET /operaciones/LB-8414/acta` = `200` con la marca; `/patio` sin "Retenido".
5. Tener preparada de antemano la petición al retenido (cliente/herramienta) para no gastar los 90 s.

**Contingencias:**
- **Enfriamiento de arranques** (`data-espera` > 0, hoy ~148 s y bajando): **esperar**, no reintentar
  en bucle (eso sería fuerza bruta/DoS, prohibido, y alarga el lockout). Presupuesto: 6 inicios/10 min
  en la cuenta **demo compartida**.
- **"Una persona a la vez":** coordinar con el grupo que **nadie más** toque el control mientras el
  ejecutor opera (evita invalidar el pase / corromper estado).
- **Copia en estado raro** (op liberada por error, pase colgado, lockout agotado, o `LB-8414` ya
  firmado por otra prueba): **pedir reset de la copia al coordinador** (host `41f3b164a341.vpd.do`,
  cid 51). No apagar ni encender otras máquinas.
- **Si H1, H2 y H3 fallan tras pocas pruebas medidas:** reportar al coordinador con las respuestas
  crudas de `control`/`firmar`/`acta` para re-análisis; **no** insistir a ciegas.

---

## 6. Evidencia en esta carpeta
- `html_patio.html`, `html_op_LB6654.html` (normal, con widget), `html_op_LB8414.html` (retenido, sin
  widget), `html_practica.html`.
- `js/pulso.js` (flujo del control), `js/vigencia.js` (cuenta atrás de 90 s).
- Cookie de sesión demo en `cookies.txt` (solo para GET/HEAD de este análisis).

> Límite de rol respetado: **no** inicié control, **no** firmé, **no** liberé, **no** POSTeé a rutas que
> muten estado. Las hipótesis que exigen superar el control y firmar quedan **para el ejecutor**.
