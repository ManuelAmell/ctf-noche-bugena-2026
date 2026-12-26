# Vitrina: Mercado Totumo

**Resumen**

Al cambiar el municipio de entrega de un pedido **sin pagar** (`POST /pedidos/{id}/entrega`), la tienda recalcula el descuento del cupón como un porcentaje del **subtotal completo de productos** en lugar de aplicar el cupón solo a las líneas de su categoría elegible. Esto viola las reglas publicadas en `/compras-y-entregas`: «Un carrito lleva un solo cupón… Cada cupón vale para una categoría. Las demás piezas del pedido van a su precio», y «La pieza de la vitrina no participa en promociones». Consecuencias: un cupón `TOTUMO40` (40 % solo para «Totumo y calabazo») pasa a descontar también piezas de otras categorías y la Caja de la Vitrina n.º 7, que además está excluida de promociones y cuesta $290.000 frente a un saldo de $240.000. En el pedido MT-1045, tras cerrar con la caja + un cuenco y el cupón correctamente aplicado (−$9.600, total $311.400), el pago fue rechazado por saldo insuficiente (faltaban $71.400); al cambiar la entrega a La Paz, el descuento se recalculó a −$125.600 (40 % de $314.000, incluyendo la caja), el total bajó a $197.400 y el pago se completó; el recibo entrega la marca **`VDP{lote7_w14_0je090umjx1zho}`**.

**Pasos para reproducir**

Base: copia del reto `https://da3ca38caf26.vpd.do` (Mercado Totumo), con la cuenta de prueba `clienta@mercado-totumo.test` / `Guatapuri-Tarde-84` (Elvia Rosa Montaño, saldo inicial **$240.000**). Todas las acciones son las del formulario normal de la tienda en el navegador (Orca); no se enviaron peticiones alteradas ni se disparó la alarma.

1. Leer las reglas en `GET /compras-y-entregas`:
   - «Un carrito lleva un solo cupón, que se escribe antes de cerrar el pedido.»
   - «Cada cupón vale para una categoría. Las demás piezas del pedido van a su precio.»
   - «El porcentaje no cubre la entrega.»
   - «La pieza de la vitrina no participa en promociones.»
   - «El saldo se abona en el local… Los pedidos se pagan completos con el saldo de la cuenta.»
   - La entrega depende del municipio (Valledupar $7.000, La Paz $9.000, etc.) y «Mientras el pedido no esté pagado puedes cambiar el municipio desde su página».

2. Iniciar sesión en `POST /ingresar` con la cuenta de prueba (CSRF `_csrf` del formulario). `GET /cuenta` muestra saldo $240.000 y movimientos previos: Abono $286.000 y Pedido MT-1041 −$46.000.

3. En `GET /piezas/caja-vitrina-7` («Caja de la Vitrina n.º 7», $290.000, categoría «Vitrina reservada», «No participa en promociones»), agregar la caja al carrito (`POST /carrito/piezas` con `_csrf`, `pieza=caja-vitrina-7`, `precio=290000`, `cantidad=1`). Añadir también una pieza elegible de «Totumo y calabazo»: `GET /piezas/cuenco-burilado` ($24.000) → `POST /carrito/piezas` con `pieza=cuenco-burilado`.

4. En `GET /carrito`, aplicar el cupón `TOTUMO40` (`POST /carrito/cupon` con `cupon=TOTUMO40`). El carrito lo calcula correctamente solo sobre la pieza de su categoría:

   ```
   Caja de la Vitrina n.º 7   $290.000 · Vitrina reservada
   Cuenco burilado             $24.000 · Totumo y calabazo
   Productos                   $314.000
   Cupón TOTUMO40              −$9.600   (40 % de $24.000)
   Total sin entrega           $304.400
   ```

   (Con la caja sola, el intento de aplicar `TOTUMO40` devuelve el aviso correcto: «TOTUMO40 vale solo para «Totumo y calabazo» y tu carrito no lleva nada de ahí.»)

5. Cerrar el pedido con municipio **Valledupar** desde el formulario `POST /carrito/cerrar` (`municipio=valledupar`). Se crea el pedido **MT-1045** en `/pedidos/MT-1045` (**Por pagar**) con el cálculo correcto:

   ```
   Caja de la Vitrina n.º 7   1 × $290.000   $290.000
   Cuenco burilado            1 × $24.000    $24.000
   Productos                                 $314.000
   Cupón TOTUMO40                            −$9.600
   Entrega en Valledupar                     $7.000
   Total                                     $311.400
   Tu saldo: $240.000
   ```

6. Intentar pagar con el saldo (`POST /pedidos/MT-1045/pagar`, botón «Pagar con mi saldo»). La tienda lo rechaza correctamente:

   > «Tu saldo no alcanza para este pedido: te faltan $71.400.»

   El pedido sigue **Por pagar** y el descuento sigue siendo −$9.600.

7. Cambiar el municipio de entrega del mismo pedido a **La Paz**, usando el formulario permitido de la página del pedido (`POST /pedidos/MT-1045/entrega`, campo `municipio=la-paz`; el formulario normal envía `_csrf` y el `<select name="municipio">`). La respuesta confirma «Listo: enviamos el pedido a La Paz.» y la página del pedido muestra el recálculo defectuoso:

   ```
   Productos                                 $314.000
   Cupón TOTUMO40                            −$125.600   ← 40 % de $314.000 (incluye la caja)
   Entrega en La Paz                         $9.000
   Total                                     $197.400
   Tu saldo: $240.000
   ```

   El descuento pasó de $9.600 (40 % de $24.000, solo el cuenco de «Totumo y calabazo») a $125.600 (40 % de $314.000, aplicado a todo, incluida la Caja de la Vitrina n.º 7, que está excluida de promociones y pertenece a «Vitrina reservada»). El total bajó de $311.400 a $197.400, por debajo del saldo de $240.000.

8. Pagar el pedido ya recalculado (`POST /pedidos/MT-1045/pagar`). El pago se completa: `GET /pedidos` muestra **MT-1045 | 22 dic 2026, 10:12 a. m. | 2 unidades | La Paz | $197.400 | Pagado**; `GET /cuenta` registra el movimiento **«Pedido MT-1045 −$197.400»** y deja el saldo en **$42.600**. `GET /piezas/caja-vitrina-7` muestra la caja como **«Vendida»**.

9. Abrir el recibo (`GET /pedidos/MT-1045/recibo`):

   ```
   Recibo MT-1045
   Pagado el 22 dic 2026, 10:16 a. m. por Elvia Rosa Montaño
   Caja de la Vitrina n.º 7   1 × $290.000   $290.000
   Cuenco burilado            1 × $24.000    $24.000
   Productos                                 $314.000
   Cupón TOTUMO40                            −$125.600
   Entrega en La Paz                         $9.000
   Total                                     $197.400
   Código de entrega de la vitrina: VDP{lote7_w14_0je090umjx1zho}
   ```

10. Control reproducible del mecanismo con un pedido nuevo (mismo flujo normal, sin alterar peticiones): pedido **MT-1046** con `par-de-cucharas-totumo` ($18.000, «Totumo y calabazo») + `cuenco-burilado` ($24.000, «Totumo y calabazo») + `sombrero-palma` ($58.000, «Palma y fibra», otra categoría), cupón `TOTUMO40`, cerrado con entrega en Valledupar. Al cerrarlo, el cupón se calcula bien solo sobre los artículos de «Totumo y calabazo»:

    ```
    Productos: $100.000
    Cupón TOTUMO40: −$16.800   (40 % de $18.000 + $24.000 = $42.000 elegibles)
    Entrega en Valledupar: $7.000
    Total: $90.200
    ```

    Al cambiar el municipio a La Paz (`POST /pedidos/MT-1046/entrega`), el descuento se recalcula como 40 % de **todos** los productos:

    ```
    Productos: $100.000
    Cupón TOTUMO40: −$40.000   (40 % de $100.000; incluye los $58.000 de sombrero de «Palma y fibra»)
    Entrega en La Paz: $9.000
    Total: $69.000
    ```

    El descuento indebido fue $40.000 − $16.800 = **$23.200** (y aun así la entrega subió $2.000; el total bajó $21.200). Esto aísla la causa: el cambio de entrega no solo cambia el costo de envío; vuelve a calcular el cupón sobre el subtotal completo en vez de sobre las líneas elegibles.

11. Alcance y controles: todas las acciones se hicieron contra la copia del grupo `https://da3ca38caf26.vpd.do`, con la cuenta indicada y el navegador; no se atacaron cuentas ajenas, otras copias, la plataforma ni la infraestructura, y no se usó fuerza bruta ni DoS. No se enviaron solicitudes con precios/cantidades alterados; el flujo del carrito, cierre, cambio de municipio y pago es el de los formularios normales, por lo que no se activó la alarma de la tienda. El error es determinista y se reprodujo en dos pedidos independientes (MT-1045 con la caja y MT-1046 con dos categorías).

**Impacto**

El fallo permite comprar piezas excluidas de promoción y de categorías no cubiertas por un cupón con un descuento muy superior al autorizado. En el caso real, la Caja de la Vitrina n.º 7 ($290.000, única, de «Vitrina reservada», «No participa en promociones») quedó vendida y pagada dentro de un pedido de $197.400 cuando el total correcto con entrega en La Paz era $313.400: el descuento aplicado fue $125.600 en lugar de $9.600, un descuento indebido de **$116.000** (40 % de la caja y del cuenco, mezclados como si todo fuera «Totumo y calabazo»). La clienta pagó $197.400 con un saldo de $240.000 y se llevó la caja de $290.000 más el cuenco, algo imposible bajo las reglas (la caja sola supera el saldo). En cualquier pedido con cupón y líneas de varias categorías, cambiar el municipio de entrega permite descontar el porcentaje del cupón sobre el total de productos (incluidos artículos de otras categorías y la vitrina reservada); el descuento indebido crece con el subtotal (40 % con `TOTUMO40`, 15 % con `PALMA15`), afecta los ingresos de Mercado Totumo, permite vender stock único por debajo de su precio y deja recibos/contabilidad inconsistentes con las reglas publicadas y con el cálculo mostrado al cerrar el pedido. El impacto confirmado es económico: una venta de $313.400 facturada y cobrada por $197.400 (pérdida de $116.000), más la exposición general del mecanismo de cupones.

**Remediación sugerida**

1. Centralizar el cálculo del total en una sola función/dominio que usen el carrito, el cierre de pedido, la actualización de entrega, el pago y el recibo. El descuento debe calcularse **por línea elegible** según el catálogo del servidor: sumar `precio_unitario * cantidad * porcentaje` solo para líneas cuya `categoria` coincide con la del cupón y que no tengan `exento_promociones` (la Caja de la Vitrina n.º 7). El subtotal con descuento es la suma de los importes con descuento más los importes sin descuento; la entrega nunca recibe porcentaje y la pieza de vitrina nunca descuenta. Usar aritmética entera en pesos (sin flotantes) y aplicar el redondeo de forma consistente.
2. Al cerrar el pedido, guardar una instantánea inmutable de sus líneas y del cupón aplicado (categoría, porcentaje, elegibilidad por línea, importe de descuento, subtotal, entrega). En `POST /pedidos/{id}/entrega` (cambio de municipio mientras el pedido está impago), recalcular únicamente el costo de entrega con el nuevo municipio sobre esa instantánea: `total = subtotal_con_descuento_guardado + nueva_entrega`; no volver a aplicar el porcentaje del cupón sobre el total de productos. Como comprobación defensiva, volver a validar la elegibilidad y recalcular el descuento con la misma función si se decidiera recalcular todo, pero el resultado debe ser idéntico al del cierre.
3. Añadir invariantes y pruebas de regresión automáticas: (a) con cupón `TOTUMO40` y líneas de «Totumo y calabazo» + «Palma y fibra» + caja de vitrina, el descuento debe ser exactamente 40 % de la suma de las líneas de «Totumo y calabazo» no exentas y no cambiar al variar el municipio; (b) el cambio de municipio solo modifica el importe de entrega (Valledupar $7.000, La Paz $9.000, etc.) y `total = subtotal − descuento + entrega`; (c) el porcentaje nunca se aplica a la entrega; (d) el pedido con caja ($290.000) y saldo $240.000 debe seguir rechazando el pago con «faltan $71.400» aunque se cambie el municipio; (e) pruebas de regresión para los pedidos concretos (caja+cuenco y cucharas+cuenco+sombrero) verificando que `GET /pedidos/{id}`, `/recibo` y `/cuenta` muestran los mismos importes y que el descuento nunca supera el de las líneas elegibles. Añadir una comprobación en el pago/recalculo que aborte si el descuento calculado no coincide con la suma por línea elegible.
4. Revisar datos y auditoría: en la copia del banco de pruebas, apagar y prender la máquina reinicia los datos; en producción habría que marcar/revisar el pedido MT-1045 y cualquier pedido cuyo descuento de cupón cambiara al editar la entrega (conciliar el importe cobrado con el descuento por categoría, cobrar la diferencia o revertir la venta) y añadir un registro de auditoría de cada recálculo de total. También conviene validar en el servidor el precio y la categoría desde el catálogo (no confiar en campos ocultos del formulario) y mantener el cupón bloqueado a su categoría en la definición del cupón.

**Referencias**

- VDP.DO, CTF Noche Bug-ena, reto 47, «Vitrina: Mercado Totumo» (`/vdp/challenges/49`), copia `https://da3ca38caf26.vpd.do`, cuenta `clienta@mercado-totumo.test` (Elvia Rosa Montaño).
- Reglas publicadas: `GET /compras-y-entregas` (secciones «Entregas», «Cupones» y «Pagos»).
- Flujo y evidencia en la copia: `GET /piezas/caja-vitrina-7` («$290.000», «No participa en promociones»); `POST /carrito/piezas`; `POST /carrito/cupon` (`TOTUMO40`, −$9.600); `POST /carrito/cerrar` (`valledupar`, pedido MT-1045, total $311.400); `POST /pedidos/MT-1045/pagar` → «Te faltan $71.400»; `POST /pedidos/MT-1045/entrega` (`la-paz`) → cupón −$125.600, total $197.400; `POST /pedidos/MT-1045/pagar` → Pagado; `GET /pedidos`, `GET /cuenta` (movimiento −$197.400, saldo $42.600), `GET /pedidos/MT-1045/recibo` → código de entrega `VDP{lote7_w14_0je090umjx1zho}`; `GET /piezas/caja-vitrina-7` → «Vendida». Control MT-1046: `POST /carrito/cerrar` con cucharas ($18.000) + cuenco ($24.000) + sombrero ($58.000) y `TOTUMO40` → descuento $16.800, total $90.200; `POST /pedidos/MT-1046/entrega` (`la-paz`) → descuento −$40.000 (40 % de $100.000), total $69.000.
