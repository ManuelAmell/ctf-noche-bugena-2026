# Arco Facturación 2.7.1 — La modalidad «contingencia» radica como ACEPTADA una factura sin firma verificada: inyección de asientos en el libro y el resumen tributario de cualquier adquirente

## Resumen

Quien transmite controla el campo `emision.modalidad`. En el camino **ordinaria** la factura no se asienta sin una firma HMAC válida del emisor (`facturacion._radicar_ordinaria`). Pero en el camino **contingencia** (`facturacion._radicar_contingencia`) la firma solo se comprueba **si viene**: con `firma` ausente/vacía, la factura se asienta igualmente como `ESTADO_ACEPTADA` (con `verificacion_firma = "pendiente"`). Como la modalidad la elige quien transmite y la firma es opcional, **el control de autenticidad del camino ordinario se evita declarando «contingencia» y omitiendo la firma**. El asiento resultante entra de inmediato en `asientos.json`, que es lo que alimenta el **resumen tributario** y la **cartera** del adquirente (`reportes.py` suma todos los asientos del adquirente sin exigir firma verificada). Con la cuenta `integracion` (proveedor tecnológico), que puede transmitir **por cualquier emisor del directorio**, se forjan facturas a nombre de un emisor que no se controla, contra cualquier adquirente y por cualquier monto hasta `VALOR_MAXIMO` (5 000 000 000). Lo reproduje: el IVA descontable del adquirente Mercado San Jorge pasó de **351 500** a **380 351 500** con una sola factura forjada sin firma.

## Archivo y línea (defecto)

**`arco/facturacion.py` → `_radicar_contingencia`**, líneas 61–78 (la firma se verifica solo si viene, pero se asienta como ACEPTADA igual):

```python
# facturacion.py
40:    if factura["modalidad"] == configuracion.MODALIDAD_CONTINGENCIA:   # modalidad la elige quien transmite
41:        return _radicar_contingencia(almacen, factura, emisor, sesion)
...
61: def _radicar_contingencia(almacen, factura, emisor, sesion) -> dict:
68:     if factura["firma"] and not firmas.verificar(factura, almacen.clave_de_firma(emisor)):
69:         raise errores.ErrorServicio(422, "la firma enviada no corresponde...")
         #  ^ si factura["firma"] es None/"" (firma OPCIONAL), NO se verifica nada
72:     return asientos.asentar(                           # se asienta de todos modos
76:         estado=configuracion.ESTADO_ACEPTADA,          # ACEPTADA
77:         verificacion_firma=configuracion.FIRMA_PENDIENTE,
78:     )
```

Dos piezas que lo habilitan:
- **`arco/esquema.py:73`** — `modalidad = str(emision.get("modalidad") or ORDINARIA)…` : la modalidad llega del cuerpo; y **`esquema.py:79`** — `firma = emision.get("firma")` es opcional (puede faltar).
- **`arco/asientos.py:48-79`** — `asentar` escribe un asiento con `"estado_contable": ESTADO_ACEPTADA` en `asientos.json`.
- **`arco/reportes.py:41-67`** — `resumen_tributario` suma `total`/`iva` de **todos** los asientos del adquirente del periodo (solo reporta `verificacion_firma` como dato informativo; no excluye los `pendiente`).

**Ruta de la petición:** `POST /api/v1/facturas` (`arco/app.py:90-94`, `registrar_factura` → `facturacion.registrar`). Consulta del impacto: `GET /api/v1/resumen-tributario?periodo=aaaa-mm` y `GET /api/v1/cartera` (cuenta adquirente).

## Flujo vulnerable (dato controlado → operación final)

```
Actor: cuenta con alcance "transmitir" — integracion (puede por CUALQUIER emisor) o emisor (por su propio NIT)
  datos controlados en el cuerpo: emision.modalidad="contingencia", SIN emision.firma,
                                   emisor.nit (cualquiera del directorio), adquirente.nit (cualquiera),
                                   valores.base/iva/total (hasta VALOR_MAXIMO)
  → app.registrar_factura (app.py:90) → facturacion.registrar
      esquema.normalizar: valida forma, CUFE... pero NO exige firma (es opcional)   (esquema.py:73,79)
      acceso.puede_transmitir: integracion => True para todo emisor                 (acceso.py:67-75)
      rama modalidad == contingencia                                                (facturacion.py:40)
      _radicar_contingencia: firma vacía ⇒ NO se verifica HMAC                       (facturacion.py:68)
  → asientos.asentar: escribe asiento ACEPTADA en asientos.json                      (asientos.py:66-79)
  → reportes.resumen_tributario / cartera suman ese asiento                          (reportes.py:41-67,70-91)
Efecto: el libro contable y el resumen tributario del adquirente reflejan una factura
        que nunca fue emitida ni firmada por el supuesto emisor.
```

La firma HMAC (clave secreta del emisor) es **lo único** que acredita que la factura la emitió ese emisor (`firmas.py` docstring). El camino de contingencia la hace opcional y aun así marca el documento como ACEPTADA y lo lleva al libro.

## Pasos para reproducir (copia local)

1. `cd arco-facturacion && python3 ejecutar.py`. Sesiones demo: integración `demo-integracion-arco-integra-5d21b0` (transmite por cualquiera), adquirente `demo-adquirente-san-jorge-9b84de` (NIT 800555121-4, consulta).
2. Resumen base del adquirente: `GET /api/v1/resumen-tributario?periodo=2026-11` → 1 factura, `iva_descontable: 351500`.
3. Forjar factura **contingencia sin firma** a nombre de Talleres La Ceiba (901456789-3, que la integración no posee) contra San Jorge:
   ```bash
   curl -s -X POST http://127.0.0.1:8080/api/v1/facturas \
     -H 'X-Sesion: demo-integracion-arco-integra-5d21b0' -H 'Content-Type: application/json' --data '{
       "numero":"FORJADA-9001",
       "emision":{"fecha":"2026-11-15","periodo":"2026-11","modalidad":"contingencia"},
       "emisor":{"nit":"901456789-3"},"adquirente":{"nit":"800555121-4"},
       "valores":{"base":2000000000,"iva":380000000,"total":2380000000}}'
   # -> 201 { "estado":"aceptada", "verificacion_firma":"pendiente", "asiento":"ASI-2026-0003", ... }
   ```
4. Resumen del adquirente tras el ataque → ahora incluye `FORJADA-9001` (Talleres La Ceiba, `verificacion_firma: "pendiente"`) y los totales suben a `total_facturado: 2382201500`, `iva_descontable: 380351500`. También aparece en `GET /api/v1/cartera` como cuenta por pagar.

## Condiciones de aprovechamiento

- **Se necesita:** una sesión con alcance `transmitir`. La cuenta `integracion` basta y es la peor: `acceso.puede_transmitir` le devuelve `True` para **cualquier** emisor (acceso.py:71-72), así que forja a nombre de emisores que no controla. Una cuenta `emisor` también explota el defecto, pero solo a nombre de su propio NIT (igualmente contra cualquier adquirente y sin firma). Hay que conocer un NIT de adquirente del directorio (se listan/consultan) y un periodo abierto.
- **No se necesita:** la clave de firma del emisor, ni rol de administrador, ni tocar la conciliación, ni consentimiento del adquirente.
- **Qué limita el efecto:** el adquirente y el emisor deben existir en el directorio y no ser el mismo NIT; el periodo debe estar `abierto`; el total ≤ `VALOR_MAXIMO`; el CUFE debe ser coherente (lo recalcula el servidor). La factura queda con `verificacion_firma: "pendiente"`, visible en el detalle, pero **igual cuenta** en el resumen y la cartera.

## Impacto

Rompe la integridad del libro contable y la confianza del resumen tributario que el adquirente lleva a su declaración de IVA. Un tercero con una credencial de transmisión inyecta, sin firma y sin que el emisor exista detrás de la operación, asientos ACEPTADOS en la cuenta de cualquier adquirente:

- **Ejemplo observado:** factura `FORJADA-9001` por **$2 380 000 000** (base $2 000 000 000 + IVA $380 000 000) a nombre de *Talleres La Ceiba S.A.S.* contra *Mercado San Jorge S.A.S.* (periodo 2026-11). El **IVA descontable** del adquirente pasó de **$351 500** a **$380 351 500** y el total facturado de **$2 201 500** a **$2 382 201 500**; aparece además como cuenta por pagar en la cartera.
- Consecuencia: el adquirente se descuenta un IVA que no le corresponde (riesgo tributario/sancionatorio) o ve inflada su cartera; el supuesto emisor queda asociado a facturas que no emitió. Se puede repetir para cualquier adquirente del directorio.

## Remediación sugerida (cierra la causa)

1. **La modalidad no puede decidir si se autentica.** Toda factura que llegue a `asentar` debe tener autenticidad probada. En contingencia, **no asentar como ACEPTADA sin firma**: radicar en estado «recibida/pendiente» que **no** alimente el libro ni el resumen, y asentarla solo cuando la conciliación aporte y verifique la firma del emisor (o una autorización de contingencia firmada/fuera de banda del propio emisor).
2. **La firma debe ser obligatoria para que el documento cuente,** en ambos caminos; exigir `firmas.verificar(...)` siempre antes de `asentar`.
3. **Separar «radicado» de «asentado» de verdad:** que `reportes.resumen_tributario` y `cartera` excluyan los asientos con `verificacion_firma != verificada` (hoy los suman).
4. **La cuenta `integracion` no debería poder emitir por cualquier emisor sin prueba criptográfica**: debe presentar la firma del emisor (que la bóveda custodia) para cada factura; transmitir no es firmar.

**Criterio de verificación:** con cualquier sesión de transmisión, un `POST /api/v1/facturas` en modalidad `contingencia` **sin** firma válida no debe producir ningún asiento que aparezca en `resumen-tributario` ni en `cartera`; `total_facturado`/`iva_descontable` solo deben moverse con facturas de `verificacion_firma = verificada`; y una prueba automática que afirme que `asentar` nunca se invoca sin firma verificada.

## Referencias (opcional)

- OWASP API Security Top 10 — API5: Broken Function Level Authorization / API6: Unrestricted Access to Sensitive Business Flows.
- CWE-345: Insufficient Verification of Data Authenticity.
- CWE-306: Missing Authentication for Critical Function (asentar sin firma).
- CWE-347: Improper Verification of Cryptographic Signature.
