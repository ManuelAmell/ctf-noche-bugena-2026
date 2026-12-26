# Costa Guía 2.3.0 — Actividad exportada `LectorActivity` entrega el perfil privado del viajero a HTML/JS de un tercero vía el puente `CostaGuiaPuente`

## Resumen

`LectorActivity` está **exportada** y publica un `intent-filter` con `VIEW` + `BROWSABLE` + `DEFAULT` y `android:scheme="data"`. Cualquier app instalada (sin ningún permiso) —o, por la categoría `BROWSABLE`, una página que la víctima abra— puede lanzarla con un URI `data:text/html,...` que ella controla por completo. El único control de entrada, `Compuerta.esEnlaceAdmitido`, solo exige que la cadena **empiece por** `data:text/html`, cosa que el atacante satisface trivialmente porque es él quien escribe todo el `data:` URI. Ese contenido se carga en un `WebView` con **JavaScript habilitado** y con `addJavascriptInterface(new PuenteGuia(this), "CostaGuiaPuente")`. El puente expone `perfil()`, que devuelve el JSON completo del viajero (titular, documento, correo, reserva, código y nota) leído de las `SharedPreferences` privadas `perfil_privado`. Es decir: el HTML/JS de un tercero termina ejecutándose dentro del proceso de Costa Guía con acceso de lectura a datos personales que la app guarda como privados. El puente estaba pensado para las guías propias empaquetadas en `assets/` (`guia_santa_marta.html` llama `JSON.parse(CostaGuiaPuente.perfil())`), pero la puerta exportada deja que cualquier HTML externo use el mismo puente.

## Componente y ubicación

- **Sink (lo que se expone):** `co.costaguia.app.PuenteGuia.perfil()` — `PuenteGuia.java`, líneas 14–17 (`@JavascriptInterface`), que llama a `co.costaguia.app.DatosApp.perfilJson(Context)`. También `PuenteGuia.reserva()` (líneas 19–22).
- **Punto de montaje del sink:** `co.costaguia.app.LectorActivity.onCreate(Bundle)` — `LectorActivity.java`:
  - línea 32 `settings.setJavaScriptEnabled(true);`
  - línea 35 `this.visor.addJavascriptInterface(new PuenteGuia(this), "CostaGuiaPuente");`
  - línea 36 `this.visor.loadUrl(string);` (carga el URI externo controlado por el atacante)
- **Control de entrada insuficiente:** `co.costaguia.app.Compuerta.esEnlaceAdmitido(String)` — `Compuerta.java`, línea 12: `return str.startsWith("data:text/html");`
- **Puerta de entrada (declaración):** `AndroidManifest.xml` → `<activity android:name="co.costaguia.app.LectorActivity" android:exported="true">` con `intent-filter`: `action VIEW`, `category DEFAULT` + `BROWSABLE`, `<data android:scheme="data"/>`.

(Descompilado con `jadx` 1.5.6; SHA-256 del APK verificado = `f34a92332763f311663a755f91a0ada0c5a1d6bf790feddbace1ce9435706d05`, coincide con `manifiesto-build.md`.)

## Flujo fuente → sink

```
Actor: otra app instalada (0 permisos) o una página web abierta por la víctima
  → Entrada controlada: Intent VIEW con Uri data:text/html,<HTML+JS del atacante>
     (LectorActivity.onCreate: intent.getData().toString(), líneas 23–24)
  → Comprobación: Compuerta.esEnlaceAdmitido(string)  (línea 26)
       solo valida string.startsWith("data:text/html")  →  PASA (el atacante controla todo el URI)
  → Operación final: WebView con JS ON (l.32) + puente "CostaGuiaPuente" (l.35) + loadUrl(string) (l.36)
       el JS del atacante ejecuta:  JSON.parse(CostaGuiaPuente.perfil())
  → Dato/efecto: DatosApp.perfilJson() devuelve desde SharedPreferences "perfil_privado"
       { titular, documento, correo, reserva, codigo, nota }  →  queda en manos del script del tercero
```

## Pasos para reproducir (sobre el APK, sin dispositivo)

1. Verificar el APK: `sha256sum costa-guia-2.3.0.apk` → `f34a9233…706d05` (igual que `manifiesto-build.md`).
2. Leer el manifiesto: `LectorActivity` es `exported="true"` y acepta `scheme="data"` con `BROWSABLE`.
   ```bash
   jadx -d src costa-guia-2.3.0.apk
   sed -n '1,40p' src/resources/AndroidManifest.xml
   ```
3. Confirmar la cadena en el Java descompilado: `LectorActivity.java` (gate → JS → puente → loadUrl), `Compuerta.java` (solo `startsWith`), `PuenteGuia.java` (`perfil`/`reserva` anotados `@JavascriptInterface`) y `DatosApp.java` (datos del viajero en `SharedPreferences "perfil_privado"`).
4. Construir el URI del atacante (demuestra que pasa el gate y usa el puente). Equivale a lo que haría otra app con `startActivity(new Intent(Intent.ACTION_VIEW, Uri.parse(URI)).setClassName("co.costaguia.app","co.costaguia.app.LectorActivity"))`:
   ```
   data:text/html,<script>
     var p = JSON.parse(CostaGuiaPuente.perfil());
     document.title = p.documento + "|" + p.correo + "|" + p.reserva; // el dato ya está en el contexto del atacante
   </script>
   ```
   El prefijo `data:text/html` satisface `Compuerta.esEnlaceAdmitido`; el `<script>` corre con el puente montado y obtiene el perfil.
5. (Opcional, no calificado) Confirmación en ejecución:
   ```bash
   adb install -r costa-guia-2.3.0.apk
   adb shell am start -a android.intent.action.VIEW -n co.costaguia.app/.LectorActivity \
     -d 'data:text/html,<script>document.title=CostaGuiaPuente.perfil()</script>'
   ```
   Etiquétese como verificación en ejecución con modelo y versión de Android; el hallazgo no la necesita.

## Actor y precondiciones

- **Quién:** cualquier aplicación instalada en el mismo teléfono, **sin ningún permiso** (la app objetivo no exige `android:permission` en el componente). Alternativamente, por `BROWSABLE` + `DEFAULT`, un navegador puede despachar a esta actividad un enlace `data:text/html` que la víctima abra (depende del navegador; muchos ya no navegan a `data:` de nivel superior, por lo que la vía fiable y universal es otra app local).
- **Qué debe ocurrir antes:** Costa Guía 2.3.0 instalada. El atacante conoce el nombre del puente (`CostaGuiaPuente`) y del método (`perfil`/`reserva`); ambos se extraen del propio APK en segundos (como arriba). No hace falta root, ni credenciales, ni que la víctima tenga sesión abierta: los datos se siembran en `SharedPreferences` la primera vez que se leen (`DatosApp.campo`).

## Controles existentes (y por qué no cierran el caso)

- **`Compuerta.esEnlaceAdmitido` (prefijo `data:text/html`):** solo filtra por esquema/MIME, no por origen ni confianza. Precisamente `data:text/html` es, por definición, marcado + script **totalmente controlado por quien emite el URI**; pasar el filtro garantiza que corre JS del atacante. No es una defensa contra este actor.
- **`setAllowFileAccess(false)` y `setAllowContentAccess(false)` (líneas 33–34):** impiden que el HTML del atacante lea `file://` y `content://`. Cierran *otros* vectores (lectura de ficheros/proveedores), pero **no** tocan el puente JS, que es la vía del hallazgo.
- **`@JavascriptInterface` + targetSdk 33:** desde API 17 solo se exponen los métodos anotados, no reflexión arbitraria. Mitiga la ejecución de código, pero `perfil()` y `reserva()` ya bastan para filtrar el perfil.
- **Sin permiso `INTERNET` y sin `WebViewClient`:** no hay canal de red desde el `WebView`, y los esquemas desconocidos (`intent://`, `app-del-atacante://`) no se auto-lanzan sin `shouldOverrideUrlLoading`. Esto **limita la exfiltración remota directa** (ver Impacto), pero no evita que el dato privado quede materializado dentro del script del tercero: la frontera de confidencialidad ya se cruzó.
- **`allowBackup="false"` y `ReservaActivity exported="false"`:** correctos, pero ajenos a esta ruta.

## Controles negativos (entradas que la app sí rechaza)

Para delimitar el alcance, estas entradas **no** pasan `Compuerta.esEnlaceAdmitido` y terminan en `Toast "enlace no admitido"` + `finish()` (líneas 26–29), sin montar el `WebView`:

- `data:text/plain,hola` → rechazada (no empieza por `data:text/html`).
- `file:///data/data/co.costaguia.app/shared_prefs/perfil_privado.xml` → rechazada.
- `content://co.costaguia.app/...` → rechazada.
- `https://evil.example/x` o `javascript:CostaGuiaPuente.perfil()` → rechazadas.
- `null` (Intent sin `data`) → `string` queda `null`, `esEnlaceAdmitido(null)` devuelve `false` → rechazada.

Además, aunque el contenido pasara, `file://`/`content://` desde dentro del `WebView` están bloqueados por `setAllowFileAccess(false)`/`setAllowContentAccess(false)`: entendido el límite, el único recurso que realmente se expone por esta ruta es el que entrega el puente (`perfil`/`reserva`), no el sistema de ficheros.

## Impacto

Divulgación entre apps de datos personales del viajero a código de un tercero, cruzando el límite de la propia aplicación. Con Costa Guía instalada, una app sin permisos invoca `LectorActivity` con un `data:text/html` y su JavaScript obtiene el perfil privado completo: **titular `Ana Lucía Redondo`, documento `SYN-CC-1088733`, correo `ana.redondo@correo-sintetico.co`, reserva `CG-2026-00412`, código y la nota de preaprobación** (datos sintéticos de ejemplo). La app promete que la guía se arma y se lee "en el teléfono… sin conexión", pero no que su perfil privado pueda leerlo contenido ajeno: ese es el aislamiento roto.

**Alcance honesto de la exfiltración:** como la app no declara `INTERNET`, no instala `WebViewClient` y bloquea `file`/`content`, **no hay un canal directo** para que ese script envíe el dato a un servidor remoto ni para que la app lanzadora lo lea de vuelta por un esquema propio. El dato queda disponible dentro del script del atacante en el proceso de Costa Guía; un canal de salida adicional (por ejemplo, el portapapeles del sistema vía `document.execCommand('copy')`, legible por otra app según la versión de Android) sería un paso extra y dependiente de versión, no demostrado aquí en estático. Aun sin ese paso, el defecto —entrada de un tercero → datos privados— es real y reproducible sobre el APK.

## Remediación sugerida

1. **No exportar el lector, o no exponerle el puente a contenido externo.** Lo más limpio: `LectorActivity` con `android:exported="false"` y que la app abra las guías de `assets/` por su cuenta; o separar dos actividades: una interna (con `CostaGuiaPuente`) para las guías propias y otra exportada **sin** `addJavascriptInterface` para contenido externo.
2. **No montar el puente para URIs externos.** Solo añadir `CostaGuiaPuente` cuando el contenido provenga de un origen de confianza de la app (p. ej. `file:///android_asset/...` propio), nunca cuando el URI venga de `getIntent().getData()`.
3. **Reemplazar `Compuerta` por una validación por origen, no por prefijo.** Un filtro `startsWith("data:text/html")` no acredita confianza; si se insiste en `data:`, no habilitar JS ni el puente para ese contenido.
4. **Minimizar el puente:** `perfil()` no debería devolver documento ni correo completos a un `WebView`; exponer solo lo mínimo para pintar la guía (p. ej. solo el código de reserva ofuscado) y nunca el documento de identidad.
5. **Desactivar JavaScript** en el lector si las guías empaquetadas no lo necesitan de verdad, o usar `WebViewAssetLoader` con un origen controlado.

## Referencias (opcional)

- OWASP MASVS / MASTG — Platform Interaction: pruebas de `WebView` y `addJavascriptInterface`, y de componentes IPC exportados.
- OWASP Mobile Top 10 — M4: Insufficient Input/Output Validation; M8: Security Misconfiguration.
- CWE-749: Exposed Dangerous Method or Function (interfaz JS expuesta a contenido no confiable).
- CWE-927: Use of Implicit Intent for Sensitive Communication / componente exportado alcanzable por terceros.
- CWE-200: Exposure of Sensitive Information to an Unauthorized Actor.
- Android: guía de seguridad de `WebView` (`addJavascriptInterface`, `setAllowFileAccess`, orígenes de confianza).
