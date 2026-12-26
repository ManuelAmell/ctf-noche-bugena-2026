# Reto 72 · FORENSE · «Ahí ya no hay pacientes: Droguería Bullerengue» (41 pts) — Reporte #338

- **Evento:** CTF Noche Bug-ena de VDP.DO · Grupo AREPATECH
- **Reto / cid:** 72 / 67 (FORENSE, 41 pts)
- **Reporte:** #338 · REPORTE ACEPTADO · EXCELENTE (100 %)
- **Enviado por:** Daniel (@nosedimetuxd) · 23 dic 2026, 14:52:31 GMT-5
- **Estado:** Resuelto por el grupo (puntos canjeados)

> **Veredicto de Meow-Meow:** Buen trabajo: el reporte demuestra el borrado sin compactar, la recuperación de las seis fórmulas de control especial y la traducción de los sellos con la tabla signos hasta la marca, con pasos reproducibles y una remediación comprobable. Como mejora menor, revisen el conteo de registros recuperados que indican en el resumen y en el impacto, para que coincida con lo que muestra la extracción.

---
# Exposición de fórmulas médicas eliminadas en páginas libres de SQLite (`inventario.db`) — Droguería Bullerengue

**Flag / Sello del mes:** `VDP{lote8_f04_yt8xu87m21rp2d}`

## Resumen

La Droguería Bullerengue compartió con un proveedor su base de datos SQLite 3 (`inventario.db`, 65.536 bytes) tras ejecutar un borrado lógico (`DELETE FROM formulas`) sin compactar ni purgar el archivo (`VACUUM` o `PRAGMA secure_delete = ON`). En SQLite, con `auto_vacuum = 0` (valor por defecto), eliminar filas únicamente desvincula los registros del árbol B y marca las páginas sobrantes en la *freelist*, dejando intactos en disco los datos previos (nombres de pacientes, diagnósticos, medicamentos, médicos tratantes, observaciones y sellos).

Aunque `SELECT COUNT(*) FROM formulas` devuelve `0`, el archivo conserva **141 registros** `F-2026-NNNN` en espacio no asignado y en las páginas de la *freelist* (páginas 13, 14, 15 y 16). Al extraer las seis fórmulas de control especial ordenadas por su número de fórmula y decodificar sus sellos mediante la tabla `signos`, se recupera el sello del mes completo: `VDP{lote8_f04_yt8xu87m21rp2d}`.

---

## Pasos para reproducir

### 1. Contraste explícito: vista SQL normal vs. inspección forense del archivo

1. **Comportamiento normal (consulta SQL estándar en modo solo lectura):** Al consultar `inventario.db` con `sqlite3` / Python:
  - `SELECT COUNT(*) FROM formulas;` devuelve **`0`** filas.
  - `SELECT COUNT(*) FROM productos;` devuelve `12` filas y `movimientos` devuelve `260` filas.

2. **Anomalía en metadatos de almacenamiento (`PRAGMA`):**
  - `PRAGMA page_size;` = `4096` bytes
  - `PRAGMA page_count;` = `16` páginas (`65.536` bytes en total)
  - `PRAGMA freelist_count;` = `4` páginas libres (página tronco `13`, páginas hoja `14`, `15` y `16`)
  - `PRAGMA auto_vacuum;` = `0` (deshabilitado)

### 2. Localizar los registros eliminados de `formulas` en el archivo binario

Inspeccionando los bytes de `inventario.db` sin modificar el original (por ejemplo, abriendo en modo solo lectura `mode=ro` o leyendo bytes en bruto), se encuentran **141 ocurrencias** de `F-2026-NNNN` con todos los campos definidos en el esquema de `formulas` (`numero`, `fecha`, `paciente`, `diagnostico`, `medicamento`, `cantidad`, `medico`, `observacion`, `sello`), por ejemplo en la página 16 (`0xfb56`):

```text
F-2026-1845 | 2026-12-17 | Martina Mamonal Manglar | insomnio severo | Tamborina tabletas 10 mg | Dr. Rómulo Ceibal | Recoge la hija los viernes. | [79-12-66-38-14]
```

### 3. Extraer y decodificar los sellos de control especial en orden de fórmula

Según la tabla `guia_campos`, el campo `sello` aparece únicamente en las fórmulas de control especial, escrito entre corchetes con números de dos cifras mapeados en la tabla `signos`, y el **sello del mes** resulta de concatenarlos en orden de `numero` de fórmula. Ejecutando en Python sobre `inventario.db`:

```python
import re, sqlite3

db_path = 'inventario.db'
con = sqlite3.connect(f'file:{db_path}?mode=ro', uri=True)
signos = {num: ch for ch, num in con.execute('SELECT signo, numero FROM signos')}

data = open(db_path, 'rb').read()
matches = []
for m in re.finditer(rb'\[(\d{2}(?:-\d{2})+)\]', data):
    ctx = data[max(0, m.start() - 220):m.end()]
    fnums = re.findall(rb'F-2026-\d{4}', ctx)
    fnum = fnums[-1].decode()
    nums = [int(x) for x in m.group(1).decode().split('-')]
    decoded = ''.join(signos[n] for n in nums)
    page = (m.start() // 4096) + 1
    matches.append((fnum, m.group(0).decode(), decoded, page))

matches.sort(key=lambda x: x[0])
for fnum, raw, dec, page in matches:
    print(f'{fnum} (pág. {page}): {raw} -> {dec}')
print('Flag:', ''.join(x[2] for x in matches))
```

**Salida observada:**

```text
F-2026-1822 (pág. 14): [33-41-29-74-70] -> VDP{l
F-2026-1845 (pág. 16): [79-12-66-38-14] -> ote8_
F-2026-2111 (pág. 14): [99-37-68-14-30] -> f04_y
F-2026-2134 (pág. 14): [12-38-25-83-38] -> t8xu8
F-2026-2214 (pág. 15): [10-53-45-20-69] -> 7m21r
F-2026-2321 (pág. 15): [93-45-67-35] -> p2d}
Flag: VDP{lote8_f04_yt8xu87m21rp2d}
```

---

## Impacto

- **Exposición masiva de datos personales y clínicos sensibles (PHI/PII):** cualquier tercero que reciba la copia de `inventario.db` puede recuperar los 141 registros eliminados de diciembre, incluyendo nombres completos de pacientes, diagnósticos (`insomnio severo`, `asma`, `presión alta`, etc.), medicamentos de control especial, médicos prescriptores y notas confidenciales del mostrador.
- **Incumplimiento normativo y pérdida de confidencialidad médica:** la entrega de una base supuestamente saneada tras un `DELETE` viola la reserva de historias/fórmulas médicas y expone información sensible a proveedores externos.

---

## Remediación sugerida

### Corrección de la causa raíz

1. **Exportar únicamente los datos necesarios a una base limpia (principio de mínima exposición):**
  - Nunca compartir la base operativa original con un proveedor externo aunque se hayan ejecutado `DELETE` o `DROP TABLE`.
  - Generar un archivo nuevo (por ejemplo, creando una base nueva y copiando solo `productos` y `movimientos` requeridos, o usando exportación CSV/JSON de las tablas estrictamente necesarias).

2. **Compactar y sobrescribir el espacio libre cuando se elimine información en SQLite:**
  - Activar `PRAGMA secure_delete = ON;` antes de borrar para que SQLite sobrescriba con ceros el contenido liberado.
  - Ejecutar `VACUUM;` después de eliminar tablas o filas sensibles para reconstruir el archivo sin páginas en la *freelist* ni celdas huérfanas (verificando que `PRAGMA freelist_count;` sea `0` y que no queden cadenas residuales).

### Controles adicionales de defensa en profundidad

1. **Separar la base de inventario de la base clínica:** mantener las fórmulas médicas y datos de pacientes en una base independiente con cifrado en reposo y control de acceso estricto, separada del inventario compartido con proveedores.
2. **Verificación previa al envío:** validar automáticamente todo archivo saliente (comprobando `PRAGMA freelist_count = 0` y buscando ausencia de datos personales) antes de enviarlo por correo.

---

## Referencias

- **CWE-459:** *Incomplete Cleanup*
- **CWE-200:** *Exposure of Sensitive Information to an Unauthorized Actor*
- **CWE-359:** *Exposure of Private Personal Information to an Unauthorized Actor*
