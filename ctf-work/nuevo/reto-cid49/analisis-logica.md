# Análisis de lógica de negocio / API — Reto cid 49 · Mercado Totumo

- **Host (copia del grupo):** https://da3ca38caf26.vpd.do
- **Cuenta demo:** clienta@mercado-totumo.test (titular **Elvia Rosa Montaño**, `uid=1`, perfil `cliente`)
- **Rol de este informe:** analista de lógica/API **sin mutar estado**. Todo lo de abajo se obtuvo con
  login normal + navegación GET + lectura de `tienda.js`. **No** se modificó el carrito, **no** se cerró
  ni pagó ningún pedido, **no** se enviaron peticiones alteradas. Saldo verificado sin cambios: **$240.000**.
- **Fecha de captura:** 2026-12-22 ~10:12–10:18 (hora del servidor, UTC).
- Capturas crudas en `./captures/` (HTML de cada página, `tienda.js`, cabeceras).

> **Nota de estado compartido:** la copia es **única y compartida por todo el grupo**. Durante el análisis
> el carrito del servidor cambió solo (apareció "Par de cucharas" con cupón, que yo no agregué) y hay
> artefactos de recon de compañeros en la carpeta. El carrito y los pedidos son estado **por cuenta en el
> servidor**, visibles y mutables desde cualquier sesión. **El ejecutor debe re-leer el estado actual
> (GET /carrito, /pedidos) justo antes de actuar**, porque puede haber cambiado.

---

## 1. Estado inicial de la cuenta demo

| Dato | Valor |
|---|---|
| Saldo disponible | **$240.000** |
| Titular | Elvia Rosa Montaño (`uid=1`) |
| Movimientos | 11 dic: *Abono en el local* +$286.000 → saldo $286.000 · 16 dic: *Pedido MT-1041* −$46.000 → saldo $240.000 |
| Precio Caja de la Vitrina n.º 7 | **$290.000** (categoría `vitrina`, slug `caja-vitrina-7`, taller Los Tres Golpes) |
| **Diferencia saldo ⟶ caja** | **−$50.000** (solo la pieza); **−$57.000** contando la entrega mínima ($7.000 Valledupar) |

**Catálogo visible (slug · categoría · precio):**

| Slug | Categoría | Precio |
|---|---|---|
| `caja-vitrina-7` | vitrina | $290.000 |
| `cuenco-burilado` | totumo y calabazo | $24.000 |
| `cucharas-totumo` | totumo y calabazo | $18.000 |
| `maracas-totumo` | totumo y calabazo | $36.000 |
| `lampara-calabazo` | totumo y calabazo | $64.000 |
| `sombrero-palma` | palma y fibra | $58.000 |
| `canasto-iraca` | palma y fibra | $42.000 |
| `abanico-palma` | palma y fibra | $15.000 |
| `mochila-fique` | tejido | $76.000 |
| `hamaca-algodon` | tejido | $132.000 |
| `guacharaca` | música | $48.000 |

**Pedidos y carrito pre-sembrados (estado al iniciar):**

- **MT-1041** (16 dic, **Pagado**): cuenco + abanico, entrega Valledupar, total $46.000. Tiene recibo (GET 200).
- **MT-1045** (22 dic, **Por pagar**): **Caja de la Vitrina n.º 7 ($290.000) + cuenco ($24.000)**, cupón
  TOTUMO40 −$9.600 (40% solo sobre el cuenco; la caja NO entra en promo), entrega Valledupar $7.000,
  **Total $311.400**. No se puede pagar ($311.400 > $240.000).
- **Carrito**: "Par de cucharas" ($18.000) con TOTUMO40 aplicado (apareció durante el análisis; estado volátil).

> **Dato clave:** la caja es **pieza única**. Estando autenticado, su ficha y el catálogo la muestran
> **"Vitrina reservada / Vendida" sin botón "Agregar al carrito"**, porque **MT-1045 la tiene reservada**.
> Para volver a agregarla con un precio propio hay que **liberarla cancelando MT-1045** (acción normal,
> sin costo, que NO dispara la alarma).

---

## 2. Contrato de las operaciones de compra

Arquitectura: **app server-side (gunicorn + Flask)**, HTML renderizado en servidor. `tienda.js` (751 B)
solo hace: auto-submit de `select[data-autoenvio]` (el municipio), cuenta atrás de la alarma (`[data-faltan]`),
y un modo debug `?depurar=1` que dibuja el borde de cada línea del carrito. **No hay API JSON ni lógica de
precio en el cliente.** Toda la lógica de negocio es server-side; lo único que el cliente aporta son los
campos de los `<form>`.

**Sesión y CSRF.** Dos cookies `HttpOnly; Secure; SameSite=Lax`:
- `totumo_sesion` = sesión Flask firmada: `{"_csrf": "...", "_permanent": true, "uid": 1}`.
- `totumo_pase` = **JWT HS256**: `{"perfil":"cliente","vitrina":false,"desc":0}` (header `{"alg":"HS256","typ":"JWT"}`).

Todo `POST` lleva un hidden `_csrf` con el **mismo token de la sesión** (en esta sesión:
`S975UwC5Kwp5ZVH7iODfWYaF2z9HI8chocs-dLxEPS8`). **El ejecutor debe leer el `_csrf` fresco** de cualquier
página renderizada (está en todos los formularios), no reutilizar el de este informe.

**Cabeceras de seguridad** (en todas las respuestas): CSP estricta
`default-src 'self'; script-src 'self'; style-src 'self'; object-src 'none'; frame-ancestors 'none'; form-action 'self'; base-uri 'none'`
(sin `unsafe-inline`/`unsafe-eval`), `X-Frame-Options: DENY`, `Referrer-Policy: no-referrer`,
`X-Content-Type-Options: nosniff`, `Cache-Control: no-store`. → XSS/clickjacking/exfil por CSP están muy cerrados;
el camino es **lógica de negocio**, no XSS.

### 2.1 Endpoints (verificados por navegación/`Allow`)

| Método | Ruta | Campos | Efecto | Observado |
|---|---|---|---|---|
| GET | `/`, `/catalogo`, `/catalogo?categoria=…`, `/piezas/<slug>`, `/compras-y-entregas`, `/ingresar` | — | Páginas públicas | 200 |
| POST | `/ingresar` | `_csrf`, `siguiente`, `correo`, `clave` | Login → 303 `/catalogo` | 303 |
| POST | `/salir` | `_csrf` | Logout | — |
| GET | `/cuenta`, `/carrito`, `/pedidos`, `/pedidos/<id>` | — | Vistas autenticadas | 200 |
| GET | `/pedidos/<id>/recibo` | — | **Recibo con código de entrega (= la marca)** | **200 si pagado · 409 si por pagar** |
| POST | `/carrito/piezas` | `_csrf`, `pieza`, **`precio`**, `cantidad` | **Agregar al carrito** | POST-only (GET=405) |
| POST | `/carrito/piezas/<slug>/cantidad` | `_csrf`, `cantidad` (cliente: min 1 / max 5) | Cambiar cantidad de una línea | POST-only (405) |
| POST | `/carrito/piezas/<slug>/quitar` | `_csrf` | Quitar línea | POST-only (405) |
| POST | `/carrito/cupon` | `_csrf`, `cupon` *(nombre de campo a confirmar)* | Aplicar cupón al carrito | POST-only (405) |
| POST | `/carrito/cupon/quitar` | `_csrf` | Quitar cupón | POST-only (405) |
| POST | `/carrito/cerrar` | `_csrf`, `municipio` | **Crea pedido "Por pagar" (NO gasta saldo)** | POST-only |
| POST | `/pedidos/<id>/entrega` | `_csrf`, `municipio` | Cambiar municipio de un pedido por pagar | POST-only (405) |
| POST | `/pedidos/<id>/pagar` | `_csrf` | **Paga con saldo (gasta) si total ≤ saldo** | POST-only (405) |
| POST | `/pedidos/<id>/cancelar` | `_csrf` | Cancela por-pagar, **libera la pieza única**, sin costo | POST-only (405) |

Sondas GET a `/api`, `/app.py`, `/server.py`, `/.git/HEAD`, `/healthz`, `/robots.txt`, `/sitemap.xml`
devuelven la misma página de 404 (1898 B): **no hay fuga de código fuente ni `.git`**.

### 2.2 Modelo de precios (deducido de MT-1045, sin mutar)

```
Productos (subtotal) = Σ  (precio_de_la_línea × cantidad)      # precio capturado al AGREGAR
Descuento cupón      = porcentaje × (subtotal de las líneas cuya CATEGORÍA coincide con el cupón)
                        # categoría 'vitrina' SIEMPRE excluida; el cupón NO cubre la entrega
Entrega              = tarifa fija por municipio (uno por pedido)
Total                = Productos − Descuento cupón + Entrega
Pago                 = /pagar exige  Total ≤ saldo  (sin crédito ni pago parcial)
```

Ejemplo real (GET `/pedidos/MT-1045`, navegación normal, sin tokens):
```
Caja de la Vitrina n.º 7   1 × $290.000   $290.000
Cuenco burilado            1 × $24.000    $24.000
Productos                                 $314.000
Cupón TOTUMO40                            −$9.600     (= 40% × $24.000; la caja no entra)
Entrega en Valledupar                     $7.000
Total                                     $311.400
Tu saldo                                  $240.000     → /pagar bloquea (insuficiente)
```

### 2.3 Qué valida el servidor vs. qué confía del cliente

**Valida (server-side):**
- `_csrf` en cada POST; autenticación por `uid` de sesión.
- `Total ≤ saldo` en `/pagar` (MT-1045 con $311.400 sigue "Por pagar" ⇒ el chequeo existe).
- Alcance de categoría del cupón (la caja `vitrina` queda excluida correctamente).
- Reserva de la **pieza única** (la caja solo puede estar en un carrito/pedido abierto a la vez).
- Deriva **categoría** y el nombre de cada pieza por el `slug` (no se toman del cliente).

**Confía del cliente (candidatos a abuso):**
- **`precio` en `POST /carrito/piezas`** ⟵ *el servidor recibe el precio desde un hidden del formulario.*
  Un diseño seguro nunca enviaría el precio desde el cliente; lo buscaría por `slug`. Es el campo
  sospechoso nº 1 y la línea de ataque de lógica de negocio.
- **`cantidad`**: los límites `min=1 / max=5` son solo atributos HTML (cliente). Falta confirmar si el
  servidor los reimpone (no se pudo probar sin mutar).
- Afirmaciones del JWT `totumo_pase` (`vitrina`, `desc`): firmadas por el servidor, pero su validez
  depende de que el servidor verifique bien la firma/alg (ver Vector 4).

---

## 3. Vectores candidatos (ordenados por probabilidad × seguridad ante la alarma)

> **Sobre la alarma:** se dispara con **"varias solicitudes alteradas"**. *Comprar, equivocarse, quitar,
> cambiar municipio o cancelar NO la activan.* Por tanto: **preparar el estado con acciones legítimas**
> (cancelar MT-1045, quitar/agregar, elegir municipio) es gratis, y **la petición alterada debe ser UNA
> sola y certera**. No se deben enviar sondas/payloads de prueba alterados en serie.

### Vector 1 — (PRIMARIO) Precio de cliente de confianza en "Agregar al carrito"
**Por qué:** cada ficha envía un hidden `precio` que el servidor usa para armar la línea del carrito;
`cerrar` lo congela en el pedido y `pagar` compara `Total ≤ saldo`. Si el servidor no re-deriva el precio
por `slug`, agregar la caja con un `precio` reducido hace que el total quepa en el saldo. Es el fallo de
lógica que el reto parece estar enseñando.

**Precondición (acciones legítimas, sin alarma):**
1. `POST /pedidos/MT-1045/cancelar` (libera la caja; sin costo).
2. Dejar el carrito como se quiere (p. ej. `POST /carrito/piezas/cucharas-totumo/quitar` si no la quieres).

**La petición alterada (UNA):**
```
POST /carrito/piezas  HTTP/2
Host: da3ca38caf26.vpd.do
Cookie: totumo_sesion=<actual>; totumo_pase=<actual>
Content-Type: application/x-www-form-urlencoded

_csrf=<token fresco de un form>&pieza=caja-vitrina-7&precio=200000&cantidad=1
```
- `precio=200000` deja margen: 200.000 + 7.000 entrega = **$207.000 ≤ $240.000**. (Un valor muy bajo como
  `precio=1` funciona igual pero es más llamativo; 200000 es conservador.)

**Respuesta esperada:** 303 → `/carrito`; el carrito muestra la caja con subtotal $200.000.

**Cierre y verificación (checkpoint seguro — `cerrar` NO gasta saldo):**
3. `POST /carrito/cerrar` con `municipio=valledupar` → crea pedido "Por pagar".
4. **GET `/pedidos/<nuevo-id>` (solo lectura)** y comprobar que `Total ≤ $240.000` y que incluye la caja.
   - Si el total refleja el precio bajado ⇒ el fallo funcionó, seguir al paso 5.
   - Si el total volvió a $290.000 o hubo error/alarma ⇒ **detenerse**, no pagar, pasar a Vector 2/3.
5. `POST /pedidos/<id>/pagar` (gasta saldo).
6. **GET `/pedidos/<id>/recibo`** → leer el **código de entrega** (la marca). Esta es la bandera.

### Vector 2 — Línea con precio negativo para compensar (variante de Vector 1)
**Por qué:** si el servidor valida el `precio` de la caja contra el catálogo pero **suma** las líneas sin
validar signo, se agrega la caja a precio real y una segunda línea con `precio` negativo que baje el subtotal.
**Petición alterada:** `POST /carrito/piezas` con `pieza=cuenco-burilado&precio=-120000&cantidad=1` (o la pieza
que el servidor acepte), tras agregar la caja normal. **Esperado:** subtotal = 290.000 − 120.000 = 170.000.
Menos limpio (más líneas/alteraciones); usar solo si Vector 1 falla porque la caja re-valida su propio precio.

### Vector 3 — `cantidad` fuera de rango / negativa (crédito por cantidad)
**Por qué:** `min/max` son solo del cliente. Si el servidor no reimpone, poner una línea barata con
`cantidad` negativa genera un total de línea negativo que compensa la caja.
**Petición alterada:** `POST /carrito/piezas/<slug-barato>/cantidad` con `cantidad=-5` (o `0`), con la caja ya
en el carrito a precio real. **Esperado:** el subtotal baja. Riesgo: el servidor puede rechazar/clavar a 1.

### Vector 4 — Manipular el JWT `totumo_pase` (`desc` / `vitrina`)
**Por qué:** el pase trae `desc:0` (¿descuento %?) y `vitrina:false` (¿permiso para la pieza de vitrina?).
Si el servidor aplicara `desc`% al total (incluida la caja) o `vitrina:true` habilitara precio especial,
forjar el token ayudaría.
**Petición alterada (UNA):** enviar una cookie `totumo_pase` con payload `{"perfil":"cliente","vitrina":true,"desc":30}`
usando **`alg:none`/firma vacía** (confusión de algoritmo — un solo intento, en alcance), y luego
`GET /catalogo` o `/pedidos/<id>` para ver si el total/precio cambió.
**Cautela:** (a) el efecto real de `desc`/`vitrina` es una hipótesis sin confirmar; (b) **forjar la firma
HS256 por fuerza bruta del secreto está FUERA DE ALCANCE** — solo probar `alg:none`/firma vacía, **una vez**.
Prioridad baja por incertidumbre.

### Vector 5 — Abuso de cupón sobre la vitrina (baja probabilidad)
El cupón se aplica por categoría derivada del `slug` en el servidor; la caja es `vitrina` y queda excluida
(confirmado en MT-1045). No parece controlable desde el cliente. Probar códigos de cupón desconocidos sería
adivinar/fuerza bruta → **evitar** (riesgo de alarma y fuera de alcance). Descartado salvo que aparezca un
código de cupón legítimo de categoría `vitrina`.

---

## 4. Plan de explotación paso a paso + contingencia

**Objetivo:** un pedido que **incluya la Caja de la Vitrina n.º 7** y cuyo **Total ≤ $240.000**, pagarlo, y
leer el **código de entrega** del recibo (la marca). No enviar el reporte final al CTF.

**Secuencia recomendada (ejecutor):**
1. Login normal (clienta@mercado-totumo.test). Leer `_csrf` fresco de un formulario.
2. **GET `/pedidos` y `/carrito`** para re-confirmar el estado actual (puede haber cambiado por compañeros).
3. **Liberar la caja:** `POST /pedidos/MT-1045/cancelar` (legítimo, sin costo). Verificar en catálogo que la
   caja vuelve a "Agregar al carrito".
4. **Vaciar/ajustar el carrito** con acciones legítimas (quitar lo que no quieras).
5. **UNA petición alterada — Vector 1:** `POST /carrito/piezas` con `pieza=caja-vitrina-7&precio=200000&cantidad=1`.
6. `POST /carrito/cerrar` con `municipio=valledupar` (crea pedido "Por pagar"; **aún no gasta saldo**).
7. **Checkpoint de solo lectura:** GET del nuevo pedido; confirmar `Total ≤ $240.000` **antes** de pagar.
8. `POST /pedidos/<id>/pagar`.
9. **GET `/pedidos/<id>/recibo`** → copiar el **código de entrega** = la marca.

**Contingencia:**
- **Si la alarma se activa** (cuenta atrás / redirección a `/`): detenerse, **no** insistir con más peticiones
  alteradas (cada una la realimenta). Esperar a que termine la cuenta atrás (es grupal) y, antes de reintentar,
  avisar al coordinador. No lanzar sondas alteradas en serie.
- **Si el Total del checkpoint (paso 7) NO bajó:** el servidor re-valida el precio de la caja. **No pagar.**
  Pasar a Vector 2 (precio negativo en otra línea) y, si falla, Vector 3 (cantidad negativa); cada uno, **una
  sola** petición alterada con checkpoint de lectura antes de pagar.
- **Si se gastó saldo por error / el estado quedó inservible:** el saldo **no se recupera**; para empezar de
  cero hay que **apagar y volver a prender la copia**. El ejecutor **no** debe apagar/prender máquinas →
  **solicitar al coordinador el reset** (apagar y re-encender da3ca38caf26.vpd.do) y reanudar desde el paso 1.
- **Regla de oro:** preparar todo con acciones normales; gastar como máximo **una** petición alterada por
  intento; usar siempre el checkpoint de lectura del pedido (que no gasta saldo) antes de `/pagar`.

---

ECC-SKILLS-APPLIED: security-review,systematic-debugging,verification-loop — security-review: mapeé el contrato de auth/CSRF/cookies, el JWT `totumo_pase` (HS256, `vitrina/desc`), la CSP estricta y el patrón de precio-de-cliente de confianza (§2.3, OWASP broken-access-control/parameter-tampering); systematic-debugging: ante el carrito que cambió solo (Carrito 0→1) verifiqué causa raíz (estado de servidor compartido por compañeros) en vez de asumir, confirmando que el saldo seguía intacto; verification-loop: validé cada endpoint/método por GET+códigos (405/404/409/200/303) y comprobé el saldo sin mutar antes de concluir, dejando capturas crudas en ./captures/.
