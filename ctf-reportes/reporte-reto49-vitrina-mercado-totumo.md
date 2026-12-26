# Reto cid 49 · Web · Mercado Totumo — Vitrina reservada (100 pts)

- **Evento:** CTF Noche Bug-ena de VDP.DO · Grupo AREPATECH
- **Objetivo del reto:** conseguir que la tienda venda la *Caja de la Vitrina n.º 7* con el saldo disponible y obtener el código de entrega del recibo.
- **Copia de la tienda:** `https://da3ca38caf26.vpd.do`
- **Cuenta:** `clienta@mercado-totumo.test` (Elvia Rosa Montaño)
- **Flag / código de entrega:** `VDP{lote7_w14_0je090umjx1zho}`

---

## 01 Resumen

Mercado Totumo aplica cupones por categoría. El cupón `TOTUMO40` da **40 % de descuento
únicamente sobre las piezas de la categoría «Totumo y calabazo»**, y la *Caja de la Vitrina
n.º 7* (categoría `vitrina`, $290.000) está marcada como "No participa en promociones".

Existe una **inconsistencia de cálculo (business-logic / lógica de negocio) entre dos rutas
del servidor que recalculan el total del pedido**:

- Al **cerrar** el pedido (`POST /carrito/cerrar`), el descuento del cupón se limita
  correctamente a las líneas de la categoría del cupón. La caja de la vitrina queda excluida.
- Al **cambiar el municipio de entrega de un pedido ya cerrado pero sin pagar**
  (`POST /pedidos/MT-1045/entrega`), el servidor vuelve a calcular el total, pero esta vez
  **aplica el porcentaje del cupón sobre el subtotal completo del pedido**, incluida la caja
  de la vitrina que debería estar excluida.

Cambiar el municipio es una acción legítima y expresamente permitida por la tienda
("Mientras el pedido no esté pagado puedes cambiar el municipio desde su página"), por lo que
no dispara la alarma antimanipulación. Al realizarla, el descuento del cupón `TOTUMO40` salta
de **$9.600** (40 % de la única pieza de totumo, $24.000) a **$125.600** (40 % de los $314.000
del subtotal entero). El total del pedido baja de **$311.400** a **$197.400**, por debajo del
saldo de $240.000, y el pedido se puede pagar. El recibo entrega el código de la vitrina.

No fue necesario alterar ningún campo oculto (precio, cantidad, identificadores), ni forzar
cupones, ni fuerza bruta: solo se usaron funciones normales de la tienda (agregar al carrito,
aplicar un cupón real, cerrar, cambiar el municipio y pagar).

---

## 02 Pasos para reproducir

> Todos los pasos se hacen con sesión iniciada en la cuenta demo y con un navegador (o con
> peticiones equivalentes). Se envió **una hipótesis por vez, espaciada**, para no activar la
> alarma del grupo.

1. **Iniciar sesión** en `https://da3ca38caf26.vpd.do/ingresar` con
   `clienta@mercado-totumo.test`. Saldo de la cuenta: **$240.000**.

2. **Preparar el pedido con dos líneas**: la pieza de la vitrina y una pieza barata de la
   categoría «Totumo y calabazo» (la que habilita el cupón):
   - Agregar al carrito *Caja de la Vitrina n.º 7* ($290.000, categoría `vitrina`).
   - Agregar al carrito una pieza de «Totumo y calabazo» (p. ej. *Cuenco burilado* $24.000,
     o *Par de cucharas* $18.000). Se envía el precio real de la pieza; no se altera nada.

3. **Aplicar el cupón real `TOTUMO40`** en el carrito (`POST /carrito/cupon`, campo de texto
   `cupon=TOTUMO40`). El descuento se aplica solo a la pieza de totumo.

4. **Cerrar el pedido** eligiendo un municipio (`POST /carrito/cerrar`, `municipio=valledupar`).
   Se crea el pedido (en este caso **MT-1045**) en estado "Por pagar". Resumen correcto:

   ```
   Productos          $314.000   (290.000 caja + 24.000 totumo)
   Cupón TOTUMO40      −$9.600    (40 % SOLO de los $24.000 de totumo)
   Entrega Valledupar  $7.000
   Total              $311.400    (> saldo 240.000 → impagable)
   ```

   Evidencia en el HTML del pedido (`GET /pedidos/MT-1045`, estado `pendiente`):
   `data-subtotal="314000"` · `data-descuento="9600"` · `data-envio="7000"` · `data-total="311400"`.

5. **Disparar el fallo cambiando el municipio del pedido sin pagar** (acción permitida por la
   tienda). En la página del pedido, elegir otro municipio y pulsar "Cambiar":

   ```
   POST /pedidos/MT-1045/entrega
   municipio=la-paz
   → HTTP 303 (redirect a /pedidos/MT-1045)
   ```

   El pedido se recalcula de forma defectuosa:

   ```
   Productos          $314.000
   Cupón TOTUMO40    −$125.600   (40 % de TODO el subtotal, incluida la caja de la vitrina)
   Entrega La Paz      $9.000
   Total              $197.400    (<= saldo 240.000 → pagable)
   ```

   Evidencia en el HTML del pedido tras el cambio:
   `data-descuento="125600"` · `data-envio="9000"` · `data-total="197400"`.

   > El descuento pasó de **$9.600** a **$125.600**: el 40 % se aplicó ahora sobre los
   > $314.000 completos. (Elegir *Valledupar* en lugar de *La Paz* deja el total aún más bajo,
   > $195.400, por la entrega más barata; cualquier municipio sirve, el fallo está en el
   > recálculo del cupón.)

6. **Pagar con el saldo** (`POST /pedidos/MT-1045/pagar`, `→ HTTP 303` a
   `/pedidos/MT-1045/recibo`). El pedido queda "Pagado".

7. **Leer el recibo** (`GET /pedidos/MT-1045/recibo`). Contiene el **código de entrega de la
   vitrina** (`<code data-marca>VDP{lote7_w14_0je090umjx1zho}</code>`), con `data-subtotal="314000"`,
   `data-descuento="125600"`, `data-envio="9000"` y `data-total="197400"`:

   ```
   VDP{lote7_w14_0je090umjx1zho}
   ```

8. **Verificación del impacto**:
   - `GET /cuenta` → `data-saldo="42600"` → saldo **$42.600** (240.000 − 197.400).
   - `GET /pedidos/MT-1045` → `data-estado="pagado"` → estado **"Pagado"**.

   La caja única de la vitrina, de precio de lista $290.000, se compró por **$197.400**.

> Evidencia completa y sanitizada (sin tokens) en `evidencia/secuencia-explotacion.md` y en
> los volcados HTML/respuestas de `evidencia/` (`ped1045.html` = cálculo correcto al cerrar;
> `ped1045b.html` = cálculo defectuoso tras cambiar la entrega; `recibo.html` = recibo con el
> código).

---

## 03 Impacto

- **Omisión del control de negocio "la pieza de la vitrina no participa en promociones".**
  Un cupón restringido a una categoría termina descontando el 40 % de una pieza explícitamente
  excluida de promociones.
- **Venta de un artículo por debajo de su precio y por debajo de las reglas de precio.**
  La pieza única de $290.000 se adquirió por $197.400, un **descuento efectivo de $116.600
  (≈40 %)** sobre una pieza que no admitía descuento. El mecanismo es generalizable: cualquier
  cliente que añada una pieza barata de la categoría del cupón recibe el porcentaje del cupón
  sobre **todo** el pedido, incluidas piezas de otras categorías y de la vitrina.
- **Pérdida económica directa para los talleres/la tienda.** Permite comprar piezas caras
  (y la pieza única reservada) con una fracción de su precio, de forma repetible y con un flujo
  de uso totalmente normal, sin manipular peticiones y sin disparar la alarma antifraude.
- **Gravedad:** Alta para una tienda real (descuentos arbitrarios aplicables a cualquier
  pedido). En el contexto del reto, permite completar el objetivo: comprar la caja con el saldo
  disponible y obtener el código de entrega.

---

## 04 Remediación sugerida

**Causa raíz:** el importe del descuento del cupón se calcula en más de un sitio (al cerrar el
pedido y al recalcular tras cambiar la entrega) con lógicas distintas. La ruta de cambio de
municipio reaplica el porcentaje sobre el subtotal total en lugar de sobre la base elegible
(solo las líneas de la categoría del cupón, excluyendo la vitrina).

Recomendaciones:

1. **Una única función de cálculo del total.** Centralizar el cómputo de subtotal, descuento,
   entrega y total en una sola función/servicio y llamarla desde *todas* las rutas que tocan el
   pedido (cerrar, cambiar entrega, pagar, mostrar recibo). Eliminar cualquier recálculo
   duplicado o "parcial" que solo actualice la entrega.
2. **Base de descuento explícita y verificada.** El descuento debe calcularse siempre como
   `suma(líneas cuya categoría == categoría_del_cupón y no excluidas) × porcentaje`, nunca sobre
   el subtotal completo. La marca "no participa en promociones" (categoría `vitrina`) debe
   comprobarse en el mismo punto del cálculo, no solo en la presentación.
3. **Recalcular íntegramente, no por partes.** Al cambiar el municipio, recomputar el pedido
   completo con la misma función del paso 1, de modo que el descuento resultante sea idéntico al
   calculado al cerrar (solo debe variar la entrega).
4. **Validación de coherencia en el pago.** Antes de cobrar, volver a calcular el total desde
   los datos canónicos del pedido (precios de catálogo del servidor, reglas del cupón) y
   rechazar el pago si el total almacenado no coincide con el recalculado. Nunca cobrar un total
   "cacheado" sin revalidarlo contra las reglas.
5. **Pruebas de regresión de lógica de negocio.** Añadir tests que verifiquen que el descuento
   de un cupón de categoría es invariante ante cambios de municipio y que las piezas excluidas
   (vitrina) nunca reciben descuento, en todas las rutas.

---

## 05 Referencias

- OWASP WSTG — *Testing for Business Logic* (WSTG-BUSL), en especial la verificación de la
  integridad de los importes recalculados entre pasos de un flujo de compra.
- OWASP Top 10 2021 — **A04: Insecure Design** y **A08: Software and Data Integrity Failures**
  (recálculos inconsistentes, confianza en totales cacheados).
- CWE-840: *Business Logic Errors*.
- CWE-708 / CWE-20 en su vertiente de validación de reglas de precio y descuento en servidor.
</content>
