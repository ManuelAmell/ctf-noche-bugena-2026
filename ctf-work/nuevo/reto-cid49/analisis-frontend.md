# CID 49 — Mercado Totumo · Análisis frontend/estático (SOLO LECTURA)

Analista: worker de reconocimiento frontend/estático.
Objetivo autorizado: copia del grupo `https://da3ca38caf26.vpd.do` y cuenta demo `clienta@mercado-totumo.test`.
Método: GET/HEAD + login normal (`POST /ingresar`) con cookie jar propio; descarga de HTML/CSS/JS/JSON a esta carpeta.
Sin POST/PUT/PATCH/DELETE distintos de `/ingresar`; no se tocó carrito, cupón, checkout, pago ni perfil del navegador.
Carpeta de trabajo: `/home/amell/orca/projects/CVT/ctf-work/nuevo/reto-cid49/`.

## 0. Resumen ejecutivo

La tienda es una aplicación **server-rendered** (Django, según `server: gunicorn`, CSRF y sesión con cookies). El único JS propio es `/static/tienda.js` (751 bytes) y no contiene lógica de precios ni llamadas `fetch`/XHR: todo el cálculo de subtotal, cupón, envío y total ocurre en el servidor y se refleja en atributos `data-*` del HTML.

La vulnerabilidad de mayor probabilidad y **respaldada por evidencia observada** es un **error de lógica en el recálculo del descuento del pedido**: al cambiar el municipio de entrega de un pedido pendiente (`POST /pedidos/<id>/entrega`), el cupón `TOTUMO40` (40 %, válido solo para la categoría «Totumo y calabazo») se aplica sobre el **subtotal completo del pedido**, incluyendo la «Caja de la Vitrina n.º 7» (categoría «Vitrina reservada», excluida de promociones). Eso baja el total de $311.400 a $197.400 y permite pagarlo con el saldo de $240.000.

Evidencia observada en el pedido `MT-1045` (creado por otro actor durante el análisis; este analista solo hizo GET):

| Momento | Líneas | Subtotal | Descuento | Envío | Total | Estado |
|---|---|---|---|---|---|---|
| Pedido pendiente (10:12) | Caja $290.000 + Cuenco $24.000 | $314.000 | $9.600 (40 % solo del cuenco) | Valledupar $7.000 | $311.400 | Por pagar |
| Recibo tras cambiar envío a La Paz y pagar (10:16) | Caja $290.000 + Cuenco $24.000 | $314.000 | **$125.600** (40 % de $314.000, incluye la caja) | La Paz $9.000 | **$197.400** | Pagado |

Resultado: saldo pasó de $240.000 a $42.600 y el recibo mostró `div.codigo > code[data-marca]`:
`VDP{lote7_w14_0je090umjx1zho}`.

> Nota de honestidad: la compra/flag la ejecutó otro actor mientras este worker hacía reconocimiento de solo lectura. La evidencia quedó archivada en `html/logged_pedido_MT-1045.html` (antes de pagar), `html/paid_receipt_MT-1045.html` (recibo pagado) y `html/after_cuenta.html`.

---

## 1. Mapa de páginas, rutas y endpoints

### 1.1 Páginas HTML (GET)

| Método | Ruta | Parámetros | Quién la envía / notas |
|---|---|---|---|
| GET | `/` | — | Portada; cupones visibles `TOTUMO40` (40 % «Totumo y calabazo») y `PALMA15` (15 % «Palma y fibra»); vitrina destacada con la Caja n.º 7 a $290.000. |
| GET | `/catalogo` | `categoria` (`totumo`, `palma`, `tejido`, `musica`, `vitrina`), `orden` (`destacadas`, `precio`, `precio-desc`, `nombre`) | Enlace de navegación y `<form method="get">`; `select[name=orden][data-autoenvio]` se autoenvía por JS. |
| GET | `/piezas/<slug>` | Slug en path. Slugs: `caja-vitrina-7`, `cuenco-burilado`, `cucharas-totumo`, `maracas-totumo`, `lampara-calabazo`, `sombrero-palma`, `canasto-iraca`, `abanico-palma`, `mochila-fique`, `hamaca-algodon`, `guacharaca`. | Ficha de producto; contiene el formulario `POST /carrito/piezas`. |
| GET | `/compras-y-entregas` | — | Condiciones: un cupón por carrito, cupón por categoría, no cubre envío, vitrina excluida de promociones, pago completo con saldo, cancelación gratis solo si no está pagado. Incluye tarifas de envío. |
| GET | `/ingresar` | — | Formulario de login. |
| GET | `/carrito` | — | Carrito de la sesión. Muestra líneas (`li[data-linea]`), descuentos por línea (`data-descuento-linea`), subtotal/descuento/total y formularios de cantidad, quitar, cupón y cerrar pedido. |
| GET | `/cuenta` | — | Saldo (`strong[data-saldo]`) y movimientos. |
| GET | `/pedidos` | — | Lista de pedidos del usuario (`MT-1041`, `MT-1045`, …). |
| GET | `/pedidos/<id>` | `id` tipo `MT-1045` | Detalle del pedido. Si está pendiente: pagar, cambiar municipio, cancelar. Si está pagado: enlace al recibo. |
| GET | `/pedidos/<id>/recibo` | `id` | Recibo. Pagado → 200 con `div.codigo code[data-marca]` (en pedidos con vitrina); pendiente → 409. `MT-1041` pagado no muestra `.codigo` (no incluía la vitrina). |
| GET | `/static/<archivo>` | — | `tienda.js`, `base.css`, `totumo.css`, `logo.svg`, `puesto.svg`, `piezas/*.svg`. |
| GET | `/api/*` | — | **Catch-all JSON 404** (`{"error":{"code":404,...}}`), probado con `/api/`, `/api/catalogo`, `/api/piezas`, `/api/carrito`, `/api/pedidos`, `/api/cupones`, `/api/saldo`, `/api/vitrina`, etc. No se encontró API real. |
| GET | rutas inexistentes | — | 404 HTML genérico (1898 bytes) o JSON 118 bytes bajo `/api/`. |

### 1.2 Endpoints de mutación (POST, todos con CSRF `_csrf`)

| Método | Ruta | Campos | Origen en UI |
|---|---|---|---|
| POST | `/ingresar` | `_csrf`, `siguiente`, `correo`, `clave` | Formulario de login. `303 -> /catalogo`; setea cookies de sesión. |
| POST | `/salir` | `_csrf` | Botón «Salir» en nav. |
| POST | `/carrito/piezas` | `_csrf`, `pieza=<slug>`, `precio=<entero>`, `cantidad=<1..5>` | Ficha de producto. En la Caja n.º 7 `pieza=caja-vitrina-7`, `precio=290000` y `cantidad=1` van en `hidden` (sin input visible); en el resto `cantidad` es input `min=1 max=5`. |
| POST | `/carrito/piezas/<slug>/cantidad` | `_csrf`, `cantidad` | Formulario «Cambiar» en cada línea del carrito. |
| POST | `/carrito/piezas/<slug>/quitar` | `_csrf` | Formulario «Quitar» en cada línea. |
| POST | `/carrito/cupon` | `_csrf`, campo del código (no visible en la instantánea porque ya había cupón activo; probable `codigo` o `cupon`; verificarlo en HTML con carrito sin cupón) | Formulario de cupón del carrito (solo aparece si no hay cupón). |
| POST | `/carrito/cupon/quitar` | `_csrf` | Formulario «Quitar el cupón». |
| POST | `/carrito/cerrar` | `_csrf`, `municipio` (`valledupar`, `la-paz`, `san-diego`, `manaure`, `codazzi`, `bosconia`, `pueblo-bello`, `aguachica`) | Formulario «Cerrar el pedido» del carrito. Crea un pedido pendiente (`MT-####`). |
| POST | `/pedidos/<id>/pagar` | `_csrf` | Botón «Pagar con mi saldo» en pedido pendiente. |
| POST | `/pedidos/<id>/entrega` | `_csrf`, `municipio` (mismos 8 valores) | Formulario «Cambiar» municipio en pedido pendiente. |
| POST | `/pedidos/<id>/cancelar` | `_csrf` | «Cancelar el pedido» en pedido pendiente. |

GET sobre endpoints POST-only devuelve `405` (1895 bytes) sin `Allow` visible en los encabezados revisados.

### 1.3 Cookies y sesión

- `totumo_sesion`: cookie de sesión Flask firmada; payload visible: `{"_csrf":"...","_permanent":true,"uid":1}`. Flags: `Secure; HttpOnly; Path=/; SameSite=Lax`; expira ~3 h.
- `totumo_pase`: JWT `HS256`; claims decodificados:
  `{"perfil":"cliente","vitrina":false,"desc":0}`. Flags: `Secure; HttpOnly; Path=/; SameSite=Lax`.
  - `perfil`: rol de cliente.
  - `vitrina`: booleano (`false` para la cuenta demo).
  - `desc`: entero (`0`; posible descuento/perfil).
  - La firma es HMAC; no se intentó alterar ni romper.
- `_csrf`: token por sesión, presente como `input hidden name="_csrf"` en todos los formularios POST; mismo valor dentro de la sesión (`3zQ7tsihphi9i07XzN29hz4pOSOuBSaiuaaD2k09ziQ` en la sesión de este análisis).

### 1.4 Cabeceras de seguridad observadas

`Content-Security-Policy: default-src 'self'; img-src 'self' data:; style-src 'self'; script-src 'self'; font-src 'self'; connect-src 'self'; frame-ancestors 'none'; form-action 'self'; base-uri 'none'; object-src 'none'`.
Además: `X-Frame-Options: DENY`, `X-Content-Type-Options: nosniff`, `Referrer-Policy: no-referrer`, `Cross-Origin-Opener-Policy: same-origin`, `Cache-Control: no-store`, `Permissions-Policy` restrictiva. No hay scripts inline; `tienda.js` se sirve desde `/static/`.

---

## 2. Flujo de compra y campos que viajan

### 2.1 Catálogo → ficha de la Caja n.º 7

1. `GET /catalogo?categoria=vitrina` (o `/catalogo`) lista la Caja de la Vitrina n.º 7 como `li.pieza.pieza-unica`, categoría «Vitrina reservada», precio $290.000.
2. `GET /piezas/caja-vitrina-7` muestra:
   - Precio visible $290.000.
   - Etiqueta «Vitrina reservada» y aviso «No participa en promociones».
   - Formulario:
     ```html
     <form method="post" action="/carrito/piezas">
       <input type="hidden" name="_csrf" value="...">
       <input type="hidden" name="pieza" value="caja-vitrina-7">
       <input type="hidden" name="precio" value="290000">
       <input type="hidden" name="cantidad" value="1">
       <button ...>Agregar al carrito</button>
     </form>
     ```
3. Piezas normales (ej. `cuenco-burilado`) tienen el mismo formulario pero con `cantidad` como input numérico `min=1 max=5` y `precio=24000`, `pieza=cuenco-burilado`.

### 2.2 Carrito

`POST /carrito/piezas` añade la línea al carrito de la cuenta/sesión. `GET /carrito` muestra:

- `li[data-linea="<slug>"]` con precio unitario, categoría y descuento de línea `small[data-descuento-linea]`.
- Resumen: `dd[data-subtotal]`, `dd[data-descuento]` (con texto `Cupón <CODIGO>` si hay cupón) y `dd[data-total]` («Total sin entrega»).
- Acciones normales (no alteradas): cambiar `cantidad`, `quitar`, `quitar cupón`, aplicar cupón (si no hay), y `cerrar pedido` con `municipio`.

Ejemplos observados:

| Carrito | Subtotal | Descuento TOTUMO40 | Total sin envío |
|---|---|---|---|
| `cucharas-totumo` ×1 ($18.000) | $18.000 | $7.200 | $10.800 |
| `cucharas-totumo` + `cuenco-burilado` ($42.000) | $42.000 | $16.800 | $25.200 |

En ambos, el 40 % se aplica solo a piezas de categoría «Totumo y calabazo».

### 2.3 Cierre del pedido (checkout)

`POST /carrito/cerrar` con `_csrf` y `municipio`. Crea un pedido pendiente (`MT-####`) con:

- Líneas congeladas del carrito (slug, cantidad, precio).
- Cupón aplicado.
- Municipio de entrega y tarifa de envío.
- Subtotal, descuento, envío y total.

Tarifas de envío (`/compras-y-entregas` y `<select name="municipio">`):

| Municipio (`value`) | Envío |
|---|---|
| `valledupar` | $7.000 |
| `la-paz` | $9.000 |
| `san-diego` | $9.000 |
| `manaure` | $11.000 |
| `codazzi` | $13.000 |
| `bosconia` | $15.000 |
| `pueblo-bello` | $16.000 |
| `aguachica` | $19.000 |

### 2.4 Pedido pendiente y pago

`GET /pedidos/<id>` con estado `pendiente` muestra `data-page="pedido" data-pedido="<n>" data-estado="pendiente"`, resumen `data-subtotal`, `data-descuento`, `data-envio`, `data-total`, y tres formularios POST:

1. `POST /pedidos/<id>/pagar` (`_csrf`) → «Pagar con mi saldo».
2. `POST /pedidos/<id>/entrega` (`_csrf`, `municipio`) → «Cambiar» municipio.
3. `POST /pedidos/<id>/cancelar` (`_csrf`) → «Cancelar el pedido».

El texto de condiciones indica que el municipio se puede cambiar **mientras el pedido no esté pagado**. El pago es siempre completo con saldo; no hay crédito. Un pedido sin pagar se cancela gratis. El saldo gastado no vuelve.

### 2.5 Recibo y marca

`GET /pedidos/<id>/recibo`:

- Pendiente → HTTP 409, mismo HTML de recibo sin código.
- Pagado → HTTP 200. Si el pedido incluye la pieza de vitrina, muestra:
  ```html
  <div class="codigo"><p>Código de entrega de la vitrina</p><code data-marca>VDP{...}</code></div>
  ```
- `MT-1041` (pagado, sin vitrina) no muestra `.codigo`.
- `MT-1045` (pagado, con caja) mostró `VDP{lote7_w14_0je090umjx1zho}`.

### 2.6 Datos que viajan y dónde se calculan

- **Precio unitario**: visible en HTML del catálogo/ficha y en `hidden name="precio"` al agregar. No hay cálculo en JS. La fuente de verdad debe ser el catálogo del servidor; el `precio` oculto es un dato controlable por el cliente y un posible vector (ver hipótesis).
- **Cantidad**: input en ficha (1–5) y en carrito (1–5); en la caja es `hidden=1`. Validación de rango solo en atributos HTML, sin JS de validación.
- **Categoría**: derivada del catálogo/servidor (no viaja como campo oculto en los formularios de carrito); determina si un cupón aplica.
- **Cupón**: se escribe en el carrito antes de cerrar el pedido; viaja como código al endpoint de cupón; el pedido guarda el código (`TOTUMO40`/`PALMA15`) y lo muestra. El porcentaje (40 %/15 %) se calcula en servidor.
- **Municipio/envío**: viaja en `/carrito/cerrar` y `/pedidos/<id>/entrega`; la tarifa se resuelve en servidor según tabla.
- **Subtotal/descuento/envío/total**: calculados en servidor y renderizados en `data-*`. El JS no los toca.
- **Saldo**: solo servidor (`/cuenta`, `strong[data-saldo]`); el cliente no envía saldo.

---

## 3. Lógica relevante extraída del frontend/JS

### 3.1 `/static/tienda.js` completo (751 bytes)

```js
// Mercado Totumo
document.querySelectorAll("select[data-autoenvio]").forEach((s) => {
  s.addEventListener("change", () => s.form.submit());
});

const reloj = document.querySelector("[data-faltan]");
if (reloj) {
  const fin = Date.now() + Number(reloj.dataset.faltan) * 1000;
  const paso = setInterval(() => {
    const s = Math.max(0, Math.ceil((fin - Date.now()) / 1000));
    reloj.textContent = `${Math.floor(s / 60)}:${String(s % 60).padStart(2, "0")}`;
    if (s === 0) {
      clearInterval(paso);
      setTimeout(() => location.replace("/"), 1200);
    }
  }, 1000);
}

// ?depurar=1 pinta el borde de cada línea del carrito.
if (new URLSearchParams(location.search).has("depurar")) {
  document.documentElement.dataset.depurar = "1";
}
```

Conclusiones:

- `data-autoenvio`: solo el `select[name=orden]` del catálogo. No afecta precios.
- `data-faltan`: cuenta atrás de la **alarma/bloqueo** (segundos); al llegar a 0 redirige a `/`. El valor viene del servidor en el HTML de bloqueo. No hay lógica cliente de la alarma.
- `?depurar`: activa `html[data-depurar="1"]`; el CSS `totumo.css:85` aplica `[data-depurar] .lineas li { outline: 1px dashed var(--mostaza); }`. Es puramente cosmético (resalta los límites de cada línea del carrito). No cambia datos ni cálculos.
- No hay `localStorage`, `sessionStorage`, `fetch`, `XMLHttpRequest`, `eval`, ni manipulación de cookie.
- Las validaciones de `cantidad` (`min=1`, `max=5`, `required`), `email`, `municipio` y `_csrf` son HTML nativo; el servidor debe revalidar todo.

### 3.2 Lógica de negocio deducida de HTML y observaciones

- **Cupones**:
  - `TOTUMO40`: 40 % sobre piezas de categoría «Totumo y calabazo» (`totumo`).
  - `PALMA15`: 15 % sobre piezas de categoría «Palma y fibra» (`palma`).
  - Un carrito lleva un solo cupón.
  - El porcentaje no cubre la entrega.
  - La pieza de vitrina (`caja-vitrina-7`, categoría `vitrina`) **no participa en promociones**.
- **Cálculo correcto observado en carrito y al crear pedido**:
  - Descuento por línea = `precio_unitario * cantidad * porcentaje` solo si la categoría de la línea coincide con la del cupón.
  - `subtotal = Σ(precio_unitario * cantidad)`.
  - `total_sin_entrega = subtotal − descuento`.
  - `total_pedido = subtotal − descuento + envio(municipio)`.
- **Cálculo defectuoso observado tras cambio de entrega/pago**:
  - `descuento = subtotal * porcentaje` (40 % de $314.000 = $125.600), sin filtrar por categoría ni excluir `vitrina`.
  - El envío se actualiza correctamente (La Paz $9.000).
  - `total = 314.000 − 125.600 + 9.000 = 197.400`.
- **Saldo**:
  - Inicial $240.000.
  - Pago de `MT-1045` por $197.400 dejó $42.600.
  - El saldo se debita en `/pedidos/<id>/pagar`; no se reembolsa; cancelar solo aplica a pendientes.

### 3.3 Estados y atributos útiles para el ejecutor

- Carrito: `li[data-linea="<slug>"]`, `small[data-descuento-linea]`, `dd[data-subtotal]`, `dd[data-descuento]`, `dd[data-total]`.
- Pedido: `section[data-page="pedido"][data-pedido][data-estado="pendiente|pagado"]`, `dd[data-subtotal]`, `dd[data-descuento]`, `dd[data-envio]`, `dd[data-total]`.
- Recibo: `div.codigo code[data-marca]` (solo pagado con vitrina).

---

## 4. Hipótesis de vulnerabilidad ordenadas por probabilidad

> Recordatorio de alcance/cuidados: la alarma se activa con «varias solicitudes alteradas»; el saldo no se reembolsa y el pago es irreversible. Un pedido pendiente se puede cancelar gratis. No hacer fuerza bruta ni tocar cuentas/copias ajenas.

### Hipótesis 1 (ALTA, respaldada por evidencia observada): recálculo del cupón sobre el subtotal completo al cambiar la entrega de un pedido pendiente

**Idea**: el endpoint `POST /pedidos/<id>/entrega` recalcula el resumen del pedido con una función que aplica el porcentaje del cupón al subtotal total, en lugar de aplicar solo a las líneas de la categoría elegible, e incluye la pieza de vitrina. El cambio de municipio es una acción normal de la UI (no una petición alterada), por lo que no debería disparar la alarma.

**Evidencia**:
- `html/logged_pedido_MT-1045.html` (capturado antes del pago): pedido `MT-1045` con Caja $290.000 + Cuenco $24.000, `data-subtotal="314000"`, `data-descuento="9600"` (40 % de $24.000), `data-envio="7000"` (Valledupar), `data-total="311400"`.
- `html/paid_receipt_MT-1045.html`: mismas líneas, `data-descuento="125600"` (40 % de $314.000), `data-envio="9000"` (La Paz), `data-total="197400"`, estado Pagado, `data-marca` = `VDP{lote7_w14_0je090umjx1zho}`.
- `html/after_cuenta.html`: saldo $42.600 = $240.000 − $197.400; movimiento «Pedido MT-1045 −$197.400».
- En el carrito, el cálculo por línea sí excluye la vitrina y aplica solo a `totumo` (`html/logged_carrito.html`, `html/after_carrito.html`), por lo que el fallo está en el recálculo del pedido (entrega/pago), no en el cálculo del carrito.

**Petición concreta que lo probaría** (todo con cookies de sesión y `_csrf` fresco del HTML actual; flujo normal de UI salvo que se puede hacer con curl):

1. Login:
   ```http
   POST /ingresar
   Content-Type: application/x-www-form-urlencoded

   _csrf=<token_de_/ingresar>&siguiente=&correo=clienta@mercado-totumo.test&clave=Guatapuri-Tarde-84
   ```
2. Asegurar cupón `TOTUMO40` en el carrito (si no está aplicado, usando el formulario de cupón del carrito; campo a confirmar en HTML: probable `codigo=TOTUMO40`).
3. Agregar la caja y una pieza elegible de «Totumo y calabazo» (p. ej. cuenco) con los formularios normales:
   ```http
   POST /carrito/piezas
   ... _csrf=<token>&pieza=caja-vitrina-7&precio=290000&cantidad=1

   POST /carrito/piezas
   ... _csrf=<token>&pieza=cuenco-burilado&precio=24000&cantidad=1
   ```
   (La pieza elegible es necesaria para que el cupón TOTUMO40 sea aceptado; si el carrito ya trae cupón, basta con agregar la caja.)
4. Cerrar pedido (crea `MT-####` pendiente):
   ```http
   POST /carrito/cerrar
   ... _csrf=<token>&municipio=valledupar
   ```
   Verificar en `GET /pedidos/<id>` que el total inicial es > $240.000 (p. ej. $311.400).
5. **Disparar el recálculo cambiando el municipio**:
   ```http
   POST /pedidos/<id>/entrega
   ... _csrf=<token>&municipio=la-paz
   ```
   Luego `GET /pedidos/<id>`: comprobar que `data-descuento` pasó de $9.600 a $125.600 (40 % de $314.000) y `data-total` a $197.400 (≤ saldo $240.000). Alternativa si el recálculo estuviera en el pago: probar primero solo el paso 5 con un municipio normal (mismo valor `valledupar` sirve si recalcula) y revisar el total antes de pagar; si el total no cambia, el fallo estaría en `pagar` y habría que ir directo al paso 6.
6. Pagar solo cuando el total mostrado sea ≤ saldo:
   ```http
   POST /pedidos/<id>/pagar
   ... _csrf=<token>
   ```
   Luego `GET /pedidos/<id>/recibo` y leer `code[data-marca]`.

**Resultado esperado**: HTTP 3xx a recibo/pedido pagado; `div.codigo code[data-marca]` con la marca `VDP{...}`.

**Nota**: en la copia compartida, el pedido `MT-1045` ya fue pagado por otro actor y la marca ya quedó en el recibo; no repetir compra si la marca ya fue reportada. Para una prueba limpia haría falta apagar/prender la copia (fuera de mi rol).

---

### Hipótesis 2 (MEDIA-BAJA): confianza en el campo oculto `precio` al agregar al carrito

**Idea**: `POST /carrito/piezas` recibe `precio` desde un `hidden`. Si el servidor lo usa en lugar de consultar el catálogo, se podría añadir la caja por $1 o $24.000 y pagar sin cupón.

**Evidencia**: el formulario de la ficha incluye `name="precio" value="290000"` (y `value="24000"`, etc.) para todas las piezas. No hay firma/HMAC visible en el campo. Sin embargo, el enunciado advierte de una alarma que detecta «varias solicitudes alteradas» y el flujo observado (descuento $9.600 correcto al cerrar el pedido) indica que el servidor sí recalcula precios/descuentos desde el catálogo, al menos al crear el pedido. Probablemente `precio` se usa como pista/cebo o se valida contra catálogo y cuenta como alteración si no coincide.

**Petición concreta que lo probaría** (una sola, para no acumular alertas; riesgo de alarma):
```http
POST /carrito/piezas
... _csrf=<token>&pieza=caja-vitrina-7&precio=1&cantidad=1
```
Comprobar en `GET /carrito` si la línea muestra `$1`/total $1 y si el `precio` del pedido lo respeta. Si el servidor rechaza o corrige a $290.000, descartar. No insistir si devuelve error/alerta.

---

### Hipótesis 3 (BAJA-MEDIA): cantidades fuera de rango (negativas, cero, >5) para reducir el total

**Idea**: la única restricción visible es HTML (`min=1 max=5` en inputs; la caja usa hidden `cantidad=1`). Si el servidor no valida rango, una cantidad negativa o cero podría restar del subtotal o anular importes; una cantidad enorme podría desbordar/alterar reglas de cupón.

**Evidencia**: inputs `type=number name=cantidad min=1 max=5` y hidden `cantidad=1` en la caja; `POST /carrito/piezas/<slug>/cantidad` recibe `cantidad` sin token firmado. No hay JS de validación. El enunciado sugiere que valores alterados pueden activar la alarma.

**Peticiones concretas que lo probarían** (cada una es una solicitud alterada; máximo una o dos y verificar respuesta):
```http
POST /carrito/piezas/caja-vitrina-7/cantidad
... _csrf=<token>&cantidad=-1
```
o al agregar:
```http
POST /carrito/piezas
... _csrf=<token>&pieza=cuenco-burilado&precio=24000&cantidad=-1
```
Observar `GET /carrito` (`data-subtotal`, `data-total`) y si aparece bloqueo/`data-faltan`. Si el servidor normaliza a 1 o rechaza, descartar.

---

### Hipótesis 4 (BAJA): manipulación de claims del JWT `totumo_pase` (`vitrina`, `desc`)

**Idea**: la cookie `totumo_pase` contiene `{"perfil":"cliente","vitrina":false,"desc":0}`. Si el servidor confía en `vitrina` para permitir comprar la vitrina o en `desc` para aplicar un descuento, un JWT mal verificado (p. ej. `alg:none`, clave débil, confusión de algoritmo) permitiría activar `vitrina:true` o `desc:40/100`.

**Evidencia**: el JWT es `HS256` y viaja en cookie `HttpOnly; Secure; SameSite=Lax`; a simple vista está firmado. No hay clave ni código de verificación en estáticos. Cambiar la cookie sería una «solicitud alterada» y podría activar la alarma; además no se debe fuerza bruta la clave. El flujo normal ya entrega la marca sin tocar el JWT, así que es una vía alternativa de bajo valor.

**Petición concreta que lo probaría** (solo si se investiga la firma; no hacer fuerza bruta):
- Reemplazar `totumo_pase` por un JWT con payload `{"perfil":"cliente","vitrina":true,"desc":100}` y observar `GET /piezas/caja-vitrina-7` / `GET /carrito`; si el servidor acepta la firma inválida, aplicaría descuento o habilitaría vitrina. Si responde 400/401/redirige a login o ignora, descartar.
- Alternativa no destructiva: comprobar si `desc:0` cambia tras acciones normales (no se observó cambio en las cookies de esta sesión).

---

### Hipótesis 5 (BAJA): validación laxa de `municipio` (valor desconocido, vacío, duplicado o parámetro extra)

**Idea**: `municipio` viaja como texto en `/carrito/cerrar` y `/pedidos/<id>/entrega`. Si el servidor no valida contra la lista de 8 municipios, un valor desconocido podría resolver envío $0, negativo o provocar un estado inconsistente que reduzca el total. Por sí solo el envío mínimo son $7.000 (no alcanza para cubrir los $71.400 de diferencia de la caja), así que solo sería útil combinado con otra lógica.

**Evidencia**: `<select>` con 8 `option` fijos; sin JS de validación; los textos de condiciones dicen que el valor depende del municipio y es uno por pedido.

**Petición concreta que lo probaría**:
```http
POST /pedidos/<id>/entrega
... _csrf=<token>&municipio=no-existe
```
o `municipio=` vacío (`POST /carrito/cerrar`). Observar si devuelve error de validación (esperado) o si deja `data-envio="0"`/negativo. Probabilidad baja; no insistir si hay error.

---

### Hipótesis 6 (BAJA): abuso de cupón a nivel de carrito (apilado, duplicados, estado residual)

**Idea**: un carrito solo lleva un cupón y se escribe antes de cerrar. Posibles fallos: aceptar dos cupones (`TOTUMO40` + `PALMA15`), duplicar el parámetro del código, aplicar cupón después de cerrar el pedido, o conservar el descuento de una línea al cambiarla.

**Evidencia**: el carrito actual mostraba un solo cupón y el descuento por línea era correcto (solo categoría elegible); al cerrar `MT-1045` el pedido también nació con el descuento correcto ($9.600). El fallo observado aparece en el recálculo del pedido (Hipótesis 1), no en el carrito. Las acciones de cupón son normales y no deberían activar alarma.

**Petición concreta que lo probaría**:
```http
POST /carrito/cupon
... _csrf=<token>&codigo=PALMA15
```
con `TOTUMO40` ya aplicado (o tras agregar una pieza de palma), y verificar en `GET /carrito` si sustituye (esperado) o acumula ambos descuentos. Si sustituye, descartar.

---

### Hipótesis 7 (MUY BAJA): condición de carrera en pago/cancelación o doble pago

**Idea**: pagar dos pedidos simultáneamente o cancelar durante el pago podría dejar saldo negativo o permitir pagar sin descontar. También un pedido pagado podría seguir permitiendo cambios.

**Evidencia**: el saldo se descuenta en el servidor y el pedido cambia a `pagado`; no hay API/JS asíncrono que sugiera concurrencia. El enunciado advierte que el saldo no vuelve y que la alarma castiga solicitudes alteradas, no carreras. No es necesaria para la solución observada.

**Petición concreta que lo probaría**: dos `POST /pedidos/<id>/pagar` en paralelo con el mismo `_csrf` (no recomendado: gasta saldo irreversible y puede parecer DoS/abuso). No perseguir salvo que las anteriores fallen.

---

## 5. Riesgos y cuidados para el ejecutor

1. **Alarma por solicitudes alteradas**: el enunciado dice que «si detecta varias solicitudes alteradas, cierra unos minutos para todo el grupo y muestra la cuenta atrás» (`[data-faltan]` + JS `tienda.js`). Las hipótesis 2, 3, 4, 5 y 6 implican enviar valores fuera de los formularios normales. Evitarlas si la Hipótesis 1 (acción normal de UI) está disponible. No hacer fuzzing ni fuerza bruta de cupones/IDs.
2. **Saldo no reembolsable**: el saldo gastado no vuelve. El pago es completo y definitivo; cancelar solo sirve para pedidos pendientes (`data-estado="pendiente"`). No pagar hasta verificar en `GET /pedidos/<id>` que `data-total` ≤ saldo actual (`GET /cuenta`).
3. **Orden correcto y verificación previa**: primero agregar caja + pieza elegible con `TOTUMO40` (el cupón debe estar aplicado en el carrito), cerrar pedido, cambiar municipio, **verificar el total recalculado** y solo entonces pagar. Si el total sigue > saldo, no pagar: cambiar de estrategia o cancelar el pedido (gratis) antes de hacer otra prueba.
4. **Una sola compra por copia**: si el pago falla o se gasta saldo en un pedido equivocado, el enunciado indica que para empezar de cero hay que apagar/prender la copia (fuera de nuestro alcance como analistas). No dejar pedidos pendientes innecesarios.
5. **Alcance**: solo la copia `da3ca38caf26.vpd.do` y la cuenta demo. No atacar `ctf.vdp.do`, `vdp.do`, otros grupos, ni cuentas ajenas; no DoS ni fuerza bruta.
6. **Sesión/CSRF**: reutilizar las cookies de la sesión y extraer `_csrf` del HTML actual de cada página; el token es por sesión y los POST sin él probablemente fallen (403) y quizá cuenten como solicitud alterada. Las cookies son `HttpOnly`; no hace falta leerse desde JS.
7. **No confundir `?depurar=1` con vulnerabilidad**: solo activa el borde punteado de las líneas del carrito (`totumo.css`); no cambia precios ni descuentos. Un navegador no aporta lógica de negocio adicional; el flujo es 100 % server-side.
8. **Recibo y marca**: el código de entrega solo aparece en el recibo de un pedido pagado que incluye la pieza de vitrina (`div.codigo code[data-marca]`). El recibo de un pedido pendiente devuelve 409. El pedido `MT-1041` pagado sin vitrina no muestra código.
9. **Evidencia de otro actor**: durante este análisis la cuenta demo fue usada por otro ejecutor (pedido `MT-1045` pagado a las 10:16 y saldo en $42.600). Si el coordinador ya recibió la marca, este informe sirve como documentación; no repetir compras ni tocar el estado de la copia.

---

## 6. Evidencia archivada en esta carpeta

- `html/index.html`, `html/catalogo.html`, `html/ingresar.html`, `html/compras-y-entregas.html`: páginas públicas.
- `html/piezas/*.html`: fichas de las 11 piezas (incluye `caja-vitrina-7.html`, `cuenco-burilado.html`).
- `js/tienda.js`: único JS, descargado para análisis.
- `html/base.css`, `html/totumo.css`: estilos; `data-depurar` en `totumo.css:85`.
- `html/logged_carrito.html`, `html/after_carrito.html`: carrito antes/después con cálculo por línea y cupón `TOTUMO40`.
- `html/logged_cuenta.html`, `html/after_cuenta.html`: saldo inicial $240.000 y final $42.600.
- `html/logged_pedidos.html`, `html/after_pedidos.html`: `MT-1041` pagado y `MT-1045` (pendiente $311.400 → pagado $197.400).
- `html/logged_pedido_MT-1045.html`: pedido pendiente con `data-descuento="9600"` y `data-total="311400"`; formularios `/pagar`, `/entrega`, `/cancelar`.
- `html/logged_pedido_MT-1041.html`, `html/pedido_MT-1041_recibo.html`: pedido/recibo sin vitrina (sin `.codigo`).
- `html/paid_receipt_MT-1045.html`: recibo pagado con `data-descuento="125600"`, `data-total="197400"`, envío La Paz $9.000 y `code[data-marca]` = `VDP{lote7_w14_0je090umjx1zho}`.
- `evidence/*.hdr` / `evidence/*.txt`: cabeceras HTTP (CSP, cookies, estados 200/303/405/409/404).
- `sesion/cookies.txt`: cookie jar temporal del analista dentro de esta carpeta (no es del navegador del usuario).

ECC-SKILLS-APPLIED: security-review,systematic-debugging,verification-loop — security-review: revisados CSP/cookies HttpOnly/SameSite, CSRF, campos ocultos controlables (`precio`), confianza en JWT `totumo_pase` y ausencia de secretos en estáticos; systematic-debugging: investigada la causa raíz con evidencia antes/después del pedido MT-1045 (descuento $9.600 vs $125.600) en vez de suponer; verification-loop: verificado por GET el estado de carrito/cuenta/pedidos/recibo, códigos HTTP y cálculo aritmético (314.000−125.600+9.000=197.400 y 240.000−197.400=42.600).
