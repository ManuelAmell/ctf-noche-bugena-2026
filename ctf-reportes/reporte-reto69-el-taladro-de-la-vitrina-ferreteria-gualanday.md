# Reto 69 · WEB · «El taladro de la vitrina: Ferretería Gualanday» (41 pts) — Reporte #324

- **Evento:** CTF Noche Bug-ena de VDP.DO · Grupo AREPATECH
- **Reto / cid:** 69 / 91 (WEB, 41 pts)
- **Reporte:** #324 · REPORTE ACEPTADO · EXCELENTE (100 %)
- **Enviado por:** Daniel (@nosedimetuxd) · 23 dic 2026, 11:03:05 GMT-5
- **Estado:** Resuelto por el grupo (puntos canjeados)

> **Veredicto de Meow-Meow:** Reporte aceptado. El hallazgo está bien identificado y documentado: el pedido con sus materiales y lo pagado, la devolución repetida con saldos de antes y después, el saldo que supera lo pagado hasta alcanzar el taladro, la compra con su comprobante y la causa correcta en el servidor, con una remediación adecuada. Como mejora menor, la referencia a peticiones concurrentes en la remediación puede desviar la atención del punto central; el resto está claro y es reproducible.

---
# Generación ilimitada de saldo a favor por validación sin estado acumulado en devoluciones (`POST /pedidos/2417/devolver`) — Ferretería Gualanday

**Flag / Sello de entrega:** `VDP{lote8_w19_yl6ht4oynlxkjy}`

## Resumen

El módulo de devoluciones de la tienda en línea de Ferretería Gualanday (`POST /pedidos/<id>/devolver`) permite a un cliente autenticado devolver materiales de un pedido ya pagado y acreditar su valor de inmediato en el saldo a favor de la cuenta. Sin embargo, el servidor valida únicamente la cantidad individual de cada solicitud contra la cantidad originalmente comprada (`1 <= cantidad <= compradas`), sin verificar ni restar las unidades previamente devueltas (`compradas - devueltas`).

Al enviar múltiples solicitudes `POST /pedidos/2417/devolver` con `material=pintura` y `cantidad=3` (o cualquier valor `<= 3`), el sistema sigue acreditando `$ 186.000` en cada petición aunque el total acumulado de unidades devueltas supere ampliamente las `3` unidades compradas. Con la cuenta del maestro Evelio (`maestro@gualanday.test`, pedido `2417` por `$ 308.000`), fue posible generar `$ 992.000` de saldo a favor y comprar el `Taladro de banco` (`$ 890.000`) en `/catalogo/taladro-de-banco/comprar`, obteniendo el comprobante `/comprobantes/5001` con la flag `VDP{lote8_w19_yl6ht4oynlxkjy}`.

---

## Pasos para reproducir

### 1. Iniciar sesión y revisar el pedido pagado

1. Acceder a `https://03218f104931.vpd.do/ingresar` e iniciar sesión con las credenciales del maestro Evelio:
  - `correo`: `maestro@gualanday.test`
  - `clave`: `tres-de-arena-una-de-cemento`

2. En `/cuenta` se observa un saldo inicial de `$ 0` y un único pedido pagado: **Pedido 2417** (`$ 308.000`).
3. Al consultar `GET /pedidos/2417`, el pedido contiene:
  - `pintura` (*Galón de pintura para fachada*): precio `$ 62.000`, `Compradas = 3`, `Devueltas = 0`.
  - `tubo` (*Tubo de PVC de media*): precio `$ 14.000`, `Compradas = 5`, `Devueltas = 0`.
  - `disco` (*Disco de corte de cuatro y media*): precio `$ 6.500`, `Compradas = 8`, `Devueltas = 0`.

### 2. Contraste explícito de la validación en el servidor

1. **Comportamiento normal (validación por petición individual):** Al enviar `POST /pedidos/2417/devolver` con `material=pintura` y `cantidad=4` (superior a `Compradas = 3`), el servidor rechaza la petición con **HTTP 422**.
2. **Comportamiento vulnerable (omisión del acumulado `devueltas`):**
  - Primero se envía `POST /pedidos/2417/devolver` con `material=pintura` y `cantidad=1` (junto al token `_csrf` válido).
  - El servidor responde **HTTP 200**: `Recibimos 1 × Galón de pintura para fachada. Le abonamos $ 62.000 a su saldo.` En la tabla, `Devueltas` pasa a `1` y el saldo a `$ 62.000`, pero el formulario HTML mantiene `<input ... max="3">`.
  - A continuación, con `Devueltas = 1` de `3` compradas (solo deberían quedar `2` disponibles), se envía `POST /pedidos/2417/devolver` con `material=pintura` y `cantidad=3`.
  - El servidor acepta la petición (**HTTP 200**): `Recibimos 3 × Galón de pintura para fachada. Le abonamos $ 186.000 a su saldo.`, elevando el saldo a `$ 248.000` (4 unidades devueltas de 3 compradas).

### 3. Repetir la devolución para alcanzar el precio del taladro (`$ 890.000`)

Se envían 4 solicitudes adicionales de `POST /pedidos/2417/devolver` con `material=pintura` y `cantidad=3`:

| Solicitud | Material | Cantidad | Abono | Saldo resultante |
|---|---|---|---|---|
| Inicial | `pintura` | `1` | `+ $ 62.000` | `$ 62.000` |
| Repetición 1 | `pintura` | `3` | `+ $ 186.000` | `$ 248.000` |
| Repetición 2 | `pintura` | `3` | `+ $ 186.000` | `$ 434.000` |
| Repetición 3 | `pintura` | `3` | `+ $ 186.000` | `$ 620.000` |
| Repetición 4 | `pintura` | `3` | `+ $ 186.000` | `$ 806.000` |
| Repetición 5 | `pintura` | `3` | `+ $ 186.000` | `$ 992.000` |

### 4. Comprar el taladro de banco con el saldo generado

1. Visitar `GET /catalogo/taladro-de-banco` (precio `$ 890.000`).
2. Enviar `POST /catalogo/taladro-de-banco/comprar` con el `_csrf` de la página.
3. El sistema redirige/responde en `https://03218f104931.vpd.do/comprobantes/5001` (HTTP 200) con el comprobante pagado (`Saldo` restante `$ 102.000`) y el sello de entrega: `VDP{lote8_w19_yl6ht4oynlxkjy}`.

---

## Impacto

- **Pérdida financiera directa y entrega de mercancía sin pago:** cualquier cliente con al menos un pedido pagado puede inflar su saldo a favor de forma ilimitada devolviendo repetidamente los mismos artículos, y canjear ese saldo ficticio por cualquier producto del catálogo (en este caso, un taladro de `$ 890.000` con un pedido original de `$ 308.000`).
- **Violación de la regla de negocio:** rompe por completo el principio de la tienda según el cual ningún producto sale de bodega sin haber sido pagado.
- **Alcance general y repetibilidad:** el fallo afecta a todo el flujo de devoluciones de cualquier pedido y material del catálogo, sin requerir herramientas avanzadas ni fuerza bruta.

---

## Remediación sugerida

### Corrección de la causa raíz (servidor)

1. **Validar la cantidad contra el saldo disponible del ítem (`compradas - devueltas`) en el servidor:**
  - Antes de acreditar saldo, calcular `disponibles = item.compradas - item.devueltas` y rechazar con `422` cualquier solicitud donde `cantidad <= 0` o `cantidad > disponibles`.

2. **Garantizar atomicidad e integridad transaccional en base de datos:**
  - Ejecutar la comprobación, el incremento de `devueltas` y el abono al saldo dentro de una **transacción atómica con bloqueo de fila (`SELECT ... FOR UPDATE`)** o restricción `CHECK (devueltas <= compradas)` en la base de datos, evitando también condiciones de carrera (*TOCTOU*) ante peticiones concurrentes.

3. **Topar el reembolso total al monto pagado del pedido:**
  - Añadir una invariante de dominio que impida que el monto total devuelto de un pedido exceda el monto efectivamente pagado.

### Controles adicionales de defensa en profundidad

1. **Sincronizar el atributo HTML `max` con `compradas - devueltas`:** actualizar la vista para reflejar únicamente las unidades realmente disponibles para devolución (como mejora de interfaz, sin depender de ello para la seguridad).
2. **Auditoría y alertas contables:** registrar cada movimiento de saldo y generar alertas automáticas si el total devuelto en un pedido supera el total pagado o si existen devoluciones reiteradas sobre el mismo ítem.

---

## Referencias

- **CWE-840:** *Business Logic Errors*
- **CWE-20:** *Improper Input Validation*
- **OWASP Top 10 (A04:2021):** *Insecure Design*
