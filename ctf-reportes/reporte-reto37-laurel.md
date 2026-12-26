# El cuaderno privado: Laurel Diario

**Resumen**

La app promete en Preferencias › Privacidad que los apuntes y el PIN «se guardan solo en este teléfono, en un archivo privado» y que ese archivo «queda por fuera de las copias de seguridad del teléfono y de la copia que se pasa a un teléfono nuevo»; solo deberían copiarse las preferencias de lectura. Sin embargo, el APK activa `android:allowBackup="true"` y sus dos reglas de copia incluyen **todas** las `sharedpref` (`<include domain="sharedpref" path="."/>`) excluyendo un archivo inexistente, `laurel_privado.xml`. El archivo real donde viven los apuntes y el material del PIN es `laurel_cuaderno.xml` (`Cuaderno.ARCHIVO = "laurel_cuaderno"`), que no coincide con la exclusión: queda incluido en la copia de seguridad de Android (nube en Android 6–11 y `cloud-backup`/`device-transfer` en Android 12+) y sale del teléfono con las notas en claro y el salt/hash del PIN.

**Pasos para reproducir**

Análisis estático del APK `laurel-diario-1.0.0.apk` (paquete `co.laureldiario.cuaderno`, versión 1.0.0) con `jadx 1.5.7`; el paquete llegó íntegro (`sha256sum -c MANIFIESTO.sha256` → los tres archivos `OK`). Se descompiló con `jadx -d laurel-jadx laurel-diario-1.0.0.apk`.

1. Manifiesto (`resources/AndroidManifest.xml`, líneas 10-19): `minSdkVersion 23`, `targetSdkVersion 34` y, en `<application>`:

   ```xml
   android:allowBackup="true"
   android:fullBackupContent="@xml/reglas_respaldo"
   android:dataExtractionRules="@xml/reglas_extraccion"
   ```

   Es decir, la app se declara respaldable y define reglas de copia para Android ≤11 (`fullBackupContent`) y para Android 12+ (`dataExtractionRules`).

2. Reglas de copia (`resources/res/xml/reglas_respaldo.xml`, líneas 2-9):

   ```xml
   <full-backup-content>
     <include domain="sharedpref" path="."/>
     <exclude domain="sharedpref" path="laurel_privado.xml"/>
   </full-backup-content>
   ```

   Y `resources/res/xml/reglas_extraccion.xml` (líneas 2-19), tanto en `<cloud-backup>` como en `<device-transfer>`:

   ```xml
   <include domain="sharedpref" path="."/>
   <exclude domain="sharedpref" path="laurel_privado.xml"/>
   ```

   El `include` con `path="."` incluye todos los `SharedPreferences` de la app; el `<exclude>` solo excluye un archivo llamado exactamente `laurel_privado.xml`.

3. Comprobar el nombre real del archivo privado: no existe ningún `laurel_privado` en el APK (búsqueda en `sources/` y `resources/`: cero apariciones salvo el propio XML de reglas). La clase `Cuaderno` define `ARCHIVO = "laurel_cuaderno"` (`datos/Cuaderno.java`, línea 15) y abre `contexto.getSharedPreferences(ARCHIVO, 0)` (`de()`, líneas 42-43), que Android materializa como `/data/data/co.laureldiario.cuaderno/shared_prefs/laurel_cuaderno.xml`. Las preferencias de lectura usan otro archivo: `Ajustes.ARCHIVO = "laurel_ajustes"` (`datos/Ajustes.java`, línea 8). El `<exclude path="laurel_privado.xml">` no coincide con ninguno de los dos y, en particular, no protege `laurel_cuaderno.xml`.

4. Ver qué guarda `laurel_cuaderno.xml`:
   - En `Cuaderno.fijarPin()` (líneas 50-57) se escriben `pin_sal` (16 bytes en hexadecimal, `Pin.BYTES_SAL`), `pin_huella` (PBKDF2WithHmacSHA1, 50.000 iteraciones, 256 bits; `Pin.java` líneas 11-14 y 36-40), `pin_iteraciones` e `intentos_fallidos`.
   - En `Cuaderno.guardar()` (líneas 139-164) se escriben, por cada apunte, `apunte_<id>_biblioteca`, `apunte_<id>_titulo`, `apunte_<id>_texto` y `apunte_<id>_creado`, además de `apuntes_ids` y `siguiente_id`. El texto del apunte se guarda en claro (`putString(clave(id, "texto"), texto2)`, línea 163).

5. Contrastar con la promesa de la app mostrada en Preferencias › Privacidad (`resources/res/values/strings.xml`, líneas 62-63, usada en `res/layout/activity_preferencias.xml`, línea 88):

   > «Tus apuntes y el PIN del cuaderno se guardan solo en este teléfono, en un archivo privado de la app. Laurel Diario no tiene cuenta ni usa internet. Ese archivo queda por fuera de las copias de seguridad del teléfono y de la copia que se pasa a un teléfono nuevo. Lo único que se copia son tus preferencias de lectura (tamaño de la letra, orden y biblioteca habitual)…»

   El archivo que contiene los apuntes y el material del PIN es precisamente el que las reglas no excluyen; en cambio, `laurel_ajustes.xml` (las preferencias de lectura) sí se copia, como se anuncia, pero junto a él se cuela `laurel_cuaderno.xml`.

6. Consecuencia en Android: con `allowBackup="true"`, en Android 6–11 el Auto Backup usa `fullBackupContent` (`reglas_respaldo.xml`) y en Android 12–14 el sistema usa `dataExtractionRules` para copia a la nube y transferencia entre dispositivos (`reglas_extraccion.xml`); en ambos casos la regla efectiva incluye `sharedpref/.` y no excluye `laurel_cuaderno.xml`. El archivo privado con las notas y el salt/hash del PIN entra en la copia de seguridad/transferencia del teléfono. No hay backup agent personalizado ni otro mecanismo que lo impida.

7. Controles y alcance: la app no tiene red ni servidor (lo confirma el manifiesto: no hay permiso `INTERNET`); no hay componentes exportados que expongan datos salvo la actividad launcher; el fallo está en el almacenamiento/backup del propio APK. La conclusión es de análisis estático: que el dispositivo tenga desactivadas las copias o no tenga cuenta de respaldo no cambia que la app declara `allowBackup="true"` y configura sus reglas para incluir el archivo privado; en cualquier teléfono con copia de seguridad/transferencia activas, el archivo se incluye.

**Causa raíz**

La lista de exclusión de backup está desalineada con el nombre real del archivo de preferencias: las reglas excluyen `laurel_privado.xml` (un nombre que no usa ninguna clase) mientras incluyen `sharedpref/.` completo, y la clase que guarda apuntes y PIN usa el archivo `laurel_cuaderno` (`laurel_cuaderno.xml`). Al no existir `laurel_privado.xml`, la exclusión no tiene efecto y el `include` de todo `sharedpref` hace que Android incluya `laurel_cuaderno.xml` en la copia de seguridad en la nube y en la transferencia a un teléfono nuevo. Además, los apuntes se guardan en texto plano en `SharedPreferences` y el verificador del PIN (sal + PBKDF2-HMAC-SHA1 de 50.000 iteraciones) se guarda en el mismo archivo; todo ello viaja en la copia si se extrae/restaura. La discrepancia entre la promesa de privacidad y la configuración real de backup (más el respaldo de un archivo que debía quedar fuera) es el fallo.

**Impacto**

Los apuntes privados de las visitas (títulos y textos en claro, biblioteca, fechas) y el salt/hash del PIN salen del teléfono en las copias de seguridad de Android (Auto Backup/nube) y en la transferencia a un Teléfono nuevo, en contra de la promesa explícita de la pantalla de privacidad. Quien tenga acceso a esa copia de seguridad (la cuenta de respaldo, una extracción forense o un dispositivo restaurado) puede leer los apuntes sin conocer el PIN, porque están en texto plano en `laurel_cuaderno.xml`. Además, con `pin_sal` y `pin_huella` (PIN de 6 cifras, `Pin.CIFRAS = 6`, PBKDF2-HMAC-SHA1 a 50.000 iteraciones) se pueden probar fuera de línea los 10^6 PIN posibles sin el freno de 30 s de la app ni límite de intentos; el salto a la aplicación/otros datos protegidos por ese PIN queda facilitado. En un caso real afecta a las notas de visitas (qué libros se dejaron, pendientes, contactos) de quien usa el cuaderno; el alcance es el propio dispositivo/cuenta de respaldo del usuario, sin servidor de Laurel Diario.

**Remediación sugerida**

1. Corregir las reglas de backup y alinearlas con los nombres reales: si el cuaderno debe quedar fuera de toda copia, usar `<exclude domain="sharedpref" path="laurel_cuaderno.xml"/>` en **ambos** sitios (en `fullBackupContent` y en `<cloud-backup>` y `<device-transfer>` de `dataExtractionRules`) y quitar el `<exclude>` de `laurel_privado.xml`. Mejor aún, no incluir `sharedpref/.` completo: si solo se quieren copiar las preferencias de lectura, usar `<include domain="sharedpref" path="laurel_ajustes.xml"/>` (sin el include genérico) y excluir explícitamente `laurel_cuaderno.xml`. Si no se necesita copiar nada de la app, declarar `android:allowBackup="false"` y dejar las reglas de extracción sin incluir el archivo del cuaderno (`fullBackupContent="false"`/reglas vacías). Verificar el resultado en el manifiesto fusionado y en las reglas compiladas del APK (`aapt dump xmltree ...`), no solo en el código fuente.
2. No guardar los apuntes en claro en `SharedPreferences`: cifrarlos en reposo con una clave de Android Keystore (p. ej. AES-GCM; `EncryptedSharedPreferences`/DataStore cifrado) y, si se deriva del PIN, combinarla con una clave no exportable del Keystore para que el archivo copiado no baste para descifrar; el verificador del PIN no debe salir en backups. Valorar subir el coste de KDF (PBKDF2-SHA256/Argon2/scrypt) y no basar la confidencialidad únicamente en un PIN de 6 cifras (10^6 combinaciones) si su hash puede acabar en una copia.
3. Centralizar el nombre del archivo de preferencias en una constante única y añadir una prueba automática/check de build que compruebe que el archivo real del cuaderno está excluido en `reglas_respaldo.xml` y `reglas_extraccion.xml` (cloud-backup y device-transfer), además de una prueba de copia/restauración (`bmgr backupnow`/`adb backup` o extracción del backup) que verifique que `laurel_cuaderno.xml` no aparece en la copia y que solo se copia `laurel_ajustes.xml` si ese es el comportamiento deseado.
4. Añadir una comprobación de que ningún `SharedPreferences` con datos sensibles se incluye por un `include` comodín; documentar en Preferencias › Privacidad el comportamiento tras el arreglo.

**Referencias**

- VDP.DO, CTF Noche Bug-ena, reto 37, «El cuaderno privado: Laurel Diario»; `m05-laurel-diario/LEEME.md` y `GUIA-ANALISIS-ESTATICO.md`; `m05-laurel-diario/laurel-diario-1.0.0.apk`.
- Evidencia en el APK descompilado con jadx 1.5.7: `AndroidManifest.xml` líneas 10-19; `res/xml/reglas_respaldo.xml` líneas 2-9; `res/xml/reglas_extraccion.xml` líneas 2-19; `datos/Cuaderno.java` líneas 15, 42-43, 50-57, 139-164; `datos/Ajustes.java` línea 8; `datos/Pin.java` líneas 11-14 y 36-40; `res/values/strings.xml` líneas 62-63; `res/layout/activity_preferencias.xml` línea 88.
- Android Developers, Auto Backup y reglas de extracción de datos: https://developer.android.com/guide/topics/data/autobackup · https://developer.android.com/about/versions/12/backup-restore ; CWE-200 Exposure of Sensitive Information to an Unauthorized Actor: https://cwe.mitre.org/data/definitions/200.html
