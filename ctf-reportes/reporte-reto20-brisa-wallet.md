# Brisa Wallet 1.0.0 — Acceso a recibos de otro perfil por la consulta de referencia (IDOR local)

## Resumen

La consulta "verificar recibo por número de referencia" del panel no comprueba el perfil activo de la sesión. Cualquier perfil autenticado puede escribir la referencia de un recibo de **otro** perfil del mismo teléfono y la app le muestra el recibo completo del otro titular —incluido su nombre, su documento de identidad, el concepto, el monto y la nota—. El listado del panel sí filtra por perfil, pero la consulta por referencia no, de modo que la misma app contradice su propia promesa de privacidad ("cada perfil ve únicamente sus propios recibos", `AcercaDeActivity`). Es un control de acceso roto (IDOR) local, offline, dentro del dispositivo compartido.

## Pasos para reproducir

1. Abrir Brisa Wallet 1.0.0 e iniciar sesión con el perfil propio: usuario `ana.restrepo`, clave `4021` (`IngresoActivity`).
2. En el panel, el listado de movimientos muestra **solo** los 6 recibos de Ana (correcto).
3. En el campo "verificar por referencia", escribir la referencia de un recibo de Camilo, que circula de forma normal (la nota del comercio en la bandeja del teléfono la deja a la vista): `BW-9F4T-7C21`.
4. Pulsar "Verificar". La app muestra el recibo completo de Camilo, pese a estar en la sesión de Ana:

   ```
   Recibo BW-9F4T-7C21
   Titular: Camilo Andrés Duarte Rojas  ·  C.C. 1.014.883.902
   Fecha: 2026-12-01
   Comercio: Clínica del Norte · Consulta externa
   Concepto: Pago de tratamiento
   Monto: $ 1.284.000 COP
   Estado: Aprobado
   Nota: Cuota 3 de 6 del plan de ortodoncia
   ```

5. Contraste: cualquier referencia inexistente (p. ej. `BW-0000-0000`) responde "No encontramos un recibo con esa referencia", lo que confirma que la búsqueda recorre todo el repositorio y devuelve el recibo sin filtrar por perfil.

Verificable en estático sin instalar la app: `jadx -d salida --no-res brisa-wallet-1.0.0.apk`.

## Archivo y línea / componente

**Causa del defecto — `co.brisawallet.app.RecibosLocal.porReferencia(String)`** (`RecibosLocal.java`, líneas 90–99 en el Java descompilado con jadx 1.5.6):

```java
public Recibo porReferencia(String str) {
    Iterator<String> it = leerLineas().iterator();
    while (it.hasNext()) {
        Recibo reciboDesdeLinea = desdeLinea(it.next());
        if (reciboDesdeLinea != null
                && reciboDesdeLinea.getReferencia().equalsIgnoreCase(str)) {  // solo compara la referencia
            return reciboDesdeLinea;                                          // devuelve el recibo de CUALQUIER perfil
        }
    }
    return null;
}
```

Compárese con el método correcto del mismo repositorio, el que usa el listado del panel — **`RecibosLocal.delPerfil(String)`** (líneas 78–88), que sí filtra por el perfil activo:

```java
if (reciboDesdeLinea != null && reciboDesdeLinea.getPerfilId().equals(str)) {  // filtra por perfil
    arrayList.add(reciboDesdeLinea);
}
```

`porReferencia` compara únicamente la referencia (`getReferencia`) y **nunca** compara `getPerfilId()` contra el perfil de la sesión. Ahí falta la comprobación de autorización.

**Camino que lo alcanza — `co.brisawallet.app.PanelActivity.verificarRecibo()`** (`PanelActivity.java`, líneas 50–64):

```java
String strTrim = this.referencia.getText().toString().trim();   // dato que entra: lo teclea el usuario
...
Recibo reciboPorReferencia = this.recibos.porReferencia(strTrim); // línea 57: llamada sin pasar el perfil
...
textView.setText("Recibo " + reciboPorReferencia.getReferencia()
    + "\nTitular: " + Perfiles.nombreDe(reciboPorReferencia.getPerfilId())
    + "  ·  " + Perfiles.documentoDe(reciboPorReferencia.getPerfilId())  // expone nombre y cédula del otro perfil
    + ... + reciboPorReferencia.getNota());                              // y concepto, monto, nota
```

`this.perfil` (el perfil activo, leído en `onCreate` con `Sesion.perfilActual`, línea 71) sí está disponible en la actividad y se usa para el listado (`mostrarMovimientos` → `delPerfil`, líneas 27–28), pero **no** se pasa ni se comprueba en el camino de la referencia.

## Flujo vulnerable

- **Entra:** la cadena de referencia que el usuario teclea en el panel (`PanelActivity.referencia`, `EditText`).
- **Pasa por:** `PanelActivity.verificarRecibo()` (línea 57) → `RecibosLocal.porReferencia(str)` (línea 90) → `leerLineas()` lee todo el archivo local `recibos.bd` (sembrado desde `assets/datos/recibos-semilla.txt`) → `desdeLinea()` arma cada `Recibo` → se compara solo `getReferencia()`.
- **Dónde deja de comprobar:** en `porReferencia`, al decidir si devuelve el recibo. El único predicado es la igualdad de la referencia; falta el predicado de pertenencia `recibo.getPerfilId().equals(perfilActivo)`. Como ese filtro no existe, el recibo de otro perfil sale por `verificarRecibo()` y se pinta completo en pantalla, incluidos nombre y documento del otro titular vía `Perfiles.nombreDe`/`Perfiles.documentoDe`.

## Condiciones de aprovechamiento

- **Hace falta tener:** una sesión abierta en un perfil válido en ese mismo teléfono (p. ej. Ana con `ana.restrepo` / `4021`). No se necesita la clave del otro perfil.
- **Hace falta conocer:** la referencia del recibo objetivo. Es un dato que circula en la vida real —el comercio la pide y el cliente la comparte—; en el escenario la referencia de Camilo `BW-9F4T-7C21` quedó anotada en la bandeja de notificaciones del propio teléfono.
- **Qué limita el efecto:** es **local al dispositivo** y **offline**. No hay servidor, red ni base de datos remota; solo se exponen recibos que ya están en ese teléfono compartido (los de los perfiles sembrados localmente). La fuga alcanza un recibo por referencia conocida; no permite listar a ciegas los recibos del otro perfil, pero sí recuperar cualquiera cuya referencia se conozca o se vea.

## Impacto

Local al dispositivo compartido. Un titular (Ana) recupera, desde su propia sesión, el recibo completo de otro titular (Camilo) del mismo teléfono: referencia `BW-9F4T-7C21`, con **nombre completo, documento de identidad (C.C. 1.014.883.902), comercio (Clínica del Norte), concepto, monto ($ 1.284.000 COP) y nota ("Cuota 3 de 6 del plan de ortodoncia")**. Son datos personales y financieros sensibles (incluye información de salud: un plan de ortodoncia) de un tercero que usa el mismo dispositivo. La app rompe así su propia garantía de aislamiento entre perfiles. No afecta a servidores ni a "todos los usuarios": el alcance son los perfiles presentes en ese teléfono.

## Remediación sugerida

Aplicar la misma comprobación de perfil que ya usa el listado. En `RecibosLocal.porReferencia`, recibir el perfil activo y exigir que el recibo pertenezca a él antes de devolverlo:

```java
public Recibo porReferencia(String perfilActivo, String str) {
    for (String linea : leerLineas()) {
        Recibo r = desdeLinea(linea);
        if (r != null
                && r.getPerfilId().equals(perfilActivo)          // autorización por perfil
                && r.getReferencia().equalsIgnoreCase(str)) {
            return r;
        }
    }
    return null;
}
```

Y en `PanelActivity.verificarRecibo()` pasar `this.perfil`: `this.recibos.porReferencia(this.perfil, strTrim);`. Así, una referencia de otro perfil responde "no encontrado", igual que una inexistente, y los dos caminos (listado y consulta) comprueban lo mismo. Como defensa en profundidad, no mostrar el documento de identidad del titular en el resultado de una verificación.

## Referencias (opcional)

- OWASP Mobile Top 10 — M1: Improper Credential Usage / M8: Security Misconfiguration; en general, Broken Access Control a nivel de componente.
- CWE-639: Authorization Bypass Through User-Controlled Key (IDOR).
- CWE-284: Improper Access Control.
