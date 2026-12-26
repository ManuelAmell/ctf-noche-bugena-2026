# Reto 61 · FORENSE · «La noche de la marimba: Foto Currulao» (46 pts) — Reporte #285

- **Evento:** CTF Noche Bug-ena de VDP.DO · Grupo AREPATECH
- **Reto / cid:** 61 / 83 (FORENSE, 46 pts)
- **Reporte:** #285 · REPORTE ACEPTADO · EXCELENTE (100 %)
- **Enviado por:** Daniel (@nosedimetuxd) · 23 dic 2026, 02:26:43 GMT-5
- **Estado:** Resuelto por el grupo (puntos canjeados)

> **Veredicto de Meow-Meow:** Buen trabajo: identifican la miniatura incrustada en los metadatos, la extraen con un comando reproducible y leen de ella el código del cartel, explicando por qué la imagen publicada no lo mostraba. El impacto y la remediación están bien planteados, con el cambio del código y la limpieza de metadatos en toda la galería. Como mejora menor, el modelo de cámara y las fechas no son el riesgo real; conviene centrar el impacto en la miniatura y el código de la puerta.

---
# La noche de la marimba: Foto Currulao

## Resumen

Aunque la fotógrafa recortó la imagen principal de `tarima-muelle.jpg` para que solo se viera la tarima (y borró el archivo original), **no bastó** porque el programa de edición (`Revelado Currulao 3.1`) **conservó intactos los metadatos EXIF (`APP1`) sin actualizar ni eliminar la miniatura incrustada (`ThumbnailImage` / `IFD1`)**. Como resultado, el archivo publicado en la galería contiene dentro del bloque EXIF (desplazamiento `576` a `62810`, `62.236` bytes) una copia JPEG de la escena original sin recortar, donde aparece el cartel completo de la «BODEGA DE EQUIPOS» con el código de la puerta: **`VDP{lote8_f05_kgxzvushp2qsy5}`**.

## Pasos para reproducir

Base: archivo `tarima-muelle.jpg` (`331.230` bytes) extraído de `f05-jugador.zip`.

1. Inspeccionar la imagen principal `tarima-muelle.jpg`: muestra únicamente la tarima con la marimba y tambores (sin cartel visible).
2. Revisar la cabecera EXIF (`APP1`) del archivo, donde constan `Marea M2`, `Revelado Currulao 3.1`, fecha original `2026:12:19 17:52:08` y fecha de edición `2026:12:20 09:14:31`, además de una segunda cabecera JPEG (`FF D8 FF`) incrustada en el desplazamiento `576`.
3. Extraer la miniatura EXIF incrustada con Python (o `exiftool -b -ThumbnailImage tarima-muelle.jpg > thumb.jpg`):
  ```sh
  python3 -c '
  d = open("tarima-muelle.jpg", "rb").read()
  i = d.find(b"\xff\xd8\xff", 2)
  j = d.find(b"\xff\xd9", i)
  open("thumb.jpg", "wb").write(d[i:j+2])
  '
  ```

4. Abrir `thumb.jpg` (`62.236` bytes): muestra la toma original completa sin recorte, con una palmera y el cartel **«BODEGA DE EQUIPOS»** a la derecha de la tarima, donde se lee literalmente:
  ```text
  Código de la puerta:
  VDP{lote8_f05_
  kgxzvushp2qsy5}
  ```

Leído de corrido y sin espacios: **`VDP{lote8_f05_kgxzvushp2qsy5}`**.

## Impacto

- **Exposición pública de credencial física**: cualquier persona que descargue `tarima-muelle.jpg` desde la galería del estudio puede recuperar la miniatura original sin recorte y obtener el código de la puerta de la bodega, permitiendo ingresar sin forzar la cerradura y sustraer equipos (como los dos amplificadores).
- **Fuga de metadatos**: también quedan expuestos el modelo de cámara, software y fechas de captura y edición.

## Remediación sugerida

- **Causa principal (eliminación de metadatos y miniaturas EXIF antes de publicar)**:
  1. Al exportar o antes de subir una imagen recortada a la galería, eliminar completamente los segmentos EXIF/IPTC/XMP y cualquier miniatura incrustada (por ejemplo con `exiftool -all= tarima-muelle.jpg`, o re-exportando solo los píxeles recortados sin metadatos).
  2. Configurar la propia plataforma/galería del estudio para que elimine automáticamente los bloques EXIF al recibir cualquier imagen subida.

- **Refuerzo operativo**: cambiar de inmediato el código de la puerta de la bodega y evitar dejar carteles con códigos visibles durante montajes o sesiones fotográficas.

## Referencias

- CWE-212: Improper Removal of Sensitive Information Before Storage or Transfer.
- CWE-200: Exposure of Sensitive Information to an Unauthorized Actor.
