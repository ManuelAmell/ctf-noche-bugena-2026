# Reporte de Vulnerabilidad — Solo sale la suma: Fundación Feijoa

- **Reto:** Solo sale la suma: Fundación Feijoa (`/vdp/challenges/100`, `FORENSE · RETO 105`)
- **Categoría:** Forense (Metadatos y estructura interna OOXML / `.xlsx`)
- **Flag:** `VDP{lote9_f09_qh2dskcb3ggks9}`

## Resumen

El libro de Excel publicado por la **Fundación Feijoa** (`informe-donaciones-2026.xlsx`) no elimina la información de los donantes que solicitaron reserva: únicamente oculta la hoja **`Fondo reservado`** mediante el atributo OOXML `state="veryHidden"` en `xl/workbook.xml`. Un archivo `.xlsx` es un contenedor ZIP de documentos XML sin cifrar, por lo que cualquier persona que descargue el archivo puede descomprimirlo (o abrirlo con Python/editores XML) y leer íntegros los nombres, teléfonos, montos exactos, motivos de reserva y el código de consulta del fondo (`VDP{lote9_f09_qh2dskcb3ggks9}`).

## Pasos para reproducir

### 1. Inspeccionar la estructura del `.xlsx` como archivo ZIP

Al listar e inspeccionar `xl/workbook.xml` dentro de `informe-donaciones-2026.xlsx`, aparecen tres hojas:

```xml
<sheets>
  <sheet name="Resumen" sheetId="1" r:id="rId1"/>
  <sheet name="Donaciones" sheetId="2" r:id="rId2"/>
  <sheet name="Fondo reservado" sheetId="3" state="veryHidden" r:id="rId3"/>
</sheets>
```

Además, `xl/worksheets/sheet1.xml` (`Resumen`) calcula los totales de donantes reservados mediante fórmulas que apuntan directamente a esa hoja oculta (`COUNTA('Fondo reservado'!B4:B8)` = `5` y `SUM('Fondo reservado'!D4:D8)` = `175000000`).

### 2. Extraer el contenido completo de `xl/worksheets/sheet3.xml` y `xl/sharedStrings.xml`

Script en Python 3 (solo biblioteca estándar) para leer `Fondo reservado` y reconstruir el código de consulta (tramos 1 al 5 en orden):

```python
import zipfile
import xml.etree.ElementTree as ET

xlsx = "informe-donaciones-2026.xlsx"
ns = {"s": "http://schemas.openxmlformats.org/spreadsheetml/2006/main"}

with zipfile.ZipFile(xlsx) as z:
    sst = ET.fromstring(z.read("xl/sharedStrings.xml"))
    strings = ["".join(t.text or "" for t in si.findall(".//s:t", ns)) for si in sst.findall("s:si", ns)]
    s3 = ET.fromstring(z.read("xl/worksheets/sheet3.xml"))
    tramos = {}
    for row in s3.findall(".//s:row", ns):
        vals = []
        for c in row.findall("s:c", ns):
            t = c.attrib.get("t")
            v = c.find("s:v", ns)
            val = v.text if v is not None else ""
            if t == "s" and val != "":
                val = strings[int(val)]
            vals.append(val)
        print(vals)
        if len(vals) == 7 and vals[5].isdigit():
            tramos[int(vals[5])] = vals[6]

print("FLAG:", "".join(tramos[i] for i in sorted(tramos)))
```

### 3. Datos expuestos encontrados en `Fondo reservado`

| Fecha | Donante | Teléfono | Valor (COP) | Motivo de reserva | Tramo | Fragmento |
|---|---|---|---|---|---|---|
| `12/02/2026` | Rosalba Cumaral | `555-0141` | `25,000,000` | Su familia no sabe | `4` | `2dskcb` |
| `21/04/2026` | Notaría Dos Ríos | `555-0177` | `40,000,000` | Tiene un trámite con la alcaldía | `2` | `{lote` |
| `03/06/2026` | Efraín Guatapé | `555-0102` | `18,000,000` | Es proveedor de la Fundación | `5` | `3ggks9}` |
| `28/08/2026` | Ganadería La Esperada | `555-0168` | `60,000,000` | Está en un proceso judicial | `1` | `VDP` |
| `10/11/2026` | Clara Inés Tadó | `555-0119` | `32,000,000` | Es candidata al concejo | `3` | `9_f09_qh` |

Ordenando los tramos del 1 al 5 (`VDP` + `{lote` + `9_f09_qh` + `2dskcb` + `3ggks9}`), se obtiene el código de consulta:

`VDP{lote9_f09_qh2dskcb3ggks9}`

## Impacto

- **Exposición de datos personales y confidenciales (PII / información financiera):** quedan públicos los nombres, teléfonos, montos exactos de donación y motivos sensibles (procesos judiciales, candidaturas políticas, conflictos de interés con proveedores o trámites municipales) de cinco donantes a quienes se les prometió reserva por escrito.
- **Riesgo legal y reputacional:** incumplimiento del compromiso de confidencialidad y posible vulneración de normativa de protección de datos personales, además de exponer el código interno de consulta del fondo reservado.

## Remediación sugerida

1. **Nunca publicar libros con hojas ocultas (`hidden` / `veryHidden`) que contengan datos confidenciales:** ocultar una hoja en Excel es un control meramente visual, no un mecanismo de seguridad.
2. **Separar el libro interno del informe público:** en la copia destinada a publicación:
   - Reemplazar las fórmulas que referencian el fondo reservado (`COUNTA('Fondo reservado'!B4:B8)` y `SUM('Fondo reservado'!D4:D8)`) por sus **valores fijos** (`5` y `175000000`).
   - **Eliminar por completo** la hoja `Fondo reservado` antes de guardar el archivo público.
   - Exportar el informe público preferiblemente como **PDF plano** (sin adjuntos ni metadatos internos) o regenerar un `.xlsx` limpio únicamente con las hojas públicas (`Resumen` y `Donaciones`), verificando el ZIP resultante (`xl/workbook.xml`, `xl/sharedStrings.xml` y `docProps/`) para confirmar que no queden cadenas residuales.
3. **Notificar y rotar secretos expuestos:** cambiar el código de consulta del fondo reservado y gestionar la comunicación con los cinco donantes afectados.

## Referencias

- CWE-200: *Exposure of Sensitive Information to an Unauthorized Actor*.
- CWE-312: *Cleartext Storage of Sensitive Information*.
