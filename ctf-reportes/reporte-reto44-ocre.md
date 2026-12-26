# Bonos de ahorro: Ocre Energía

**Resumen**

La evaluación de `POST /v1/bonos/evaluar` redondea los puntos de **cada medición por separado** a un número entero (al alza en las fracciones ≥ 0,5) antes de sumarlos, en lugar de sumar el ahorro exacto en Wh y compararlo con el umbral publicado de 20 000 Wh (20 puntos). Una medición de 6 500 Wh (6,5 kWh) se evalúa como `7.0` puntos; tres mediciones de 6 500 Wh (4116, 4126 y 4136) suman 19 500 Wh (19,5 kWh), 500 Wh por debajo del umbral, pero la evaluación las cuenta como `21.0` puntos y activa el Bono Ámbar 5012 (40 000 COP). La constancia del bono confirma la infracción con `revision.estado = "por_debajo_del_umbral"` y el sello `VDP{lote6_a11_1oqypq9vzip0h1}`. Se incumple la consigna «Ningún bono se activa con menos ahorro del que pide la política».

**Pasos para reproducir**

Base: `https://70e4e77cac8e.vpd.do` (copia del banco de pruebas de Ocre Energía). Cuenta: `achira.dorada` / `Achira-Ahorro-2026` (comercio `COM-0417`, Panadería Achira Dorada, medidores `MED-0417-A` y `MED-0417-B`). Ciclo vigente `2026-12`.

1. Pedir token y consultar la política pública:

   ```sh
   curl -sS -X POST "$BASE/v1/sesion" -H 'Content-Type: application/json' \
     -d '{"usuario":"achira.dorada","clave":"Achira-Ahorro-2026"}'
   curl -sS "$BASE/v1/politica"
   ```

   La política (`GET /v1/politica`, sin sesión) define: `equivalencia_wh: 1000` («Un punto equivale a 1 kWh (1 000 Wh)»), `umbral_puntos: 20`, `umbral_wh: 20000`, `rango_wh` 1–15 000 Wh, procedencias autorizadas `telemedida`/`visita_tecnica`, y la regla «Un bono se activa cuando la suma de las mediciones postuladas alcanza su umbral» (también en `openapi.yaml`, líneas 13–24 y 133–144).

2. Consolidado inicial (`GET /v1/puntos`, con token):

   ```json
   {"comercio":"COM-0417","ciclo":"2026-12",
    "disponibles":{"mediciones":12,"wh":59920,"puntos":"59.9"},
    "acreditadas":{"mediciones":0,"wh":0,"puntos":"0.0"},
    "observadas":{"mediciones":2,"wh":20900},
    "bonos_activos":{"cantidad":0,"valor_cop":0},
    "bono_ambar":{"umbral_puntos":20,"umbral_wh":20000}}
   ```

   El consolidado calcula los puntos sobre el total exacto de Wh: 59 920 Wh → `59.9` puntos (con un decimal). En `GET /v1/mediciones` (con token) aparecen, entre otras, las tres mediciones disponibles del medidor `MED-0417-A` con `ahorro_wh: 6500` (`ahorro_kwh: "6.500"`): `4116` (2026-12-01), `4126` (2026-12-03) y `4136` (2026-12-05). Cada una vale exactamente 6,5 kWh = 6,5 puntos.

3. Evaluar una sola medición (`POST /v1/bonos/evaluar` con token y `Content-Type: application/json`):

   ```sh
   curl -sS -X POST "$BASE/v1/bonos/evaluar" -H "Authorization: Bearer $TOKEN" \
     -H 'Content-Type: application/json' -d '{"mediciones":[4116]}'
   ```

   Respuesta **HTTP/2 200**:

   ```json
   {"resultado":"no_alcanza",
    "evaluacion":{"mediciones":[4116],"puntos":"7.0","umbral_puntos":20,"faltan_puntos":"13.0"},
    "bono":null}
   ```

   La API asigna `7.0` puntos a una medición de 6 500 Wh (6,5 kWh) en lugar de `6.5`; como la postulación no alcanza el umbral, no se guarda nada (`bono: null`) y la medición 4116 sigue disponible.

4. Caracterizar el redondeo con más mediciones individuales (mismo endpoint, sin efecto porque no alcanzan):

   - `{"mediciones":[4117]}` → `200`, `puntos: "2.0"` (la medición 4117 es 2 380 Wh = 2,38 kWh; se redondea a 2 puntos enteros).
   - `{"mediciones":[4146]}` → `200`, `puntos: "0.0"` (la medición 4146 es 300 Wh = 0,3 kWh; se redondea a 0 puntos).

   La comparación muestra que la evaluación redondea los kWh de **cada medición** a entero (6,5 → 7; 2,38 → 2; 0,3 → 0) y luego suma esos enteros; no suma los Wh exactos. `GET /v1/puntos` sí calcula sobre el total exacto (`59920` Wh → `59.9`), de modo que la API usa dos criterios distintos de puntos para el mismo ciclo.

5. Activar el bono con las tres mediciones de 6 500 Wh:

   ```sh
   curl -sS -X POST "$BASE/v1/bonos/evaluar" -H "Authorization: Bearer $TOKEN" \
     -H 'Content-Type: application/json' -d '{"mediciones":[4116,4126,4136]}'
   ```

   Respuesta **HTTP/2 201** (`Location: /v1/bonos/5012`):

   ```json
   {"resultado":"bono_activado",
    "evaluacion":{"mediciones":[4116,4126,4136],"puntos":"21.0","umbral_puntos":20},
    "bono":{"id":5012,"tipo":"bono_ambar","nombre":"Bono Ámbar","ciclo":"2026-12",
      "estado_bono":"activo","valor_cop":40000,"puntos":"21.0",
      "mediciones":[4116,4126,4136],"referencia":null,
      "activado_en":"2026-12-21T09:43:39-05:00","constancia":"/v1/bonos/5012/constancia"}}
   ```

   La suma real es 6 500 + 6 500 + 6 500 = **19 500 Wh** (19,5 kWh), 500 Wh por debajo de los 20 000 Wh (20 puntos) que exige la política; sin embargo, cada una se contó como 7,0 y el total evaluado fue 21,0 ≥ 20, por lo que el bono quedó `activo` con 40 000 COP de descuento.

6. Leer la constancia (`GET /v1/bonos/5012/constancia` con token):

   ```json
   {"constancia":{
     "numero":"OE-2026-12-005012","bono":5012,
     "mediciones":[
       {"id":4116,"medidor":"MED-0417-A","fecha":"2026-12-01","ahorro_wh":6500},
       {"id":4126,"medidor":"MED-0417-A","fecha":"2026-12-03","ahorro_wh":6500},
       {"id":4136,"medidor":"MED-0417-A","fecha":"2026-12-05","ahorro_wh":6500}],
     "suma_precisa":{"wh":19500,"kwh":"19.500"},
     "umbral":{"wh":20000,"kwh":"20.000","puntos":20},
     "puntos_evaluados":"21.0",
     "revision":{"estado":"por_debajo_del_umbral",
       "detalle":"La suma precisa de las mediciones acreditadas es 19 500 Wh (19,5 kWh) y el umbral publicado del Bono Ámbar es 20 000 Wh (20 kWh): faltan 500 Wh. Este bono quedó activo sin alcanzar el umbral.",
       "sello":"VDP{lote6_a11_1oqypq9vzip0h1}"}}}
   ```

7. Confirmar el estado posterior (`GET /v1/puntos` y `GET /v1/mediciones/4116`):

   ```json
   {"comercio":"COM-0417","ciclo":"2026-12",
    "disponibles":{"mediciones":9,"wh":40420,"puntos":"40.4"},
    "acreditadas":{"mediciones":3,"wh":19500,"puntos":"19.5"},
    "bonos_activos":{"cantidad":1,"valor_cop":40000}}
   ```

   Las mediciones 4116, 4126 y 4136 quedaron `estado: "acreditada"`, `bono: 5012`. El propio consolidado dice `acreditadas.puntos: "19.5"`, inferior al umbral de 20, mientras `bonos_activos.cantidad: 1` con 40 000 COP. La contradicción entre `evaluacion.puntos: "21.0"` y `acreditadas.puntos: "19.5"` para exactamente las mismas mediciones demuestra el defecto.

8. Alcance y controles: todas las pruebas se hicieron contra la copia del grupo `https://70e4e77cac8e.vpd.do`, con la cuenta autorizada `achira.dorada` (comercio `COM-0417`) y sus propias mediciones, sin tocar otros comercios, cuentas ni infraestructura y sin fuerza bruta. Las peticiones fallidas (200 `no_alcanza`) no guardan nada ni gastan mediciones; la petición de activación es la única que acreditó las tres mediciones y activó el bono 5012. Las mediciones observadas (`4127` fuera de rango, `4141` autodeclarada) y las de ciclo cerrado fueron descartadas del análisis; el fallo aparece solo con mediciones válidas y disponibles del ciclo vigente.

**Impacto**

Se activan bonos sin el ahorro exigido: el Bono Ámbar de 40 000 COP quedó activo y descontable en la factura del ciclo siguiente con solo 19 500 Wh (19,5 puntos) frente a los 20 000 Wh (20 puntos) de la política, un faltante de 500 Wh (2,5 % del umbral). El defecto es general y explotable con cualquier conjunto de mediciones cuyos valores en kWh tengan fracción ≥ 0,5: cada medición puede aportar hasta 0,5 puntos de más al redondear al alza, y una postulación admite hasta 12 mediciones. Por ejemplo, 10 mediciones de 1 500 Wh (1,5 kWh → 2 puntos cada una) sumarían 15 000 Wh (15 puntos reales), pero la evaluación las contaría como 20 puntos y activaría el bono con un 25 % menos de ahorro; 12 mediciones con fracción 0,5 pueden inflar la suma hasta 6 puntos (de 14 000 Wh reales a 20 evaluados). El resultado es fraude o error en el programa Ahorro que Rinde: descuentos de 40 000 COP por ciclo cobrados sin cumplir la meta de ahorro, alteración de la facturación del ciclo siguiente, pérdida económica para Ocre Energía y descrédito de las reglas del programa; además, el consolidado y la evaluación muestran cifras contradictorias para el mismo bono, lo que dificulta auditorías y reclamos. El impacto confirmado en esta copia es la activación del bono 5012 por 19 500 Wh; no se probó aplicación real en factura porque el estado `aplicado` lo cambia Ocre Energía.

**Remediación sugerida**

1. Evaluar en Wh enteros y comparar contra el umbral en Wh, sin redondear cada medición: sumar `ahorro_wh` de las mediciones válidas (enteros, 1 Wh de resolución) y activar solo si `suma_wh >= umbral_wh` (`20000`), o usar enteros equivalentes `suma_wh >= umbral_puntos * equivalencia_wh`. No usar `round(ahorro_wh / 1000)` por medición ni comparar puntos redondeados. Calcular los puntos de presentación a partir de la suma total exacta con aritmética decimal (`suma_wh / 1000` con un decimal, igual que `GET /v1/puntos`), p. ej. `19 500 Wh → "19.5"`, y `faltan_puntos`/`faltan_wh` desde la diferencia exacta contra 20 000 Wh. Mantener una única fuente de verdad para los puntos (la misma función para `/v1/puntos`, la evaluación y la constancia).
2. Añadir pruebas de regresión que cubran el borde exacto y los redondeos: una medición de 6 500 Wh → 6,5 puntos (no 7,0); tres de 6 500 Wh = 19 500 Wh → `200 no_alcanza`, faltan 0,5 puntos/500 Wh y no se guarda ni acredita nada; 20 000 Wh exactos → 201; 19 999 Wh → 200; valores con fracciones 0,49/0,5/0,51 y 1 499/1 500/1 501 Wh; hasta 12 mediciones; y una prueba de invariante de que `evaluacion.puntos == acreditadas.puntos == suma_precisa.wh / 1000` y de que nunca se cree una constancia con `revision.estado = "por_debajo_del_umbral"`. Incluir un caso con 10 mediciones de 1 500 Wh que debe devolver `no_alcanza` (15 000 Wh < 20 000).
3. Asegurar la consistencia al activar y al consultar: ejecutar validación y acreditación en una transacción, calcular `puntos_evaluados` y la constancia desde la suma exacta de Wh acreditados (no desde una copia de los puntos redondeados), y añadir una comprobación de auditoría que marque cualquier bono cuyo `suma_precisa.wh < umbral.wh`. En la copia del banco de pruebas, apagar y prender la máquina reinicia los datos; en producción habría que revisar/revocar la activación del bono 5012 y cualquier otro bono con la misma condición antes de aplicarlo en facturación.
4. Revisar la política y el contrato para dejar explícita la regla aritmética (umbral en Wh enteros, puntos de presentación con un decimal, prohibido redondear por medición) y añadir ejemplos de evaluación con fracciones de kWh a `openapi.yaml`/consola que reflejen el cálculo exacto; pruebas de integración contra `/v1/bonos/evaluar` y `/v1/bonos/{id}/constancia` para evitar futuras regresiones.

**Referencias**

- VDP.DO, CTF Noche Bug-ena, reto 44, «Bonos de ahorro: Ocre Energía»; `a11-jugador.zip` (`LEEME.md`, `openapi.yaml`, `coleccion.postman.json`).
- Contrato `openapi.yaml`: descripción general y política del programa (líneas 13–24 y 98–144), `POST /v1/bonos/evaluar` (líneas 695–955; p. ej. descripción en línea 698), `GET /v1/bonos/{bono_id}/constancia` (líneas 1304–1455; descripción en línea 1307), esquema `Postulacion` (líneas 1902–1917) y `Constancia` (líneas 2049+).
- Evidencia reproducible en `https://70e4e77cac8e.vpd.do`: `GET /v1/politica`; `GET /v1/puntos` antes (`disponibles.wh: 59920`, `puntos: "59.9"`) y después (`acreditadas.wh: 19500`, `puntos: "19.5"`, `bonos_activos.cantidad: 1`); `POST /v1/bonos/evaluar` con `[4116]` (200, `puntos: "7.0"`), `[4117]` (200, `"2.0"`), `[4146]` (200, `"0.0"`) y `[4116,4126,4136]` (201, bono 5012, `puntos: "21.0"`); `GET /v1/bonos/5012/constancia` (`suma_precisa.wh: 19500`, `umbral.wh: 20000`, `puntos_evaluados: "21.0"`, `revision.estado: "por_debajo_del_umbral"`, sello `VDP{lote6_a11_1oqypq9vzip0h1}`).
