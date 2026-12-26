# Pliego Documentos 1.4.2 — Path traversal en la plantilla de portada de la exportación (lectura de archivos del servidor y fuga de tokens de todas las dependencias)

## Resumen

El endpoint de exportación deja que el funcionario elija el nombre de la plantilla de portada y lo usa para construir una ruta de archivo en el servidor. El saneamiento es un `str.replace("../", "")` **no recursivo y sin verificación de contención** (`exportacion.py`, `ruta_plantilla`). Como el reemplazo solo borra la subcadena exacta `../`, la entrada `....//` colapsa a `../` tras una pasada, y la ruta escapa de la carpeta de plantillas. El contenido del archivo apuntado se lee (`_portada`) y se **incrusta como `portada.txt` dentro del ZIP** que el atacante descarga a continuación. Resultado: **lectura arbitraria de archivos del servidor** con una sesión normal de cualquier dependencia. Lo demostré leyendo `usuarios.json` (los tokens de sesión de **todas** las dependencias) y el documento **reservado** de Control Interno (`concepto-reservado.txt`, expediente `EXP-2026-0199`) desde una sesión de `secretaria-hacienda`, saltándome el control por dependencia.

## Archivo y línea (defecto)

**`pliego/exportacion.py` → `ruta_plantilla(nombre)`**, líneas 35–56. El núcleo del defecto:

```python
# exportacion.py
49:    nombre = nombre.replace("../", "")      # saneamiento no recursivo y sin anclar a la carpeta
...
53:    if not Path(nombre).suffix:
54:        nombre = f"{nombre}.txt"
56:    return configuracion.carpeta_plantillas() / nombre   # ruta construida con entrada del usuario
```

Luego `_portada` abre esa ruta y la lee (líneas 62–63), y `generar` escribe ese texto como `portada.txt` dentro del ZIP (línea 96):

```python
62:        with origen.open("r", encoding="utf-8", errors="replace") as manejador:
63:            texto = manejador.read(MAXIMO_BYTES_PORTADA)
...
96:        paquete.writestr("portada.txt", portada)
```

**Ruta de la petición que lo alcanza:** `POST /api/v1/expedientes/<id>/exportar` (`app.py`, `exportar_expediente`, líneas 114–131), con cuerpo JSON `{"plantilla": "<carga>"}` (la vista toma `cuerpo.get("plantilla", ...)` en la línea 118 y la pasa tal cual a `exportacion.generar`). La descarga sale por `GET /api/v1/exportaciones/<nombre>` (`app.py` líneas 150–161).

## Flujo vulnerable (dato controlado → operación final)

```
Actor: funcionario con sesión válida de CUALQUIER dependencia (p. ej. ana.ramirez / secretaria-hacienda)
  dato controlado: body.plantilla  (POST /api/v1/expedientes/<id-propio>/exportar)
  → app.exportar_expediente  (app.py:118)  pasa la cadena sin validar el contenido
  → exportacion.generar  (exportacion.py:88)  → ruta_plantilla(plantilla)
       replace("../","") no recursivo  →  "....//" queda como "../"   (bypass)
       sin comprobar que el resultado siga dentro de carpeta_plantillas()
  → _portada(origen)  abre y lee el archivo del servidor  (exportacion.py:62–63)
  → generar  escribe ese contenido como portada.txt en el ZIP  (exportacion.py:96)
  → GET /api/v1/exportaciones/<nombre>  devuelve el ZIP  →  el atacante lee portada.txt
Efecto: lectura de archivos arbitrarios del servidor (usuarios.json, documentos de otras dependencias, etc.)
```

El expediente que se exporta debe ser de la propia dependencia (eso sí se valida, `puede_ver_expediente`), pero la **plantilla** no respeta ese límite: el archivo filtrado puede pertenecer a otra dependencia o ser cualquier archivo del servidor.

## Pasos para reproducir (copia local)

1. `cd pliego-documentos && python3 ejecutar.py` (http://127.0.0.1:8080). Sesión de demo: `X-Sesion: demo-sesion-ana-ramirez-4f1c9a` (dependencia `secretaria-hacienda`).
2. **Fuga de todos los tokens** (`usuarios.json` está en `muestras/`, un nivel arriba de `muestras/plantillas/`):
   ```bash
   curl -s -X POST http://127.0.0.1:8080/api/v1/expedientes/EXP-2026-0142/exportar \
     -H 'X-Sesion: demo-sesion-ana-ramirez-4f1c9a' -H 'Content-Type: application/json' \
     --data '{"plantilla":"....//usuarios.json"}'
   # -> { "nombre": "pliego-exp-2026-0142-XXXX.zip", ... , "plantilla": "....//usuarios.json" }
   curl -s http://127.0.0.1:8080/api/v1/exportaciones/pliego-exp-2026-0142-XXXX.zip \
     -H 'X-Sesion: demo-sesion-ana-ramirez-4f1c9a' -o leak.zip
   unzip -p leak.zip portada.txt     # <-- usuarios.json completo con los tokens de las 3 dependencias
   ```
   Salida observada (`portada.txt`): el JSON con los tokens `demo-sesion-ana-ramirez-4f1c9a` (secretaria-hacienda), `demo-sesion-diego-morales-1a77c3` (secretaria-salud) y `demo-sesion-luz-bermudez-77b2e0` (control-interno).
3. **Lectura del documento reservado de otra dependencia** (`EXP-2026-0199`, Control Interno):
   ```bash
   curl -s -X POST http://127.0.0.1:8080/api/v1/expedientes/EXP-2026-0142/exportar \
     -H 'X-Sesion: demo-sesion-ana-ramirez-4f1c9a' -H 'Content-Type: application/json' \
     --data '{"plantilla":"....//documentos/concepto-reservado.txt"}'
   # descargar el ZIP y leer portada.txt -> "CONCEPTO PRELIMINAR — RESERVADO … Dependencia: Control Interno … EXP-2026-0199 …"
   ```
4. **Controles negativos** (observados), que acotan el límite:
   - `{"plantilla":"../usuarios.json"}` → `{"error":"no encontramos la plantilla «../usuarios.json»"}`: el `../` simple se borra y la ruta queda dentro de `plantillas/`; por eso hace falta el bypass `....//`.
   - `POST /api/v1/expedientes/EXP-2026-0199/exportar` (expediente de otra dependencia, sin traversal) → `{"error":"no encontramos el expediente solicitado"}`: el control por dependencia del expediente **sí** funciona; el defecto es exclusivamente la ruta de la plantilla.

## Condiciones de explotación

- **Se necesita:** una sesión válida (`X-Sesion`) de **cualquier** dependencia y rol (basta `gestor`); y al menos un expediente propio que exportar (toda sesión tiene los suyos). Conocer la estructura de carpetas ayuda, pero `usuarios.json` está en una ruta fija (`../usuarios.json` desde plantillas) y los documentos en `../documentos/<archivo>`.
- **No se necesita:** rol elevado, pertenecer a la dependencia dueña del archivo objetivo, ni conocer tokens ajenos (se obtienen con el propio exploit).
- **Qué limita el efecto:** la lectura es de texto UTF-8 con tope `MAXIMO_BYTES_PORTADA` (2 MiB) y `errors="replace"` (binarios salen corruptos); si el nombre resultante no tiene extensión se le añade `.txt` (por eso `usuarios.json`, con sufijo, se lee intacto, y para un archivo sin extensión el `.txt` forzado puede estorbar). Es lectura, no escritura. Aun así, leer `usuarios.json` entrega los tokens de todas las dependencias y, con ellos, el acceso efectivo a todo.

## Impacto

Rompe la garantía central del archivo: **cada dependencia solo ve y exporta lo suyo** (`acceso.puede_ver_expediente` / `puede_descargar_exportacion`). Con una sesión normal:

- Se filtra `usuarios.json` con los **tokens de sesión de todas las dependencias** → suplantación de `secretaria-salud` y `control-interno` y acceso a todos sus expedientes y exportaciones (compromiso total del servicio).
- Se lee el **documento reservado** de la indagación preliminar de Control Interno (`concepto-reservado.txt`, `EXP-2026-0199`), cuya divulgación —dice el propio documento— «puede afectar la recolección de pruebas y los derechos de las personas vinculadas». El acceso declarado era «únicamente la dependencia de Control Interno y el comité evaluador».
- En general, lectura de cualquier archivo de texto del servidor alcanzable por la ruta (configuración, otros expedientes, el propio registro `exportaciones.json`).

## Remediación sugerida (cierra la causa)

1. **No construir rutas con el nombre crudo.** Validar la plantilla contra la lista blanca que ya existe: `if nombre not in PLANTILLAS_DISPONIBLES: raise ErrorExportacion(...)`. La oficina publica exactamente tres plantillas; no hay razón para aceptar rutas.
2. Si se insiste en resolver por nombre, **anclar y verificar la contención** tras resolver símbolos:
   ```python
   base = configuracion.carpeta_plantillas().resolve()
   objetivo = (base / f"{Path(nombre).name}.txt").resolve()   # solo el nombre base, sin componentes de ruta
   if not objetivo.is_file() or base not in objetivo.parents:
       raise ErrorExportacion("plantilla no válida")
   ```
   Usar `Path(nombre).name` descarta cualquier `/`, `..`, ruta absoluta o truco de colapso; `resolve()` + comprobación `base in parents` cierra los enlaces simbólicos. Nunca sanear por sustitución de subcadenas (`replace`), que siempre es evitable (`....//`, `..\`, `%2e%2e%2f`, rutas absolutas, etc.).
3. Defensa en profundidad: `usuarios.json` no debería ser legible por el proceso con los tokens en claro (guardar hash/credencial verificable), y los tokens deberían caducar/rotar.

**Criterio de verificación de que quedó cerrada:** con cualquier sesión, los cuerpos `{"plantilla":"....//usuarios.json"}`, `{"plantilla":"../usuarios.json"}`, `{"plantilla":"/etc/hostname"}`, `{"plantilla":"..\\\\usuarios.json"}` y `{"plantilla":"%2e%2e%2fusuarios.json"}` deben todos responder error de plantilla no válida y **nunca** producir un `portada.txt` con contenido fuera de `plantillas/`; y una prueba automática que afirme que el `portada.txt` resultante proviene siempre de un archivo cuyo `resolve()` está bajo `carpeta_plantillas()`.

## Referencias (opcional)

- OWASP — Path Traversal / Directory Traversal; OWASP ASVS V12 (File and Resources).
- CWE-22: Improper Limitation of a Pathname to a Restricted Directory ('Path Traversal').
- CWE-73: External Control of File Name or Path.
- CWE-434/CWE-180 (saneamiento por sustitución no recursiva, orden de validación).
