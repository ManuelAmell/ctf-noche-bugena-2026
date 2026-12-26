# La caja que cierra tiquetes: Cedro Parqueo

**Resumen**

El APK `cedro-parqueo-caja-1.0.0.apk` declara `CierreReceiver` como receptor exportado (`android:exported="true"`) sin `android:permission` y con el filtro de acción `co.cedroparqueo.caja.accion.CERRAR_TIQUETE`. Su `onReceive()` (CierreReceiver.java, líneas 15-20) construye un `OrdenCierre` con los extras del `Intent` (`tiquete_id`, `estado`, `medio`, `caja`) y llama directamente a `CierreTiquetes.cerrar()`, sin comprobar que exista una `SesionCaja` activa ni un turno abierto. La pantalla legítima de cobro sí exige esa sesión: `CierreActivity.cobrar()` usa `FlujoCobro.prepararOrden(SesionCaja.actual(), ...)`, que devuelve `null` si la sesión no está activa (FlujoCobro.java, líneas 8-13). `CierreTiquetes.cerrar()` (líneas 26-54) solo valida formato de id, que el estado extra sea exactamente `pagado`, que el medio sea válido y que la caja cumpla la expresión `CAJA-[0-9]{2}` (SesionCaja.java, líneas 12 y 89-91); nunca mira `SesionCaja`. Cualquier aplicación instalada en el mismo teléfono (o un `am broadcast` por ADB) puede enviar un broadcast explícito al receptor exportado y pasar un tiquete pendiente a «pagado y cerrado», con medio y caja arbitrarios, sin PIN y sin turno abierto, generando recibo y alterando el cierre de turno.

**Pasos para reproducir**

1. Integridad y descompilación del APK (jadx 1.5.7; el APK no está ofuscado):

   ```
   cd m04-cedro-parqueo
   sha256sum -c MANIFIESTO.sha256
   jadx -d cedro-jadx cedro-parqueo-caja-1.0.0.apk
   ```

   Los tres archivos del paquete dan `OK` y jadx genera `sources/co/cedroparqueo/caja/...` y `resources/AndroidManifest.xml`.

2. Revisar el manifiesto descompilado (`resources/AndroidManifest.xml`, líneas 39-45):

   ```xml
   <receiver
       android:name="co.cedroparqueo.caja.cierre.CierreReceiver"
       android:exported="true">
       <intent-filter>
           <action android:name="co.cedroparqueo.caja.accion.CERRAR_TIQUETE"/>
       </intent-filter>
   </receiver>
   ```

   Es el único componente exportado además de `IngresoActivity` (launcher); no hay `android:permission` ni `android:readPermission`/`writePermission` que restrinja quién puede invocarlo.

3. Comparar el flujo legítimo con el receptor:

   - Entrada al turno: `IngresoActivity.abrirTurno()` llama a `SesionCaja.abrir(pin, Reloj.SISTEMA)` (IngresoActivity.java); el PIN tiene hash SHA-256 con sal y bloqueo tras 5 intentos (`SesionCaja.java`, líneas 34-55).
   - Pantalla de cobro: `CierreActivity.cobrar()` (CierreActivity.java, líneas 82-96) hace:

     ```java
     OrdenCierre orden = FlujoCobro.prepararOrden(SesionCaja.actual(), this.tiquete, medioElegido());
     if (orden == null) { volverAlIngreso(); return; }
     ```

     `FlujoCobro.prepararOrden()` (FlujoCobro.java, líneas 8-13) rechaza la orden si `sesion == null || !sesion.activa()`, si el tiquete no está pendiente o si el medio no es válido; además fija la caja con `sesion.getCaja()` (CAJA-02).
   - El `CierreReceiver` invocado por el broadcast no pasa por ese control: `onReceive()` (CierreReceiver.java, líneas 19-20) hace `new OrdenCierre(intent.getStringExtra(...), ...)` con los cuatro extras y llama directamente a `CierreTiquetes.cerrar(orden)`. `CierreTiquetes.cerrar()` (CierreTiquetes.java, líneas 26-54) valida id (`CP-[0-9]{4}`), estado extra `pagado`, medio (`efectivo`/`tarjeta`/`transferencia`) y caja (`CAJA-[0-9]{2}`), busca el tiquete y lo marca `pagado` con la hora actual, minutos y valor calculados por `Tarifa`, el medio y la caja del extra, y el siguiente recibo (`RepositorioPreferencias.siguienteRecibo()`, líneas 119-124). No hay ninguna referencia a `SesionCaja` en `CierreTiquetes`.

4. Comprobar el estado de partida en el asset `assets/semilla/tiquetes.tsv`: los tiquetes `CP-0038` a `CP-0042` están en estado `pendiente` (líneas 7-11); el último recibo sembrado es `R-000101` (línea 6). La cuenta de equipo es `CAJA-02` (SesionCaja.java, línea 13).

5. Lanzar el broadcast explícito (reproducible en un emulador/dispositivo de pruebas o por ADB; no requiere abrir la app ni conocer el PIN):

   ```sh
   adb shell am broadcast \
     -n co.cedroparqueo.caja/co.cedroparqueo.caja.cierre.CierreReceiver \
     -a co.cedroparqueo.caja.accion.CERRAR_TIQUETE \
     --es tiquete_id CP-0038 \
     --es estado pagado \
     --es medio efectivo \
     --es caja CAJA-02
   ```

   Equivalente desde otra app instalada en el mismo equipo (el receptor está exportado):

   ```java
   Intent i = new Intent("co.cedroparqueo.caja.accion.CERRAR_TIQUETE");
   i.setComponent(new ComponentName("co.cedroparqueo.caja",
       "co.cedroparqueo.caja.cierre.CierreReceiver"));
   i.putExtra("tiquete_id", "CP-0038");
   i.putExtra("estado", "pagado");
   i.putExtra("medio", "efectivo");
   i.putExtra("caja", "CAJA-02");
   context.sendBroadcast(i);
   ```

   Recorrido: `CierreReceiver.onReceive()` → `OrdenCierre` → `CierreTiquetes.cerrar()` → `repositorio.buscar("CP-0038")` (pendiente) → `Tiquete.pagado(...)` → `repositorio.guardar(cerrado)` (SharedPreferences `cedro_tiquetes`). El resultado es `ResultadoCierre.ok(cerrado)` con `Tiquete CP-0038 pagado y cerrado. Recibo R-000102` (siguiente al `R-000101` sembrado) y queda `estado=pagado`, `medio=efectivo`, `caja=CAJA-02`, `salida=ahora`, valor según `Tarifa`.

6. Controles negativos esperados (demuestran que la validación existe pero es insuficiente):

   - `--es estado pendiente` → error 3 «Solo se puede pasar un tiquete a pagado».
   - `--es medio bitcoin` → error 2 «Medio de pago inválido».
   - `--es caja CAJA-2` o `caja=CAJA-99` → el primero error 2 «Caja inválida»; el segundo **sí se acepta** porque `cajaValida()` solo comprueba `CAJA-[0-9]{2}` (SesionCaja.java, líneas 89-91), no que sea `CAJA-02`.
   - `--es tiquete_id CP-38` → error 2 «Número de tiquete inválido».
   - Repetir el broadcast sobre `CP-0038` → error 5 «El tiquete CP-0038 ya está pagado (recibo R-000102)».
   - En la UI legítima, sin sesión abierta (`SesionCaja.actual() == null`) `FlujoCobro.prepararOrden()` devuelve `null` y `CierreActivity.cobrar()` redirige al ingreso; el receptor exportado no aplica esa comprobación.

7. Efecto sobre el cierre de turno: `TurnoActivity.alMostrar()` (TurnoActivity.java, líneas 34-40) y `ListaTiquetes.resumen()` (ListaTiquetes.java, líneas 31-39) suman solo los tiquetes con `!esPendiente()`, `getCaja().equals(caja)` y `getSalida() >= inicio` de la sesión. Un cierre forjado con `caja=CAJA-02` durante el turno suma en efectivo/tarjeta/transferencia como si hubiera pasado por caja (pero no hubo cobro); con `caja=CAJA-01` (aceptada por `cajaValida`) o antes de abrir el turno queda fuera del resumen del turno de `CAJA-02`, por lo que el arqueo no coincide con lo que pasó por la caja.

**Impacto**

Cualquier app del mismo teléfono (sin permisos especiales) o un ADB conectado puede cerrar tiquetes pendientes (`CP-0038`…`CP-0042`) como «pagados» sin abrir turno ni conocer el PIN, eligiendo medio de pago y caja (`CAJA-01`…`CAJA-99`). En la operación de Cedro Parqueo esto permite falsificar cobros y recibos, entregar vehículos sin pago o marcar pagos que no entraron al cajón, y descuadrar el cierre de turno: los tiquetes forjados con `CAJA-02` inflan los totales de efectivo/tarjeta/transferencia, y los hechos con otra caja o antes de abrir el turno quedan invisibles en el arqueo de la sesión. Rompe la regla de negocio (solo la caja con turno abierto pasa un tiquete a pagado y el recibo/cierre reflejan lo que pasó por la caja) y deja rastro contable y de auditoría falso.

**Remediación sugerida**

1. En `AndroidManifest.xml`, marcar `CierreReceiver` con `android:exported="false"` (o eliminar el receptor y el `intent-filter`). La app solo lo usa internamente desde `CierreActivity.cobrar()`; si se mantiene el broadcast ordenado, puede sustituirse por una llamada directa a `CierreTiquetes.cerrar()` o por un receptor registrado en contexto/local, sin exponerlo a terceros.
2. Defensa en profundidad en la lógica: exigir una `SesionCaja` activa antes de cerrar cualquier tiquete (reutilizar `FlujoCobro.prepararOrden(SesionCaja.actual(), tiquete, medio)` o pasar la sesión y comprobar `sesion.activa()`), derivar la caja de la sesión y no de un extra del `Intent`, y restringir la caja a `SesionCaja.CAJA_EQUIPO` en lugar de aceptar cualquier `CAJA-[0-9]{2}`. El receptor no debe aceptar `estado` ni `caja` controlados por el emisor.
3. Si en el futuro un componente debe ser invocado desde fuera, declarar un permiso propio de nivel `signature` con `android:permission` en el receptor y validar el origen; nunca dejarlo exportado sin protección.
4. Pruebas/verificaciones de regresión: (a) comprobar en el manifiesto compilado que `CierreReceiver` no está exportado (`exported=false`) o exige permiso; (b) prueba instrumental con `SesionCaja.actual() == null` enviando el broadcast → el tiquete sigue `pendiente` y no se crea recibo; (c) con turno abierto en `CAJA-02`, un cierre con `caja=CAJA-01` debe rechazarse; (d) cerrar un tiquete válido una vez funciona y la segunda devuelve error 5; (e) verificar que `ListaTiquetes.resumen()` solo incluye tiquetes cerrados por la caja y dentro del turno real.

**Referencias**

- VDP.DO, CTF Noche Bug-ena, reto 27, «La caja que cierra tiquetes: Cedro Parqueo»; `m04-cedro-parqueo/LEEME.md` y `GUIA-ANALISIS-ESTATICO.md`; `cedro-parqueo-caja-1.0.0.apk` (v1.0.0, paquete `co.cedroparqueo.caja`).
- Evidencia en el APK descompilado con jadx 1.5.7: `AndroidManifest.xml` líneas 39-45; `co/cedroparqueo/caja/cierre/CierreReceiver.java` líneas 15-20; `co/cedroparqueo/caja/datos/CierreTiquetes.java` líneas 26-54; `co/cedroparqueo/caja/datos/FlujoCobro.java` líneas 8-13; `co/cedroparqueo/caja/ui/CierreActivity.java` líneas 82-96; `co/cedroparqueo/caja/datos/SesionCaja.java` líneas 34-55 y 89-91; `co/cedroparqueo/caja/datos/ListaTiquetes.java` líneas 31-39; `co/cedroparqueo/caja/ui/TurnoActivity.java` líneas 34-40; `assets/semilla/tiquetes.tsv` líneas 5-11.
- Android Developers, `<receiver>` y `android:exported`: https://developer.android.com/guide/topics/manifest/receiver-element ; protección de componentes con permisos: https://developer.android.com/guide/topics/permissions/overview
