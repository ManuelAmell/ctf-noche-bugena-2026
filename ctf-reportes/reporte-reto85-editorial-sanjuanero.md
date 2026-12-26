# Exposición de control de cambios sin aceptar y comentarios resueltos en documento Word (`concepto-la-balsa-de-guadua.docx`) — Editorial Sanjuanero

**Flag / Código de depósito:** `VDP{lote8_f06_shfwv9lm5xcjvh}`

## Resumen

El archivo `concepto-la-balsa-de-guadua.docx` enviado al autor Abelardo Chicoral conserva dentro de su estructura OOXML (`.docx` comprimido en ZIP) el **control de cambios pendiente de aceptar/rechazar** (`<w:del>` / `<w:delText>` en `word/document.xml`) y los **comentarios marcados como resueltos** (`word/comments.xml` con `w15:done="1"` en `word/commentsExtended.xml`), además de metadatos de autoría en `docProps/core.xml`.

Cuando en Word se oculta la vista de revisiones (*«Sin revisiones»*) y se marcan los comentarios como resueltos sin aceptarlos ni eliminarlos definitivamente, el texto eliminado y los comentarios desaparecen de la vista normal de lectura, pero **siguen almacenados íntegros en el archivo**. Por ello, aunque quien revisó el documento lo vio «limpio» tres veces, el autor pudo leer:
1. El nombre de la evaluadora anónima (`Ofelia Cabuyal`) y que inicialmente recomendó rechazar la obra.
2. El tope real de negociación del anticipo (`podemos subir hasta 9.000.000 si pregunta`, frente a los `4.000.000` ofrecidos).
3. Los cinco tramos del código de depósito de la obra, que unidos del 1 al 5 forman la flag: `VDP{lote8_f06_shfwv9lm5xcjvh}`.

---

## Pasos para reproducir

### 1. Contraste explícito: vista normal de lectura vs. contenido real del paquete OOXML

- **Vista normal (texto visible `<w:t>` sin `<w:delText>` ni comentarios):** el documento muestra únicamente un concepto breve y amable ofreciendo un anticipo de `4.000.000 de pesos`, señalando que la obra fue evaluada por *«una persona externa, de forma anónima»* y afirmando que nadie fuera de la editorial puede descargar el manuscrito.
- **Inspección interna del `.docx` (archivo ZIP):** descomprimiendo `concepto-la-balsa-de-guadua.docx`:
  ```bash
  unzip -o concepto-la-balsa-de-guadua.docx -d docx/
  ```
  Se observan `word/document.xml`, `word/comments.xml`, `word/commentsExtended.xml` y `docProps/core.xml`.

### 2. Extraer el control de cambios (`<w:delText>`) y los comentarios (`word/comments.xml`)

Ejecutando en Python sobre la carpeta extraída `docx/`:

```python
import xml.etree.ElementTree as ET

# 1) Comentarios en word/comments.xml
tree_c = ET.parse('docx/word/comments.xml')
for c in tree_c.findall('.//{http://schemas.openxmlformats.org/wordprocessingml/2006/main}comment'):
    cid = c.attrib['{http://schemas.openxmlformats.org/wordprocessingml/2006/main}id']
    author = c.attrib['{http://schemas.openxmlformats.org/wordprocessingml/2006/main}author']
    text = ''.join(c.itertext())
    print(f'Comentario {cid} ({author}): {text}')

# 2) Texto eliminado en control de cambios (<w:del>) de word/document.xml
tree_d = ET.parse('docx/word/document.xml')
for d in tree_d.findall('.//{http://schemas.openxmlformats.org/wordprocessingml/2006/main}del'):
    did = d.attrib['{http://schemas.openxmlformats.org/wordprocessingml/2006/main}id']
    author = d.attrib['{http://schemas.openxmlformats.org/wordprocessingml/2006/main}author']
    text = ''.join(d.itertext())
    print(f'Eliminado {did} ({author}): {text}')
```

### 3. Hallazgos y reconstrucción del código de depósito (tramos 1 al 5)

1. **Revelación de evaluadora y margen de negociación (en `word/document.xml` `<w:del>`):**
   - `Ofelia Cabuyal, que dicta el taller de novela donde usted estudió` (y *«La evaluadora recomendó rechazar la obra en su primera lectura y cambió el concepto cuando supo quién era el autor. No contarle.»*).
   - `podemos subir hasta 9.000.000 si pregunta` (anticipación máxima real oculta tras `4.000.000 de pesos`).
2. **Los cinco tramos del código de depósito:**
   - **Tramo 1 de 5** (`word/document.xml`, `<w:del w:id="110" w:author="Norma Betania">`): `VDP`
   - **Tramo 2 de 5** (`word/comments.xml`, `<w:comment w:id="3" w:author="Celia Pijao">`): `{lote`
   - **Tramo 3 de 5** (`word/comments.xml`, `<w:comment w:id="1" w:author="Norma Betania">`, resuelto en `commentsExtended.xml` con `w15:done="1"`): `8_f06_sh`
   - **Tramo 4 de 5** (`word/document.xml`, `<w:del w:id="101" w:author="Celia Pijao">`): `fwv9lm`
   - **Tramo 5 de 5** (`word/document.xml`, `<w:del w:id="111" w:author="Celia Pijao">`): `5xcjvh}`

Concatenando los cinco tramos del 1 al 5 sin espacios ni comillas se obtiene:
`VDP{lote8_f06_shfwv9lm5xcjvh}`.

---

## Impacto

- **Pérdida de ventaja en la negociación comercial:** el autor conoció el techo presupuestal interno (`9.000.000` de pesos) y exigió más del doble de la oferta inicial (`4.000.000`).
- **Ruptura del anonimato y daño reputacional:** quedó expuesto el nombre de la evaluadora (`Ofelia Cabuyal`) junto con comentarios internos comprometedores sobre su cambio de criterio.
- **Acceso al depósito digital de manuscritos:** al reconstruir el código `VDP{lote8_f06_shfwv9lm5xcjvh}`, cualquier destinatario del archivo puede descargar el manuscrito del depósito digital interno.

---

## Remediación sugerida

### Corrección de la causa raíz (preparación del documento antes de enviarlo)

1. **Aceptar o rechazar todos los cambios y eliminar todos los comentarios antes de exportar:**
   - No basta con ocultar las marcas de revisión o marcar los comentarios como *resueltos*. En Word, usar **Revisar → Aceptar → Aceptar todos los cambios y detener el seguimiento**, y **Revisar → Eliminar → Eliminar todos los comentarios del documento**.
2. **Ejecutar el Inspector de documento (*Document Inspector*) y limpiar metadatos:**
   - Ir a **Archivo → Información → Comprobar si hay problemas → Inspeccionar documento** y eliminar *Comentarios, revisiones, versiones y anotaciones*, así como *Propiedades del documento e información personal* (`docProps/core.xml`).
3. **Exportar la versión externa a PDF plano (sin comentarios ni metadatos) o copiar el texto limpio a un archivo nuevo** cuando el destinatario no requiera editar el `.docx`.

### Controles adicionales de defensa en profundidad

4. **Nunca anotar credenciales ni códigos de depósito dentro de documentos de trabajo** que luego se envían a externos; rotar de inmediato el código de depósito `VDP{lote8_f06_shfwv9lm5xcjvh}`.
5. **Verificación previa al envío:** comprobar en un visor limpio o inspeccionando el `.docx` como ZIP que no existan `word/comments.xml` ni etiquetas `<w:del>` / `<w:ins>` antes de adjuntarlo al correo.

---

## Referencias

- **CWE-200:** *Exposure of Sensitive Information to an Unauthorized Actor*
- **CWE-1236 / CWE-459:** *Incomplete Cleanup* (datos residuales no purgados en archivo exportado)
