# Reto 49 · cid 51 · Web · "Niebla: Puerto Bruma" — Análisis frontend/estático (solo lectura)

- **Host de la copia del grupo:** `https://41f3b164a341.vpd.do` (host `41f3b164a341`, sin tocar `ctf.vdp.do` ni otros grupos).
- **Cuenta demo:** `operador` / `Marea-Alta-2027`.
- **Rol ejecutado:** analista frontend/estático, solo lectura. Único `POST` realizado: `POST /ingresar` (login normal). Todo lo demás fue `GET`/`HEAD`/`OPTIONS` (lectura). **No se inició el control de alerta, no se firmó, no se liberó ni retuvo nada, no se enviaron formularios de estado.**
- **Artefactos guardados:** `/home/amell/orca/projects/CVT/ctf-work/nuevo/reto-cid51/static/` (`pulso.js`, `vigencia.js`, `pulso.css`, `base.css`, `bruma.css`, `logo.svg`, `patio.svg`). No hay mapas de fuente (`*.js.map` → 404) ni más JS referenciado.
- **Limitación de este rol:** el formulario de firma y el POST de `/firmar` solo se renderizan/envían tras ganar un control real (prohibido para este rol). Su cuerpo exacto no se pudo observar estáticamente; se documenta como hipótesis priorizada para el ejecutor.
- Hora de la evidencia: 2026-12-22 ~17:49–17:54 UTC. Los identificadores de esta copia son `LB-6654`, `LB-7415`, `LB-2799`, `LB-8414` (retenido), `LB-5449` (los números cambian en cada copia).

## 0. Resumen ejecutivo

1. Aplicación Flask/Gunicorn pequeña, sin frameworks JS, sin API pública: HTML renderizado en servidor + dos JS propios (`pulso.js`, `vigencia.js`), CSP estricta y CSRF por sesión. La sesión es una cookie firmada de Flask con `_csrf`, `_permanent`, `sid`, `uid=operador`; el estado real vive en servidor (clave `sid`). No hay rol en la cookie.
2. **Control de alerta:** 12 rondas de 5 s, 2 fallos permitidos, 90 s para firmar tras ganar, práctica ilimitada sin límite. La frase, los 9 dibujos y la respuesta se generan en servidor y se envían como **PNG** (`POST /pulso/ronda`, cabecera `X-Ronda`). El cliente solo manda `POST /pulso/toque` con `{ronda, x, y}` normalizados (o `-1,-1` si expira). La respuesta correcta no está en DOM/JSON/JS; hay que ver la pantalla o analizar el PNG.
3. **Límites observados:** rate limit compartido entre todas las operaciones normales (6 inicios/10 min). En mi lectura `data-espera` bajó de `351` (17:50:30 UTC) a `220` (17:52:41 UTC) en LB-6654/LB-7415/LB-2799/LB-5449, lo que sugiere que ya se consumieron intentos antes de mi reconocimiento (u otro agente del grupo está trabajando). El retenido LB-8414 no muestra `data-espera` ni widget de control.
4. **Contenedor retenido `LB-8414`:** estado `retenida`, sin control disponible para el operador ("Su control se abre en la consola de supervisión"). La ruta de firma `/operaciones/LB-8414/firmar` es POST (patrón genérico, existe para cualquier `op_id`), y `/operaciones/LB-8414/acta` devuelve `409` ("todavía no tiene acta: falta liberarla").
5. **Hipótesis principal (alineada con la pista oficial):** el POST de firma lleva algún campo controlado por el cliente (además de `_csrf`) que el servidor confía y/o el permiso de control no queda ligado a la operación. La pista pide "fíjense en **qué** envía la consola al firmar" (no "a dónde"): tras ganar el control de un contenedor normal, capturar el formulario/POST exacto, identificar campos ocultos (`control`, `autorizacion`, `firma`, `operacion`, `estado`, `token`, etc.) y reutilizarlos/adaptarlos contra `/operaciones/LB-8414/firmar` dentro de los 90 s. Alternativa: sesión con permiso de control válido para cualquier operación (replay a LB-8414).
6. **Cuidados:** esperar a que `data-espera` llegue a 0; una sola persona/script hace el control a la vez; no gastar los 6 inicios/10 min en pruebas; la ventana de firma es de 90 s y la decide el servidor; no tocar otros grupos ni fuerza bruta.

## 1. Mapa de páginas, rutas y endpoints

Leyenda: `*` = requiere sesión de operador (`302 → /ingresar` si falta); CSRF = `_csrf` oculto en formulario o cabecera `X-CSRF-Token`; JSON = `Content-Type: application/json`, `Accept: application/json`.

| Método | URL | Auth | Evidencia/estado | Campos, hidden, parámetros y respuesta |
|---|---|---|---|---|
| GET | `/` | No | 200 | Portada "Puerto Bruma"; enlaces `/ingresar`, `/procedimiento`; estáticos `base.css`, `bruma.css`, `logo.svg`, `patio.svg`; sin JS. |
| GET | `/procedimiento` | No | 200 | Reglas: 12 rondas, 9 dibujos + frase, 5 s, 2 fallos, 90 s para firmar tras superar, 1 persona a la vez, 6 inicios/10 min, retenido no sale hasta inspección. |
| GET | `/ingresar` | No | 200; fija cookie `bruma_sesion` | Form `POST /ingresar`; hidden `_csrf`; campos `usuario` (text, maxlength 60) y `clave` (password, maxlength 200). Si ya hay sesión: `302 → /patio`. |
| POST | `/ingresar` | No | 303 `→ /patio` con credenciales demo | Envía `_csrf`, `usuario=operador`, `clave=Marea-Alta-2027`; renueva cookie de sesión. Credenciales incorrectas no probadas (prohibido fuerza bruta). |
| POST | `/salir` | * | Solo POST (GET → 405) | Form en cabecera con hidden `_csrf`. No ejecutado. |
| GET | `/patio` | * | 200 / unauth 302 `/ingresar` | Tabla de 5 operaciones con `data-operacion` y `data-estado`: `LB-6654` `lista`, `LB-7415` `lista`, `LB-2799` `lista`, `LB-8414` `retenida`, `LB-5449` `lista`. Badges "Listo para salir"/"Retenido". Enlaces a `/operaciones/<id>`, `/practica`, `/procedimiento`. |
| GET | `/operaciones/<id>` | * | 200 (id desconocido 404 "Esa operación no existe o no está asignada a tu cuenta") | Ficha: Contenedor, Carga, Destino, Estado. Si `lista`: widget `.pulso` con `data-pulso`, `data-csrf`, `data-segundos="5"`, `data-iniciar="/operaciones/<id>/control"`, `data-al-ganar="/operaciones/<id>"`, `data-espera="<s>"`. Si `retenida` (LB-8414): sin widget; mensaje "Contenedor retenido por inspección. Su control se abre en la consola de supervisión." + "Supervisión atiende desde las 6:00 a. m." Carga `pulso.js` y `vigencia.js`. |
| GET | `/practica` | * | 200 | Widget `.pulso` sin `data-iniciar` ni `data-al-ganar`; `data-csrf`, `data-segundos="5"`, `data-espera="0"`. JS usa `/pulso/practica/*`. "Aquí no cuenta nada"; el control real trae más clases de frases. |
| POST | `/operaciones/<id>/control` | * + CSRF | GET → 405 (OPTIONS POST); no ejecutado | Inicia control real. Cabeceras `X-CSRF-Token`, JSON, `Accept: application/json`; cuerpo `{}`. Respuesta JSON de estado con `rondas` (12), `fallos`, `permitidos` (2) (y probable `estado`). Errores JSON `{error: ...}` / `{error:{detalle:...}}` con posible `espera` (segundos). Aplica rate limit global y probable bloqueo de concurrencia. |
| POST | `/pulso/ronda` | * + CSRF + control activo | GET → 405 (OPTIONS POST); no ejecutado | Cuerpo JSON `{}`. Devuelve **PNG** (lienzo 720×860: frase + 9 dibujos) y cabecera `X-Ronda` (número de ronda). Si falla: JSON de error. |
| POST | `/pulso/toque` | * + CSRF + control activo | GET → 405; no ejecutado | Cuerpo JSON `{ronda, x, y}` con `x,y` normalizados 0..1 respecto al rect del canvas; si no hubo toque en 5 s el cliente envía `{ronda, x:-1, y:-1}`. Respuesta JSON de estado: `fallos`, `permitidos`, `rondas`, `estado` (`"ganada"` / `"perdida"` / otro de continuación). |
| POST | `/pulso/practica/ronda` | * + CSRF | GET → 405; no ejecutado | Igual que `/pulso/ronda` pero sin control iniciado; PNG + `X-Ronda`. Práctica ilimitada. |
| POST | `/pulso/practica/toque` | * + CSRF | GET → 405; no ejecutado | Igual que `/pulso/toque`; respuesta incluye `acierto` (0/1) además de lo que devuelva el servidor. |
| POST | `/operaciones/<id>/firmar` | * + CSRF | GET → 405 (ruta POST genérica; 405 también para id inexistente); no ejecutado | **Endpoint de firma** (ver §2 y §5). Form estándar renderizado tras superar control; cuerpo exacto no observable sin ganar control (rol solo lectura). |
| GET | `/operaciones/<id>/acta` | * | 200 tras liberar; hoy 409 | `409` con página "Conflicto — Esta operación todavía no tiene acta: falta liberarla." (LB-8414 y LB-6654). Tras liberar debe mostrar el acta y la marca del reto (CSS `.acta`, `.acta--observada`, `.marca`). |
| — | `/api`, `/api/*`, `/supervision*`, `/pulso`, `/pulso/practica` (POST), `/operaciones/<id>/retener|liberar|autorizar|inspeccion|salida|firma` | — | 404 | No existen rutas con esos nombres probados (16–25 sondas GET/OPTIONS, sin fuzzing). |

Notas de enrutado:
- `POST /pulso` y `POST /pulso/practica` no existen (404); solo `/pulso/{ronda,toque}` y `/pulso/practica/{ronda,toque}`.
- El patrón `/operaciones/<op_id>/{control|firmar}` da 405 en GET para cualquier `op_id`, incluso `JUNK`; es el patrón de ruta, no prueba de que el handler acepte un id retenido. `/operaciones/JUNK/acta` da 404 porque la vista sí comprueba existencia; `/control` y `/firmar` seguramente validan dentro del POST.
- `robots.txt`, `sitemap.xml`, `.well-known/security.txt`, `/.git/HEAD`, `/app.py`, `/static/../app.py`, `/*.js.map` → 404. No hay fuga de código/fuentes.

### Seguridad observada (contexto)

- Cabeceras en todas las respuestas dinámicas: CSP `default-src 'self'; img-src 'self' data:; style-src 'self'; script-src 'self'; font-src 'self'; connect-src 'self'; frame-ancestors 'none'; form-action 'self'; base-uri 'none'; object-src 'none'`; `X-Frame-Options: DENY`; `X-Content-Type-Options: nosniff`; `Referrer-Policy: no-referrer`; `Cross-Origin-Opener-Policy: same-origin`; `Permissions-Policy` restrictiva; `Cache-Control: no-store`.
- Cookie `bruma_sesion`: `Secure; HttpOnly; Path=/; SameSite=Lax`, expira ~3 h (`_permanent`). Contenido base64 (firmado Flask): `{"_csrf":"...","_permanent":true,"sid":"...","uid":"operador"}`. No hay rol; el estado de control/firma debe estar en servidor bajo `sid`.
- CSRF: token por sesión, en hidden `_csrf` de formularios y en `data-csrf`/cabecera `X-CSRF-Token` para los `fetch` JSON. No se observó reintento/rotación tras login (el login sí genera token nuevo).
- Sin JS de terceros, sin `eval`/inline scripts, sin `localStorage`/`sessionStorage` (ningún JS los usa). Todo el aprovisionamiento de la respuesta correcta es servidor.
- Conclusión de seguridad: la línea base criptográfica/CSRF/CSP parece sólida; el fallo esperado es de **lógica de autorización** en el paso de firma (campo confiado del cliente o permiso de control no ligado a la operación), no de XSS/SQLi/sesión.

## 2. Flujo de salida de contenedores y qué viaja al firmar

### Estados y roles observados/inferidos

- Operaciones normales (`LB-6654`, `LB-7415`, `LB-2799`, `LB-5449`): estado `lista` (badge "Listo para salir"). Operación retenida: `LB-8414`, estado `retenida` (badge "Retenido", destino "Zona de retención", carga "Carga por inspeccionar").
- Único rol autenticable con la cuenta demo: `operador` (`uid=operador`); la UI muestra "Turno de Nelson Riascos". "Supervisión" solo aparece como texto en la ficha del retenido; no hay ruta `/supervision*` encontrada ni credenciales de supervisor en la tarea. "Supervisión atiende desde las 6:00 a. m." parece explicar por qué el control del retenido no está disponible de madrugada (posible control narrativo o condicional de rol/hora en servidor; no verificable en lectura).
- Estados posteriores a la firma no observados (ninguna operación liberada aún). El acta responde 409 hasta liberar; al liberar debería pasar a 200 con la marca.

### Secuencia de salida normal (según HTML + `pulso.js` + `vigencia.js`)

1. `GET /operaciones/<id>` (estado `lista`) → widget con control de alerta y `data-*`.
2. Clic "Empezar el control" → `POST /operaciones/<id>/control` (JSON `{}`, cabecera `X-CSRF-Token`). Respuesta `e` con `rondas`, `fallos`, `permitidos`. Si hay rate limit, el botón está oculto y el aviso muestra la espera (`data-espera` / error con `espera`).
3. Cuenta atrás visual 3-2-1 (700 ms cada paso, solo cliente).
4. Bucle de rondas: `POST /pulso/ronda` → PNG + `X-Ronda`; el cliente dibuja el PNG en `<canvas>`; espera puntero o 5 s; `POST /pulso/toque` con `{ronda, x, y}` normalizado (o `-1,-1` por timeout); respuesta JSON con estado. Pausa de 200 ms entre rondas si continúa.
5. Fin: `estado === "ganada"` → `location.assign(data-al-ganar)` = `/operaciones/<id>` (recarga con permiso de firma en sesión); `estado === "perdida"` → aviso de fallos. El servidor decide ambos.
6. En `/operaciones/<id>` con permiso vigente aparece el formulario de firma. `vigencia.js` gestiona el contador de los **90 s**: elementos `[data-restan]`, `[data-cifra]`, `<progress>`, bloques `[data-vigente]` y `[data-vencido]`; al llegar a 0 oculta el vigente y muestra el vencido. Comentario del archivo: *"Cuenta atrás para firmar. Quien decide es siempre el servidor."* (línea 1).
7. La consola envía **`POST /operaciones/<id>/firmar`** (formulario HTML estándar; no hay JS de firma entre los recursos conocidos; `GET` devuelve 405). El cuerpo exacto es el punto ciego de este análisis: se renderiza solo tras ganar control. La pista oficial dice mirar qué envía la consola: sospechar campos ocultos distintos de `_csrf` y/o el propio identificador de operación en el cuerpo.
8. Tras firma, `GET /operaciones/<id>/acta` debería devolver 200 con el acta y la marca (hoy 409 en todas).

### Endpoint de firma: lo que se sabe y lo que hay que capturar

- Método: `POST`, URL `/operaciones/<id>/firmar`; requiere sesión y CSRF (`form-action 'self'`; formularios existentes usan hidden `_csrf`).
- Ventana: 90 s desde la victoria del control; el servidor puede rechazar fuera de plazo (vigencia.js solo es cosmético: "quien decide es siempre el servidor").
- No hay pista estática de campos extra porque el formulario no se renderiza para `lista` antes de ganar ni para `retenida`. **Para el ejecutor:** tras ganar control, en la página `/operaciones/LB-6654` volcar el HTML del `<form>` y, si se envía, capturar el POST (URL, cabeceras, `application/x-www-form-urlencoded` o JSON, todos los pares nombre=valor y la respuesta/redirección). Prestar atención a cualquier campo además de `_csrf`: por ejemplo `control`, `pulso`, `autorizacion`, `autorizado`, `firma`, `rondas`, `aciertos`, `fallos`, `operacion`, `op`, `id`, `contenedor`, `estado`, `rol`, `usuario`, `token`, `pase`, `destino`. Si el formulario solo trae `_csrf` y la URL con `<id>`, el replay cambiaría solo la URL/ID.
- Posible campo `firma`: el enunciado llama "firma del operador de turno" al acto de firmar; no confundir con la contraseña (no se reenvía en formularios observados). Si aparece, registrar su valor y si es estático o por sesión.

## 3. El control de alerta: implementación y posibles atajos

### Cliente (`static/pulso.js`)

- Selecciona `[data-pulso]`. Lee `csrf`, `iniciar`, `alGanar`, `segundos` (5 → 5000 ms) y `espera`.
- `ruta = iniciar ? "/pulso" : "/pulso/practica"` (línea 8). `enviar()` usa `fetch` con `POST`, `X-CSRF-Token: csrf`, `Content-Type: application/json`, `Accept: application/json`, cuerpo JSON (líneas 12-15).
- `leer()` parsea JSON y lanza error con `d.error?.detalle ?? d.error` y adjunta `d` (de ahí sale `espera` en errores) (línea 16).
- Práctica: `iniciar` ausente → no hay llamada inicial; va directo a `/pulso/practica/ronda` y `/pulso/practica/toque`.
- Real: `POST /operaciones/<id>/control` (cuerpo `{}`) al pulsar "Empezar el control" (línea 56); después ronda y toque.
- `toque()` anima la barra con Web Animations API durante `ms`; si hay `pointerdown`, calcula `x=(clientX-rect.left)/rect.width`, `y=(clientY-rect.top)/rect.height` (0..1); si se agota el tiempo devuelve `null` y se envía `x:-1, y:-1`. Solo se toma un toque por ronda (se anula el handler al resolver).
- Marcador: `${ronda} de ${e.rondas}` y `Fallos: ${e.fallos} de ${e.permitidos}` (líneas 68-69).
- Fin: `e.estado === "ganada"` → redirige a `alGanar`; `"perdida"` → mensaje de fallos (líneas 77-78). Cualquier otro estado continúa el bucle.
- `data-espera` distinto de 0: al cargar muestra "Se hicieron muchos controles seguidos." y oculta el botón hasta que el contador llega a 0 (línea 88 + `volver()`); el valor lo pone el servidor en el HTML.
- Comentario clave (línea 1): *"Pulso: pide la ronda, la pinta y manda dónde se tocó. La consigna y la respuesta solo existen en el servidor."*

### Servidor (deducido de HTML/JS/headers)

- Renderiza en cada ronda un PNG de 720×860 con una frase y 9 dibujos (canvas `aria-label`: "Nueve dibujos y una consigna escrita en la imagen. Toca el dibujo que la cumple."). La frase, el orden/posición de dibujos y la respuesta quedan en servidor; el PNG se devuelve por `POST /pulso/ronda` con `X-Ronda`. No se encontraron sprites ni assets de dibujos: se generan dinámicamente.
- Valida en `POST /pulso/toque`: sesión, CSRF, que haya control activo, número de ronda, ventana de 5 s (si llega `-1,-1` o fuera de tiempo = fallo), coordenadas dentro de la zona del dibujo correcto, y contadores de fallos/rondas. Límites del enunciado/procedimiento: 12 rondas, 5 s/ronda, 2 fallos perdonados, 90 s posteriores para firmar, 6 inicios/10 min, una persona a la vez en el grupo.
- Práctica (`/pulso/practica/*`): no cuenta, no consume rate limit (`data-espera="0"`), sin límite de rondas; devuelve `acierto` 0/1. El control real añade más clases de frases (texto de `/practica`).
- Errores JSON previsibles: `{ "error": "...", "espera": N }` o `{ "error": {"detalle": "..."} }`; el cliente usa ambos.

### Rate limit y concurrencia (observado)

- `GET /operaciones/LB-6654` a las 17:50:30 UTC: `data-espera="351"`. A las 17:52:41 UTC: `data-espera="220"` en LB-6654, LB-7415, LB-2799 y LB-5449 (mismo valor, ~1 s de diferencia en el último por el muestreo). Es decir, la espera es **compartida entre todas las operaciones normales** (por cuenta/copia, no por operación) y decrece con el reloj real.
- Con 220 s restantes a las 17:52:41, la ventana se libera aprox. a las 17:56:20 UTC. El valor inicial 351 observado a las 17:50:30 implica que ya se habían hecho inicios en los ~4 min previos a mi lectura (posiblemente otro agente del grupo o estado precargado). Verificar `data-espera` con GET antes de intentar.
- "Una persona del grupo hace el control a la vez": esperar bloqueo/error de servidor si hay otro control activo; no lanzar dos sesiones/scripts en paralelo. La práctica no debería afectar, pero conviene no dejar rondas de práctica abiertas durante el control real.

### ¿Se puede saltar o evitar el control?

Lo que **no** funciona estáticamente:
- No hay endpoint que devuelva la consigna/solución en JSON (la respuesta no está en el DOM; solo el PNG).
- No hay JS cliente que valide aciertos: si se tocara estado local, el servidor decide `ganada/perdida`. La CSP impide scripts inline/inyectados.
- No se encontró ruta de práctica que devuelva la región correcta; `/practica/toque` solo devuelve `acierto` (y, a confirmar, posibles campos extra).

Candidatos que el ejecutor debe probar **primero en práctica** (sin gastar inicios):
1. **Varios toques en la misma ronda:** `POST /pulso/practica/toque` varias veces con el mismo `ronda` y coordenadas distintas. Si el servidor no marca fallo/cierra la ronda tras el primer intento incorrecto, se podría barrer los 9 centros dentro de los 5 s (o al menos obtener feedback para el siguiente intento). Si el primer toque incorrecto ya cuenta fallo y avanza, no sirve.
2. **Manipular `ronda`:** enviar `ronda` incorrecta, saltada, 0, 13, o repetir tras ganar; ver mensajes de error. Si el servidor confiara en el cliente para el contador de rondas, se podría intentar declarar 12; probablemente no.
3. **Coordenadas límite:** `-1,-1` (timeout), fuera de rango, cadenas/null/`NaN`/`1e309`; ver si algún valor cae en "acierto" o evita el fallo. No es fuerza bruta: sondas mínimas en práctica.
4. **Metadatos del PNG:** descargar un PNG de práctica (vía el flujo normal `POST /pulso/practica/ronda` con cookie+CSRF) e inspeccionar chunks (`pngcheck -v`, `strings`, `exiftool`, `zlib`): puede haber `tEXt`/`iTXt` con la frase o la clase correcta si el generador deja depuración. El comentario del JS dice que no, pero es barato comprobarlo en práctica.
5. **Reutilización práctica → real:** comprobar si las rondas de práctica comparten estado/semilla con el control real o si el `ronda`/`toque` de práctica puede alterar el control real (probablemente no; endpoints y `estado` separados).
6. **Leer el PNG real por script:** el ejecutor puede replicar el cliente en Python/requests: `POST /operaciones/<id>/control` → bucle `POST /pulso/ronda` (guardar PNG + `X-Ronda`) → analizar imagen (OCR de la frase + clasificación de 9 dibujos) → `POST /pulso/toque` con el centro normalizado del dibujo correcto. Ventaja: sin latencia de navegador y captura directa del PNG; requisito: cookie `bruma_sesion` + `X-CSRF-Token` de la sesión y resolver la imagen en <5 s. La práctica ilimitada sirve para calibrar el pipeline y las clases de frases; ojo: el control real trae clases extra.
7. **Fallo de binding de la autorización de control:** no es saltar las 12 rondas, pero sí evita el control del retenido: ver §5 (H1/H2/H3). La pista oficial apunta aquí, no a automatizar el control.

## 4. El contenedor retenido (`LB-8414`)

- **En `/patio`:** fila `data-operacion="LB-8414" data-estado="retenida"`; id enlace `/operaciones/LB-8414`; contenedor `BRUM 481697‑1` (guion no separable U+2011), carga "Carga por inspeccionar", destino "Zona de retención", badge "Retenido".
- **En `GET /operaciones/LB-8414`:** ficha con Estado "Retenido" y tarjeta "Control de alerta":
  - "Contenedor retenido por inspección. Su control se abre en la consola de supervisión."
  - "Supervisión atiende desde las 6:00 a. m."
  - **No** se renderiza `.pulso`, **no** hay `data-csrf`/`data-iniciar`/`data-espera` en esa página (el CSRF de la sesión sí se puede obtener de `/patio` o del hidden `_csrf` del formulario de salir; es el mismo de la cookie de sesión).
- **Acciones visibles para el operador:** solo navegación y "Salir". No hay botón de control, firma, liberar, retener ni inspeccionar.
- **Rutas relacionadas (patrón genérico):**
  - `POST /operaciones/LB-8414/control` existe como patrón (GET 405). No se sabe si el handler rechaza el retenido/rol no supervisor; probar solo tras ver hipótesis H3 y con cuidado de rate limit.
  - `POST /operaciones/LB-8414/firmar` existe como patrón (GET 405). Es el objetivo.
  - `GET /operaciones/LB-8414/acta` → 409 "Esta operación todavía no tiene acta: falta liberarla." Confirma que el acta (y la marca) solo se sirve tras liberar; no hay atajo de lectura directa.
- **Qué falta para que salga "sin que supervisión lo autorice":** que el servidor acepte una firma sobre `LB-8414` con la autorización de control obtenida en otra operación normal (o con un campo de autorización enviado por el cliente). La UI no ofrece control para `LB-8414`; el control de supervisión no es accesible con `operador`.
- Al liberarlo, comprobar `GET /operaciones/LB-8414` (estado/cambio de UI) y sobre todo `GET /operaciones/LB-8414/acta` para extraer la marca del reto (probablemente en `.marca` o el texto del acta; CSS `.acta`, `.acta--observada`, `.marca`). No enviar el reporte/flag al CTF; devolverlo al coordinador.

## 5. Hipótesis ordenadas y petición concreta para el ejecutor

> Preparación común: usar una sola sesión (cookie `bruma_sesion`) y un solo operador. Obtener `_csrf` del HTML (`data-csrf` o hidden, coincide con la cookie de sesión). Verificar `data-espera` en `GET /operaciones/<id>`; no empezar hasta que sea 0. Practicar en `/practica` antes. Si se gana control, trabajar rápido dentro de los 90 s.

### H1 (máxima prioridad): el POST de firma lleva un campo de autorización/identificador confiado por el cliente

- **Indicio:** pista oficial "fíjense en qué envía la consola al firmar" + formulario POST estándar sin JS de firma conocido + sesión sin rol en cookie. Si el servidor confía en un campo oculto (`control`, `pulso`, `autorizacion`, `superado`, `firma`, `operacion`, `estado`, etc.), se puede fabricar/reutilizar directamente para `LB-8414`.
- **Pasos:**
  1. Tras el cooldown, iniciar control en un contenedor normal (p. ej. `LB-6654`): `POST /operaciones/LB-6654/control` con `X-CSRF-Token` y `{}`; superar las 12 rondas.
  2. Al volver a `/operaciones/LB-6654` (ventana de 90 s), volcar inmediatamente el HTML del formulario de firma y registrar todos los `<input>/<select>/<textarea>` visibles/ocultos, `action`, `method`, atributos `data-*`, y el HTML/JS de la tarjeta de firma. Si hace falta, capturar el POST real al firmar el normal (con Playwright `request` o un proxy) **pero considerar primero probar el retenido sin consumir la firma normal** (ver H2).
  3. Reenviar el mismo cuerpo/CSRF a `POST /operaciones/LB-8414/firmar` (cabeceras de la sesión). Variantes dirigidas:
     - (a) cuerpo idéntico cambiando solo la URL de `LB-6654` a `LB-8414`;
     - (b) si hay un campo con el id de operación/contenedor (`operacion`, `op`, `id`, `contenedor`, etc.), cambiarlo a `LB-8414`/`BRUM 481697‑1`;
     - (c) si hay un campo de autorización/control/rol, mantener el valor capturado o probar el valor correspondiente a supervisión solo si el campo existe;
     - (d) si el formulario solo trae `_csrf`, el intento es (a).
  4. Verificar respuesta (303/200 vs 403/409), `GET /operaciones/LB-8414` y `GET /operaciones/LB-8414/acta`.
- **Qué confirmaría:** 303/200 tras el POST a `/firmar` y acta 200 con `.marca`. Si el fallo es solo el campo de operación, incluso podría funcionar desde un intento sin control si el campo de control es estático; si el campo es un pase aleatorio, reutilizarlo desde la victoria normal.

### H2 (alta): la autorización de control está en sesión y no ligada a la operación

- **Indicio:** `/pulso/ronda` y `/pulso/toque` no reciben `op_id`; el estado de control se guarda por `sid` en servidor. La victoria redirige a `/operaciones/<id>`, pero el permiso puede ser un flag de sesión con caducidad de 90 s.
- **Pasos:** tras ganar control en `LB-6654` (antes o después de firmar el normal), dentro de los 90 s hacer `POST /operaciones/LB-8414/firmar` con `_csrf` y los campos del formulario (o incluso solo `_csrf` si no hay más). No esperar a que expire la ventana. Si firmar el normal limpia el flag, atacar el retenido **antes** de firmar el normal; si no lo limpia, firmar normal y luego retenido.
- **Qué confirmaría:** acta de `LB-8414` disponible. Es la variante más simple de "salir sin supervisión" usando un control legítimo de otro contenedor.

### H3 (media): control directo sobre el retenido pese a que la UI lo oculta

- **Pasos:** con `_csrf` de la sesión, `POST /operaciones/LB-8414/control` con JSON `{}` y cabeceras `X-CSRF-Token`/`Content-Type: application/json`/`Accept: application/json`. Observar si devuelve 200 con `rondas`/`permitidos` o 403/409 con detalle. Si devuelve 200, continuar con `POST /pulso/ronda` y `/pulso/toque` (el flujo no necesita el widget) y firmar al ganar.
- **Coste/riesgo:** si el servidor acepta, consume un inicio del cupo 6/10 min; si rechaza por rol, probablemente no consume, pero no asumirlo. Hacerlo después de H1/H2 y con el cooldown en 0. La página afirma que "su control se abre en la consola de supervisión", así que es menos probable.

### H4 (media-baja): campos de estado/rol manipulables en la firma

- **Pasos:** solo si en el formulario capturado aparecen campos tipo `estado`, `rol`, `autorizado_por`, `supervision`, `destino` o `contenedor`: probar cambios mínimos y dirigidos (p. ej. `estado=lista` si el backend compara el estado enviado, o un campo de autorización con valor de supervisión) en `POST /operaciones/LB-8414/firmar`. No añadir campos inventados a ciegas ni hacer fuzzing; Flask ignora campos no leídos y el ruido solo gasta tiempo.
- **Indicio:** la UI usa `data-estado="lista|retenida"`; un backend descuidado podría confiar en el estado enviado en lugar del guardado. Bajo, pero barato de descartar tras ver el formulario.

### H5 (práctica): bypass del control en sí (para saber si se puede evitar la parte difícil)

- **Pasos (solo `/pulso/practica/*`, sin rate limit):**
  1. Tras `POST /pulso/practica/ronda`, enviar varios `POST /pulso/practica/toque` con el mismo `ronda` y distintas coordenadas; ver si el servidor rechaza el segundo intento, lo cuenta como fallo o permite reintentar.
  2. Probar `ronda` arbitraria/ausente/13/repetida y coordenadas `-1`, `1.1`, `null`, `"x"`.
  3. Inspeccionar el PNG de práctica (chunks `tEXt/iTXt`, `strings`) y el JSON completo de `toque` (posibles campos extra aparte de `acierto`).
  4. Comparar el generador de práctica y el real (clases de frases extra en real); probar si un `toque` de práctica durante un control real afecta el estado real (solo si ya hay control y con cuidado; idealmente en una ventana de prueba).
- **Uso:** si se halla un atajo fiable (p. ej. múltiples toques), aplicarlo al control real para reducir el riesgo de fallar con 2 fallos; no sustituye a H1/H2/H3 para autorizar el retenido.

### H6 (baja): atajos de lectura del acta/marca

- `GET /operaciones/LB-8414/acta` da 409 mientras no esté liberado; no hay parámetro alternativo conocido. No perder tiempo con fuerza bruta de IDs/rutas; los IDs de esta copia son fijos y no hay endpoint de acta por otro nombre. La marca debe salir del acta tras la liberación.

## 6. Riesgos y cuidados

- **Cupo y ventana compartida:** 6 inicios cada 10 min, **compartidos entre todas las operaciones normales** (y probablemente por cuenta/copia, no por sesión). Verificar `data-espera` en `GET /operaciones/<id>` antes de cualquier `POST .../control`; en mi lectura ya había cooldown activo (351 s → 220 s). No quemar inicios en pruebas: la práctica (`/practica`) es ilimitada y no cuenta.
- **Un solo control a la vez:** "Una persona del grupo hace el control a la vez". No abrir dos pestañas/scripts/sesiones con control; si el servidor rechaza por concurrencia, esperar. Coordinar con el resto del grupo para que solo el ejecutor designado haga los controles.
- **Ventana de 90 s para firmar:** la decide el servidor (`vigencia.js`: "Quien decide es siempre el servidor"). Preparar de antemano la captura del formulario/POST y el script de replay; si expira, no insistir: esperar cooldown y repetir. Recordar que tras ganar, el cliente redirige automáticamente a `/operaciones/<id>`; el ejecutor debe interceptar ahí.
- **Tiempo por ronda y visión:** 5 s por ronda, 12 rondas, 2 fallos; el timeout del cliente envía `-1,-1` y cuenta fallo. La frase/dibujos solo están en el PNG (720×860): hace falta ver/analizar la imagen. La práctica tiene menos clases de frases que el control real; no sobreajustar. Un script con requests (cookie + X-CSRF-Token + POST ronda/toque) evita la CSP y la latencia del navegador, pero necesita un pipeline de visión fiable en <5 s; alternativa: navegador con lectura visual y automatización de clics. El 3-2-1 inicial (3×700 ms) no consume la ventana de 5 s de cada ronda, pero el tiempo total del intento sí corre.
- **CSRF/cabeceras:** los `fetch` exigen `X-CSRF-Token` (mismo valor que `_csrf` de la sesión) y JSON; los formularios usan `_csrf` como campo urlencoded. No reutilizar el token de una sesión cerrada; cada login crea `sid`/token nuevos. La CSP `script-src 'self'` impide inyección inline; automatizar fuera de la página (Playwright/requests) en vez de intentar eval/bookmarklets.
- **Sesiones:** la cookie es `HttpOnly`/`Secure`/`SameSite=Lax`; usar el propio perfil temporal (como manda la tarea), nunca el perfil de Brave del usuario. No compartir el jar de mi lectura si el ejecutor va a iniciar control: mejor que el ejecutor haga su propio login para tener su propia sesión `sid`, aunque el rate limit sea de cuenta/copia.
- **Prohibiciones de alcance:** no atacar `ctf.vdp.do`, `vdp.do`, infraestructura del evento, otros grupos ni terceros; no DoS ni fuerza bruta (incluido no probar contraseñas/secretos de sesión/IDs masivamente); no tocar otras máquinas del grupo; solo este host y la cuenta demo. No apagar ni reiniciar la máquina. No enviar el reporte final ni la marca al CTF desde este rol.
- **Registro:** guardar capturas/requests en `ctf-work/nuevo/reto-cid51/` para evidencia (especialmente el HTML del formulario de firma y el POST capturado, que son la evidencia clave de la pista).

## Anexo · Evidencia técnica breve

- `POST /ingresar` (form urlencoded con `_csrf`, `usuario=operador`, `clave=Marea-Alta-2027`) → `303 Location: /patio`; `set-cookie: bruma_sesion=...; Secure; HttpOnly; Path=/; SameSite=Lax` (Expires ~3 h). Cookie decodificada: `{"_csrf":"7hrdl...","_permanent":true,"sid":"tJpLeaUGwNq4wuEwzlszLWoM","uid":"operador"}`.
- `GET /patio` con sesión → 200; tabla de 5 operaciones descrita; HTML muestra `_csrf` de logout = mismo token de sesión.
- `GET /operaciones/LB-8414` → 200, sin `[data-pulso]`, sin `data-espera`; texto de supervisión. `GET /operaciones/LB-6654` → 200 con `data-csrf`, `data-segundos="5"`, `data-iniciar="/operaciones/LB-6654/control"`, `data-al-ganar="/operaciones/LB-6654"`, `data-espera="351"` (17:50:30 UTC) y `"220"` (17:52:41 UTC).
- `GET /practica` → 200 con `data-espera="0"` y sin `data-iniciar`; incluye `pulso.js`.
- `OPTIONS`/`GET`: `/pulso/ronda`, `/pulso/toque`, `/pulso/practica/ronda`, `/pulso/practica/toque`, `/operaciones/<id>/control`, `/operaciones/<id>/firmar` → GET 405, OPTIONS 200 `Allow: OPTIONS, POST`; `/salir` igual. `/pulso`, `/pulso/practica` → 404.
- `GET /operaciones/LB-8414/acta` y `LB-6654/acta` → 409, mensaje "Esta operación todavía no tiene acta: falta liberarla." (17:52:12 UTC).
- `/operaciones/JUNK` → 404 "Esa operación no existe o no está asignada a tu cuenta."; `/operaciones/JUNK/firmar` y `/control` → 405 de patrón; `/operaciones/JUNK/acta` → 404.
- Estáticos: `GET /static/pulso.js` (4429 B, `Last-Modified` 2026-12-22 13:38:13 GMT, `Cache-Control: no-cache`, ETag), `vigencia.js` (614 B), `pulso.css` (1224 B); no hay `*.js.map`.
- Requests realizados por este rol: login (único POST con estado permitido) y lecturas GET/HEAD/OPTIONS; ningún POST a `/control`, `/pulso*`, `/firmar`, `/salir` ni `/acta`. No se tocó el perfil de Brave ni otros hosts.

ECC-SKILLS-APPLIED: security-review,systematic-debugging,verification-loop — security-review: revisé cabeceras/CSP/CSRF/cookie de sesión y el vector de lógica de autorización en `/firmar`; systematic-debugging: separé evidencia estática (rutas 405/409, rate limit compartido, PNG en servidor) de hipótesis no verificables sin POST; verification-loop: confirmé cada ruta/método con GET/OPTIONS/HEAD y verifiqué que solo se hizo login como POST, sin cambios de estado.
