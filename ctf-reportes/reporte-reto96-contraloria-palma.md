# Exposición de información reservada por censura visual superficial en PDF (`informe-2026-14-publico.pdf`) — Contraloría Palma

**Flag / Sello del expediente:** `VDP{lote8_f02_raqook8y6ycfs4}`

## Resumen

La oficina de publicaciones de la Contraloría Palma intentó censurar datos reservados en `informe-2026-14-publico.pdf` (3 páginas) dibujando **rectángulos negros encima del texto** sin aplicar una redacción destructiva real (*redaction*). En el PDF, las cadenas de texto originales permanecen intactas en el flujo de contenido debajo de las barras negras.

Al copiar el texto o extraerlo con cualquier visor o lector PDF (`pdftotext`, selección de texto o `pypdf`), todo el contenido supuestamente oculto se lee en claro: identidad y correo de la denunciante, nombres de entrevistados, montos de negociación, fecha y hora de la visita sorpresa, y los cinco tramos del sello del expediente (`VDP{lote8_f02_raqook8y6ycfs4}`).

---

## Pasos para reproducir

### 1. Contraste explícito: visualización gráfica vs. extracción de texto del PDF

- **Visualización gráfica:** al abrir `informe-2026-14-publico.pdf` como imagen, las áreas sensibles aparecen cubiertas por rectángulos negros opacos.
- **Extracción de texto subyacente:** al seleccionar todo el texto (`Ctrl+A`, `Ctrl+C`) o extraer la capa de texto del PDF (`pdftotext informe-2026-14-publico.pdf -` o lector PDF), el texto debajo de cada barra negra se extrae completo sin alteración.

### 2. Información reservada expuesta y reconstrucción del sello (tramos 1 al 5)

1. **Página 1:**
   - **Denunciante:** `Rosalba Quintanar Ovejo, auxiliar de almacén` (`r.quintanar@almacen-palma.example`).
   - **Cifras de negociación:** valor pagado de más `48.600.000 pesos`, acuerdo aceptable desde `39.000.000 pesos`.
   - **Tramo 1 de 5** (`Delfina Carrascal`, reserva 7): `VDP`
   - **Tramo 3 de 5** (`Aurelio Menguante`, reserva 4): `8_f02_ra`
2. **Página 2:**
   - **Personas entrevistadas:** `Evelio Sandoval Pita, conductor` (Entrevista A), `Nubia Arrieta Colmenar, contadora` (Entrevista B), `Tobías Luna Garcés, jefe de almacén` (Entrevista C, indicando que se repetirá en enero por contradicción).
   - **Visita sorpresa:** `martes 12 de enero de 2027 a las 6:30 a. m.`
   - **Tramo 2 de 5** (`Maruja Villalobos`, reserva 15): `{lote`
   - **Tramo 5 de 5** (`Ismael Trespalacios`, reserva 13): `6ycfs4}`
3. **Página 3:**
   - **Tramo 4 de 5** (`Hernando Bocanegra`, reserva 16): `qook8y`

Ordenando del tramo 1 al tramo 5 sin espacios:
`VDP` + `{lote` + `8_f02_ra` + `qook8y` + `6ycfs4}` = `VDP{lote8_f02_raqook8y6ycfs4}`.

---

## Impacto

- **Riesgo directo para la denunciante y testigos:** quedó expuesto el nombre completo, cargo y correo de la denunciante (`Rosalba Quintanar Ovejo`) y de los tres testigos que solicitaron reserva, exponiéndolos a represalias.
- **Frustración de la auditoría y negociación:** los implicados conocen la contradicción de `Tobías Luna Garcés`, el piso mínimo de devolución (`39.000.000` pesos) y la fecha/hora exacta de la visita sorpresa (`12 de enero de 2027 a las 6:30 a. m.`).
- **Acceso al expediente original completo:** con el sello `VDP{lote8_f02_raqook8y6ycfs4}` se puede solicitar el original completo.

---

## Remediación sugerida

### Corrección de la causa raíz

1. **Aplicar redacción destructiva real (*True PDF Redaction*), nunca rectángulos visuales:**
   - Usar herramientas dedicadas de censura de PDF (por ejemplo, *Redact* en Adobe Acrobat Pro o LibreOffice/Ghostscript con eliminación de glifos) que **eliminen permanentemente los caracteres y objetos de texto subyacentes** del flujo del PDF antes de dibujar el recuadro negro.
   - Si no se dispone de herramienta de redacción destructiva, **omitir el texto sensible desde el documento fuente** (reemplazarlo por `[RESERVADO]` antes de generar el PDF) o rasterizar las páginas censuradas a imagen plana sin capa OCR/texto y sin metadatos.
2. **Validar el PDF antes de publicarlo:** ejecutar `pdftotext informe-publico.pdf -` o intentar seleccionar texto sobre las áreas negras para confirmar que el texto reservado no existe en el archivo.

### Controles adicionales de defensa en profundidad

3. **Retirar de inmediato el PDF publicado** (y limpiar cachés/buscadores), **rotar el sello del expediente** (`VDP{lote8_f02_raqook8y6ycfs4}`), **reprogramar la visita sorpresa** y activar medidas de protección para la denunciante y testigos.

---

## Referencias

- **CWE-200:** *Exposure of Sensitive Information to an Unauthorized Actor*
- **CWE-459:** *Incomplete Cleanup*
