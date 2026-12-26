# Reto 38 — La agenda de las mascotas: Luciérnaga Recordatorios

**Resumen**

El APK `luciernaga-recordatorios-1.0.0.apk` (paquete `co.luciernaga.recordatorios`, versión 1.0.0, SHA-256 `79aa7e59833315ebc8a393399d3b2031933775e4729dc8d67e1992ba33ab41ad`) filtra el título y el detalle completos de los recordatorios privados en la notificación del sistema. `ContenidoAviso.de()` (líneas 21–29) construye el contenido con `recordatorio.getTitulo()` y `mascota + " · " + detalle` sin tener en cuenta `esPrivado()`, y `ConstructorAviso.construir()` (líneas 14–19) los pasa a `setContentTitle()`, `setContentText()` y `BigTextStyle.bigText()`, añadiendo solo el subtexto «Privado» y fijando `setVisibility(1)`, que es `Notification.VISIBILITY_PUBLIC` (mostrar la notificación entera en todas las pantallas de bloqueo y mientras se comparte pantalla). No existe `setPublicVersion()` ni ninguna notificación redactada con «Tienes un recordatorio privado». Esto contradice la regla del producto y los propios textos de la app (`nuevo_privado_ayuda`, `privacidad_privado`). El reto es solo de reporte y no hay flag. La evidencia es estática sobre el APK entregado y verificado contra `MANIFIESTO.sha256`.

**Pasos para reproducir**

1. Verificar la integridad del paquete:

```sh
$ sha256sum -c MANIFIESTO.sha256
GUIA-ANALISIS-ESTATICO.md: OK
LEEME.md: OK
luciernaga-recordatorios-1.0.0.apk: OK
$ sha256sum luciernaga-recordatorios-1.0.0.apk
79aa7e59833315ebc8a393399d3b2031933775e4729dc8d67e1992ba33ab41ad  luciernaga-recordatorios-1.0.0.apk
```

2. Descompilar el APK (se usó jadx 1.5.7; el APK no está ofuscado):

```sh
$ jadx -d luciernaga-jadx luciernaga-recordatorios-1.0.0.apk
```

3. Revisar `luciernaga-jadx/sources/co/luciernaga/recordatorios/aviso/ContenidoAviso.java`, método `de()`, líneas 21–29:

```java
public static ContenidoAviso de(Recordatorio recordatorio) {
    String texto;
    if (recordatorio.getDetalle().isEmpty()) {
        texto = recordatorio.getMascota();
    } else {
        texto = recordatorio.getMascota() + " · " + recordatorio.getDetalle();
    }
    return new ContenidoAviso(recordatorio.getId(), recordatorio.getTitulo(), texto, recordatorio.getHora(), recordatorio.esPrivado());
}
```

El campo `privado` se calcula, pero no se usa para redactar: el título y `mascota · detalle` se conservan íntegros para cualquier clasificación.

4. Revisar `luciernaga-jadx/sources/co/luciernaga/recordatorios/aviso/ConstructorAviso.java`, método `construir()`, líneas 14–19:

```java
public static Notification construir(Context contexto, ContenidoAviso aviso, PendingIntent abrir) {
    Notification.Builder constructor = nuevo(contexto).setSmallIcon(R.drawable.ic_aviso).setColor(contexto.getColor(R.color.medianoche)).setContentTitle(aviso.getTitulo()).setContentText(aviso.getTexto()).setStyle(new Notification.BigTextStyle().bigText(aviso.getTexto())).setCategory("reminder").setWhen(aviso.getHora()).setShowWhen(true).setContentIntent(abrir).setAutoCancel(true).setVisibility(1);
    if (aviso.esPrivado()) {
        constructor.setSubText(contexto.getString(R.string.aviso_etiqueta_privado));
    }
    return constructor.build();
}
```

Puntos clave:
- `.setContentTitle(aviso.getTitulo())` y `.setContentText(aviso.getTexto())` reciben el título y el detalle reales.
- `.setStyle(new Notification.BigTextStyle().bigText(aviso.getTexto()))` repite el contenido en la vista expandida.
- `.setVisibility(1)` fija `Notification.VISIBILITY_PUBLIC`.
- Para privados solo añade el subtexto `aviso_etiqueta_privado` = «Privado»; no redacta ni sustituye el contenido.
- No hay llamada a `setPublicVersion(...)`.

5. Verificar el punto de publicación en `luciernaga-jadx/sources/co/luciernaga/recordatorios/aviso/Avisos.java`, método `publicar()`, líneas 33–38:

```java
public static void publicar(Context contexto, Recordatorio recordatorio) {
    crearCanal(contexto);
    ContenidoAviso aviso = ContenidoAviso.de(recordatorio);
    Notification notificacion = ConstructorAviso.construir(contexto, aviso, abrirDetalle(contexto, aviso.getId()));
    ((NotificationManager) contexto.getSystemService(NotificationManager.class)).notify(numero(aviso.getId()), notificacion);
}
```

Además, `crearCanal()` (línea 28) crea el canal con importancia `3` = `NotificationManager.IMPORTANCE_DEFAULT`, por lo que la notificación es elegible para mostrarse en la pantalla de bloqueo.

6. Confirmar el significado del valor `1` en la documentación oficial de Android:
- `Notification.VISIBILITY_PUBLIC`: «Show this notification in its entirety on all lockscreens and while screen sharing»; valor `1`.
- `Notification.VISIBILITY_PRIVATE`: «Show this notification on all lockscreens, but conceal sensitive or private information on secure lockscreens»; valor `0`.
- `Notification.VISIBILITY_SECRET`: «Do not reveal any part of this notification on a secure lockscreen or while screen sharing»; valor `-1`.
- La documentación de `Notification.visibility` indica que el nivel por defecto es `VISIBILITY_PRIVATE` y que una notificación `VISIBILITY_PUBLIC` «can be read even in an "insecure" context (that is, above a secure lockscreen or while screen sharing with a remote viewer)». Para redactar existe `Notification.Builder.setPublicVersion(Notification)`.

7. Comprobar que no hay redacción en ninguna otra parte del APK:

```sh
$ grep -rnE "setVisibility|setPublicVersion|VISIBILITY_|setContentTitle|setContentText|BigTextStyle" luciernaga-jadx/sources
.../aviso/ConstructorAviso.java:15: ... .setContentTitle(aviso.getTitulo()).setContentText(aviso.getTexto()).setStyle(new Notification.BigTextStyle().bigText(aviso.getTexto())). ... .setVisibility(1);
.../aviso/ConstructorAviso.java:24: return new Notification.Builder(contexto, Avisos.CANAL);
.../aviso/ConstructorAviso.java:26: return new Notification.Builder(contexto).setPriority(0);
```

No aparece `setPublicVersion`, no aparecen `VISIBILITY_PRIVATE` ni `VISIBILITY_SECRET`, y `ConstructorAviso.java` es el único lugar que construye un `Notification.Builder`. En `res/values/strings.xml`, la cadena literal «Tienes un recordatorio privado» solo existe dentro de textos de ayuda (`nuevo_privado_ayuda`, línea 51, y `privacidad_privado`, línea 63); no existe un recurso de notificación genérica ni código que lo use. `aviso_etiqueta_privado` (línea 74) solo contiene «Privado».

8. Contrastar con la regla del producto y con el código de la propia app:
- `res/values/strings.xml` línea 51 (`nuevo_privado_ayuda`): «Con el celular bloqueado, el aviso solo dirá «Tienes un recordatorio privado». El título y el detalle se ven al desbloquear y abrir Luciérnaga.»
- `res/values/strings.xml` línea 63 (`privacidad_privado`): «Recordatorios privados: el aviso solo dice «Tienes un recordatorio privado». El título y el detalle se ven después de desbloquear el celular.»
- Control negativo dentro de la app: `DetalleActivity.java` sí aplica la compuerta de privacidad en la interfaz. En `onCreate()` líneas 44–46 añade `FLAG_SECURE` (`8192`) para privados; en `mostrar()` líneas 109–121 calcula `boolean visible = !this.recordatorio.esPrivado() || this.revelado;` y solo con `visible` muestra título y detalle; `pedirDesbloqueo()` líneas 124–139 usa `KeyguardManager.createConfirmDeviceCredentialIntent()`. La lista (`RecordatoriosAdapter.java` líneas 55–60) muestra «Recordatorio privado» en lugar del título. El fallo está aislado en la construcción de la notificación, no en la pantalla de detalle.
- Control negativo de permisos/superficie: `AndroidManifest.xml` solo declara `android.permission.POST_NOTIFICATIONS`; no hay `INTERNET`, `allowBackup="false"`, y `AvisoReceiver` y las actividades salvo el launcher son `exported="false"`. `Avisos.java` usa `BANDERAS = 201326592` = `FLAG_UPDATE_CURRENT` (`0x08000000`) | `FLAG_IMMUTABLE` (`0x04000000`). Esto acota el hallazgo a revelación local en pantalla de bloqueo/compartición de pantalla, no a exfiltración remota por red.
- Dato de ejemplo: `assets/ejemplos/recordatorios.tsv` incluye el recordatorio privado `Medicamento de Canela` con detalle `Media tableta de fenobarbital con el desayuno, para las convulsiones. Rocío está de viaje hasta el domingo y el apartamento 302 queda solo: la llave la tiene la portería.` Con el fallo, la notificación en pantalla bloqueada mostraría el título y todo ese detalle.
- Observación de alcance: en `DetalleActivity.mostrar()` líneas 114–115 y en la lista (`RecordatoriosAdapter` línea 66) se muestran mascota y hora aun antes del desbloqueo. No se reporta como hallazgo principal porque la regla citada protege expresamente título y descripción; se deja constancia para que el producto decida si esos metadatos también deben ocultarse.

**Impacto**

Cualquier persona que vea el celular bloqueado (o que vea la pantalla al compartirla o proyectarla, según la definición de `VISIBILITY_PUBLIC`) puede leer el título y el detalle completo de cada recordatorio privado sin desbloquear el dispositivo ni abrir la app. En los datos de ejemplo esto expone información sensible de salud de una mascota (tratamiento con fenobarbital para convulsiones) y datos de seguridad del hogar (que el apartamento 302 queda solo hasta el domingo y dónde está la llave). El aviso incumple la promesa central de privacidad de Luciérnaga y la propia advertencia que la app muestra al usuario (`privacidad_privado`), y puede facilitar robos, acceso a información médica o vulneración de la confianza de los vecinos en unidades residenciales. El impacto está acotado al dispositivo local y a contextos de observación física o de pantalla compartida: la app no usa servidor ni declara permiso de Internet, no hay cuentas y no se observa exfiltración remota ni escalada de privilegios; afecta a los recordatorios privados almacenados en el teléfono (hasta 50 según `Agenda`/`Validacion`), no a otros usuarios ni a la plataforma del CTF.

**Remediación sugerida**

1. Redactar en el origen para recordatorios privados. Añadir un recurso, p. ej. `aviso_privado_generico` = «Tienes un recordatorio privado», y una rama en `ContenidoAviso`/`ConstructorAviso` que, cuando `esPrivado()` sea verdadero, use solo ese texto genérico en `setContentTitle()` y `setContentText()` y no llame a `BigTextStyle.bigText()` con título, mascota ni detalle. Los recordatorios generales conservan el comportamiento actual.
2. Corregir la visibilidad. Eliminar `setVisibility(1)` (`VISIBILITY_PUBLIC`) para privados. Como mínimo, construir la notificación completa con `setVisibility(Notification.VISIBILITY_PRIVATE)` (0) y adjuntar `.setPublicVersion(redactedNotification)` donde `redactedNotification` tenga solo el texto genérico y ningún dato privado, para que en pantalla de bloqueo o contexto inseguro se muestre la versión redactada. Alternativamente, si el producto quiere ocultarla también en pantalla bloqueada, usar `VISIBILITY_SECRET` (-1). Si se prefiere la opción más estricta y comprobable, publicar siempre la notificación redactada y dejar el detalle completo solo dentro de la app tras la confirmación de bloqueo.
3. No usar `setSubText("Privado")` como si fuera una redacción ni confiar en la importancia del canal o en `setLockscreenVisibility` (en Android 14 el canal no impone un override por defecto y la visibilidad efectiva es la de la notificación; además, según la documentación, `setLockscreenVisibility` solo la modifica el sistema/ranker).
4. Pruebas de regresión comprobables:
   - Prueba unitaria o instrumentada sobre `ConstructorAviso.construir()` con un `ContenidoAviso` privado: afirmar `notification.visibility == Notification.VISIBILITY_PRIVATE` (o `SECRET`), que `notification.publicVersion != null`, que en `publicVersion.extras` `EXTRA_TITLE` y `EXTRA_TEXT` valgan «Tienes un recordatorio privado», y que ningún extra (`EXTRA_TITLE`, `EXTRA_TEXT`, `EXTRA_BIG_TEXT`, `EXTRA_SUB_TEXT`) contenga el título, la mascota ni el detalle de prueba.
   - Prueba equivalente para un `ContenidoAviso` general: afirmar que se conservan título y texto completos.
   - Prueba estática en CI: fallar si el código llama a `setVisibility(Notification.VISIBILITY_PUBLIC)` en la rama privada o si pasa `getTitulo()`/`getDetalle()` a un campo visible de la notificación privada; verificar que el recurso genérico se usa.
   - Prueba manual en emulador aislado con bloqueo seguro: cargar los ejemplos o crear un recordatorio privado, bloquear el equipo y comprobar que el aviso muestra solo «Tienes un recordatorio privado»; desbloquear y abrir Luciérnaga para ver el detalle tras la confirmación; comprobar que un recordatorio general sigue mostrando título y detalle; comprobar también en pantalla compartida que no se filtra contenido privado.
5. Mantener las defensas existentes (`FLAG_SECURE` en `DetalleActivity` y la confirmación con `KeyguardManager`) y decidir explícitamente si mascota y hora deben ocultarse antes del desbloqueo.

**Referencias**

- Android API — `Notification` (constantes `VISIBILITY_PUBLIC=1`, `VISIBILITY_PRIVATE=0`, `VISIBILITY_SECRET=-1`, comportamiento por defecto y `publicVersion`): https://developer.android.com/reference/android/app/Notification
- Android API — `Notification.Builder#setVisibility(int)`: https://developer.android.com/reference/android/app/Notification.Builder#setVisibility(int)
- Android API — `Notification.Builder#setPublicVersion(Notification)`: https://developer.android.com/reference/android/app/Notification.Builder#setPublicVersion(android.app.Notification)
- Android API — `NotificationChannel` (importancia y visibilidad en pantalla de bloqueo): https://developer.android.com/reference/android/app/NotificationChannel
- CWE-359: Exposure of Private Personal Information to an Unauthorized Actor: https://cwe.mitre.org/data/definitions/359.html
- Evidencia del APK: `luciernaga-recordatorios-1.0.0.apk` (SHA-256 `79aa7e59833315ebc8a393399d3b2031933775e4729dc8d67e1992ba33ab41ad`), `AndroidManifest.xml`, `classes.dex` (clases `co.luciernaga.recordatorios.aviso.*` y `ui.DetalleActivity`), `res/values/strings.xml`, `assets/ejemplos/recordatorios.tsv`.
