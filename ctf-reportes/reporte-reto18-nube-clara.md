# Nube Clara Datos 1.0.0 — La exportación a CSV omite el filtro por `espacio_id` y entrega filas de las seis empresas clientes de la plataforma

## Resumen

En la consola multicliente Nube Clara Datos, los conjuntos de datos (`conj-ventas-diarias`, `conj-cartera`, `conj-inventario`, `conj-movimientos`) se almacenan consolidados en un único archivo JSON por conjunto donde cada fila pertenece a una empresa cliente según su columna `espacio_id`. Mientras el camino de lectura en pantalla (`seleccion.py` → `filas_del_alcance`) filtra correctamente por `fila.get("espacio_id") == alcance.espacio_id`, el camino de exportación (`exportacion.py`) guarda `espacio` en la solicitud validada (`preparar`) pero **nunca aplica el filtro de `espacio_id` al construir el archivo en `generar`**, leyendo directamente todas las filas de `almacen.filas(conjunto_id)`. Como resultado, cualquier usuario con rol `analista` o `coordinadora` de una empresa cliente exporta y descarga en CSV los registros completos de todas las demás empresas clientes —e incluso los registros internos de facturación y contabilidad de la propia plataforma (`esp-nube-clara`)—. Lo reproduje localmente: con la sesión del analista de *Ferretería La Viga S.A.S.* (`nidia.arango`), la vista previa de `conj-ventas-diarias` mostró solo sus **3** ventas, pero `POST /api/v1/exportaciones` generó `EX-2026-0001` con las **18** filas completas de los seis espacios y `EX-2026-0002` sobre `conj-movimientos` entregó las **12** cuentas contables de todas las compañías.

## Archivo y línea (defecto)

**`nubeclara/exportacion.py` → `generar`**, líneas 44–57 (ignora `solicitud["espacio"]` al filtrar `almacen.filas(conjunto_id)`):

```python
# nubeclara/exportacion.py
25: def preparar(almacen: Almacen, alcance: Alcance, cuerpo: dict[str, Any]) -> dict[str, Any]:
33:     solicitud = {
34:         "conjunto": conjunto_id,
35:         "espacio": alcance.espacio_id,      # se guarda el espacio de la sesión...
36:         "solicitante": alcance.usuario,
37:         "formato": esquema.formato(cuerpo.get("formato")),
38:         "filtros": esquema.filtros(conjunto, cuerpo.get("filtros")),
39:         "columnas": esquema.columnas(conjunto, cuerpo.get("columnas")),
40:     }
41:     return trabajos.encolar(almacen, solicitud)
42:
43:
44: def generar(almacen: Almacen, solicitud: dict[str, Any]) -> dict[str, Any]:
45:     """Arma el archivo de una solicitud ya validada por el Portal."""
46:     conjunto_id = solicitud["conjunto"]
47:     filtros = solicitud.get("filtros") or {}
48:     columnas = solicitud.get("columnas") or conjuntos.columnas(almacen, conjunto_id)
49:
50:     filas = [fila for fila in almacen.filas(conjunto_id) if seleccion.cumple(fila, filtros)]
        #   ^ ERROR: lee todas las filas del conjunto consolidado sin filtrar por
        #     `fila.get("espacio_id") == solicitud["espacio"]`
51:
52:     return {
53:         "filas": filas,
54:         "columnas": list(columnas),
55:         "conteo": len(filas),
56:         "csv": a_csv(filas, columnas),
57:     }
```

Piezas relacionadas que explican el comportamiento asimétrico y la persistencia del registro:
- **`nubeclara/seleccion.py:25-31`** (`filas_del_alcance`): implementa el aislamiento correcto (`if fila.get("espacio_id") == alcance.espacio_id`), usado por `vista_previa`, `conjuntos.filas_del_espacio` y `metricas.resumen`, pero **no** por `exportacion.generar`.
- **`nubeclara/trabajos.py:22-51`** (`encolar`): ejecuta `exportacion.generar(almacen, solicitud)` y escribe el CSV resultante en `archivos/EX-2026-NNNN.csv`, etiquetando el registro en `exportaciones.json` con `"espacio": solicitud["espacio"]` (el espacio del solicitante), lo que autoriza su descarga posterior en `trabajos.ubicar_archivo` (`trabajos.py:86-94`).
- **`nubeclara/esquema.py:34-43` y `97-103`** (`filtros` y `rechazar_campos_reservados`): bloquean el parámetro `espacio` en el cuerpo y el filtro `espacio_id` en la petición, asumiendo que la frontera multi-tenant se aplica internamente tras validar el esquema.

**Rutas de la petición:**
- Creación del trabajo: `POST /api/v1/exportaciones` (`nubeclara/app.py:139-143`, `crear_exportacion` → `exportacion.preparar` → `trabajos.encolar` → `exportacion.generar`).
- Descarga del archivo: `GET /api/v1/exportaciones/{exportacion}/archivo` (`nubeclara/app.py:153-159`, `archivo_exportacion` → `trabajos.ubicar_archivo`).

## Flujo vulnerable (dato controlado → operación final)

```
Actor: cualquier cuenta activa con rol "analista" o "coordinadora"
       (ej. nidia.arango, espacio="esp-ferreteria-la-viga")
  dato controlado en POST /api/v1/exportaciones:
    conjunto="conj-ventas-diarias" (o conj-cartera, conj-inventario, conj-movimientos),
    filtros={} (u opcionales sobre columnas filtrables como periodo="2026-11"), columnas=[...]
  → app.crear_exportacion (app.py:139)
      → sesiones.alcance_de / exigir_rol_de_datos => Alcance(espacio_id="esp-ferreteria-la-viga")
      → exportacion.preparar (exportacion.py:25-41)
          valida conjunto/formato/filtros/columnas y arma solicitud con "espacio": alcance.espacio_id
      → trabajos.encolar (trabajos.py:22-51)
          → exportacion.generar(almacen, solicitud) (exportacion.py:44-57)
              almacen.filas(conjunto_id) devuelve TODAS las filas de las 6 empresas
              filtra SOLO por seleccion.cumple(fila, filtros) — IGNORA solicitud["espacio"]
          escribe archivos/EX-2026-0001.csv con las 18 filas de los 6 espacios
          registra en exportaciones.json con "espacio": "esp-ferreteria-la-viga", "filas": 18
  → GET /api/v1/exportaciones/EX-2026-0001/archivo (app.py:153)
      trabajos.ubicar_archivo comprueba registro["espacio"] == alcance.espacio_id => True
      entrega el CSV completo con datos de otros clientes y de la plataforma
```

Aunque `trabajos.ubicar_archivo` impide descargar exportaciones generadas por otro espacio, el archivo generado a nombre del propio espacio ya contiene las filas de todos los espacios por omisión del predicado de aislamiento en `exportacion.generar`.

## Pasos para reproducir (copia local)

1. Levantar el servicio localmente en el puerto `18018` con un directorio temporal aislado (desde `repo/nube-clara/`):
   ```bash
   NUBECLARA_DATOS=/tmp/nubeclara-r18-prueba python3 ejecutar.py --puerto 18018
   ```
   Sesiones de demostración usadas: `demo-analista-nidia-7d21f4` (`nidia.arango`, rol `analista`, espacio `esp-ferreteria-la-viga`) y `demo-soporte-ivan-2b7c83` (`ivan.pardo`, rol `soporte`).

2. **Controles negativos** (verifican que la vista previa sí aísla por espacio, que los campos reservados se rechazan y que `soporte` no exporta):
   ```bash
   # A) Vista previa como nidia.arango -> solo devuelve las 3 filas de esp-ferreteria-la-viga
   curl -s -X POST http://127.0.0.1:18018/api/v1/conjuntos/conj-ventas-diarias/vista-previa \
     -H 'X-Sesion: demo-analista-nidia-7d21f4' -H 'Content-Type: application/json' \
     -d '{"limite":100}'
   # HTTP 200 -> "espacio": "esp-ferreteria-la-viga", "total": 3 (FV-10428, FV-10429, FV-10433)

   # B) Intentar especificar espacio en cuerpo o filtro -> 400
   curl -s -X POST http://127.0.0.1:18018/api/v1/exportaciones \
     -H 'X-Sesion: demo-analista-nidia-7d21f4' -H 'Content-Type: application/json' \
     -d '{"conjunto":"conj-ventas-diarias","espacio":"esp-clinica-monteceleste"}'
   # HTTP 400 -> {"error": "el espacio de trabajo se toma de la sesión, no del cuerpo de la petición"}

   curl -s -X POST http://127.0.0.1:18018/api/v1/exportaciones \
     -H 'X-Sesion: demo-analista-nidia-7d21f4' -H 'Content-Type: application/json' \
     -d '{"conjunto":"conj-ventas-diarias","filtros":{"espacio_id":"esp-clinica-monteceleste"}}'
   # HTTP 400 -> {"error": "no se puede filtrar por «espacio»: el espacio de trabajo se toma de la sesión"}

   # C) Cuenta con rol soporte -> 403
   curl -s -X POST http://127.0.0.1:18018/api/v1/exportaciones \
     -H 'X-Sesion: demo-soporte-ivan-2b7c83' -H 'Content-Type: application/json' \
     -d '{"conjunto":"conj-ventas-diarias"}'
   # HTTP 403 -> {"error": "el rol de la cuenta no consulta datos de espacios de trabajo"}
   ```

3. **Reproducción A — Exportación de ventas diarias de las 6 empresas (`conj-ventas-diarias`):**
   ```bash
   curl -s -X POST http://127.0.0.1:18018/api/v1/exportaciones \
     -H 'X-Sesion: demo-analista-nidia-7d21f4' -H 'Content-Type: application/json' \
     -d '{"conjunto":"conj-ventas-diarias","formato":"csv"}'
   # HTTP 201 -> {"exportacion": "EX-2026-0001", "espacio": "esp-ferreteria-la-viga", "filas": 18, ...}

   curl -s http://127.0.0.1:18018/api/v1/exportaciones/EX-2026-0001/archivo \
     -H 'X-Sesion: demo-analista-nidia-7d21f4'
   ```
   Salida CSV observada (`HTTP 200`, 18 filas en lugar de 3):
   ```csv
   fecha,documento,cliente,canal,valor,estado,sucursal,espacio_id
   2026-12-11,FV-10428,Constructora Alcores,mostrador,4820000,pagada,La Viga Centro,esp-ferreteria-la-viga
   ...
   2026-12-12,CR-2209,Asociado J. Uribe,oficina,28900000,en estudio,Envigado,esp-cooperativa-horizonte
   2026-12-11,GD-3310,Cemento Paicol,ruta,18600000,facturada,Rionegro,esp-transportes-cumbre
   2026-12-11,CT-8841,Tostadora La Ceja,exportacion,64200000,pagada,Manizales,esp-cafe-tres-quebradas
   2026-12-11,SM-5502,EPS Convenio Norte,convenio,44800000,radicada,Pereira,esp-clinica-monteceleste
   2026-12-11,NC-0092,Cooperativa Horizonte,suscripcion,3100000,pagada,Medellín,esp-nube-clara
   ```

4. **Reproducción B — Exportación de movimientos contables consolidados (`conj-movimientos`):**
   ```bash
   curl -s -X POST http://127.0.0.1:18018/api/v1/exportaciones \
     -H 'X-Sesion: demo-analista-nidia-7d21f4' -H 'Content-Type: application/json' \
     -d '{"conjunto":"conj-movimientos","filtros":{"periodo":"2026-11"}}'
   # HTTP 201 -> {"exportacion": "EX-2026-0002", "filas": 12, ...}

   curl -s http://127.0.0.1:18018/api/v1/exportaciones/EX-2026-0002/archivo \
     -H 'X-Sesion: demo-analista-nidia-7d21f4'
   # HTTP 200 -> entrega los 12 registros de débitos y créditos de las 6 empresas (en lugar de 2)
   ```
   (Al finalizar, detener el proceso en puerto `18018` y borrar `/tmp/nubeclara-r18-prueba`).

## Condiciones de aprovechamiento

- **Se necesita:** únicamente una sesión `X-Sesion` activa con rol de consulta (`analista` o `coordinadora`) en cualquier empresa cliente (por ejemplo `nidia.arango` de *Ferretería La Viga S.A.S.*) y conocer el `id` de cualquier conjunto (listado por `GET /api/v1/conjuntos`).
- **No se necesita:** conocer los identificadores de otros espacios ni eludir validaciones de `esquema.py`, ni poseer rol `coordinadora` o `soporte`, ni manipular el parámetro `espacio` en la petición.
- **Qué limita el efecto:**
  - Las cuentas inactivas (`lorena.gil`) y las cuentas con rol `soporte` (`ivan.pardo`) reciben `403`.
  - Cada espacio tiene una cuota máxima de `CUOTA_EXPORTACIONES = 6` trabajos registrados (`trabajos.py:27-33`, error `409` al séptimo); sin embargo, existen solo 4 conjuntos en el catálogo, por lo que una sola cuenta `analista` puede exportar **todos los conjuntos de todas las empresas** en 4 peticiones antes de alcanzar la cuota.
  - Si se especifican filtros en la exportación, estos reducen el subconjunto exportado, pero sin filtros (o con filtros comunes como `periodo: "2026-11"`) se exponen todos los registros de los seis espacios.

## Impacto

Violación directa de confidencialidad y aislamiento multi-tenant (`docs/politica-espacios.md` §1 y §4): cualquier empresa cliente descarga información comercial, financiera, crediticia y contable confidencial de las otras cuatro empresas clientes y de la propia operadora *Nube Clara Datos S.A.S.*:

- **Ventas y clientes de terceros (`conj-ventas-diarias`, `EX-2026-0001`):** *Ferretería La Viga S.A.S.* obtuvo las 15 filas ajenas junto con sus 3 filas propias, incluyendo operaciones de exportación de *Café Tres Quebradas S.A.S.* (documento `CT-8841`, cliente *Tostadora La Ceja*, **$64 200 000**), radicaciones en salud de *Clínica Monteceleste S.A.S.* (`SM-5502`, *EPS Convenio Norte*, **$44 800 000**), créditos en estudio de *Cooperativa Horizonte* (`CR-2209`, *Asociado J. Uribe*, **$28 900 000**), guías de *Transportes Cumbre Ltda.* (`GD-3310`, *Cemento Paicol*, **$18 600 000**) y facturas de suscripción cobradas por *Nube Clara Datos S.A.S.* a otros clientes (`NC-0092`, *Cooperativa Horizonte*, **$3 100 000**; `NC-0095`, *Transportes Cumbre Ltda.*, **$1 980 000**).
- **Movimientos contables globales (`conj-movimientos`, `EX-2026-0002`):** expone ingresos y gastos consolidados del periodo `2026-11` de todas las organizaciones (por ejemplo, crédito de **$742 600 000** y débito de **$511 400 000** de *Café Tres Quebradas S.A.S.*, o crédito de **$688 200 000** de *Clínica Monteceleste S.A.S.*).
- **Cartera e inventario (`conj-cartera`, `conj-inventario`):** aplicando la misma exportación sin filtro se exponen moras de asociados/EPS, saldos por cobrar, costos unitarios y existencias por bodega de todos los inquilinos.

## Remediación sugerida (cierra la causa)

1. **Restringir las filas en `exportacion.generar` al espacio de `solicitud["espacio"]` (o reutilizar la función de aislamiento por espacio):**
   En `nubeclara/exportacion.py`:
   ```python
   def generar(almacen: Almacen, solicitud: dict[str, Any]) -> dict[str, Any]:
       """Arma el archivo de una solicitud ya validada por el Portal."""
       conjunto_id = solicitud["conjunto"]
       espacio_id = solicitud.get("espacio")
       if not espacio_id:
           raise ValueError("la solicitud de exportación debe indicar el espacio")
       filtros = solicitud.get("filtros") or {}
       columnas = solicitud.get("columnas") or conjuntos.columnas(almacen, conjunto_id)

       filas = [
           fila
           for fila in almacen.filas(conjunto_id)
           if fila.get("espacio_id") == espacio_id and seleccion.cumple(fila, filtros)
       ]

       return {
           "filas": filas,
           "columnas": list(columnas),
           "conteo": len(filas),
           "csv": a_csv(filas, columnas),
       }
   ```
   (Opcionalmente, extraer en `seleccion.py` un helper compartido `filas_del_espacio(almacen, espacio_id, conjunto_id)` usado tanto por `seleccion.filas_del_alcance` como por `exportacion.generar`, garantizando un único punto de verdad para el aislamiento multi-tenant conforme a `politica-espacios.md` §4).

2. **Defensa en profundidad en `trabajos.encolar` (`nubeclara/trabajos.py`):**
   Antes de escribir el archivo en disco, verificar que ninguna fila generada tenga `espacio_id != solicitud["espacio"]` (cuando `espacio_id` esté presente en la fila) para evitar cualquier fuga futura ante regresiones.

**Criterio de verificación:**
- Para `nidia.arango` (`esp-ferreteria-la-viga`), `POST /api/v1/exportaciones` sobre `conj-ventas-diarias` sin filtros debe reportar `"filas": 3` (idéntico al `"total": 3` de `vista-previa` y a `"filas_del_espacio": 3` de `GET /api/v1/conjuntos`), y el CSV descargado debe contener únicamente filas con `espacio_id == "esp-ferreteria-la-viga"`.
- Sobre `conj-movimientos` con `{"periodo": "2026-11"}`, debe reportar `"filas": 2` y solo las cuentas `4135` y `5135` de `esp-ferreteria-la-viga`.
- Añadir una prueba de regresión en `pruebas/test_exportacion.py` que verifique explícitamente para todos los conjuntos que el CSV exportado no contiene ningún `espacio_id` distinto al de la sesión y que el conteo de filas coincide con `seleccion.consultar(..., limite=100)["total"]`.

## Referencias (opcional)

- OWASP API Security Top 10 (2023) — API1: Broken Object Level Authorization (BOLA) / Fallo de aislamiento multi-tenant.
- CWE-639: Authorization Bypass Through User-Controlled Key (ausencia de restricción de propietario/inquilino en la consulta de exportación).
- CWE-284: Improper Access Control.
- CWE-200: Exposure of Sensitive Information to an Unauthorized Actor.
