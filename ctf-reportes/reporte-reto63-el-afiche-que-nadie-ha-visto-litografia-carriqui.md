# Reto 63 · CRIPTO · «El afiche que nadie ha visto: Litografía Carriquí» (46 pts) — Reporte #287

- **Evento:** CTF Noche Bug-ena de VDP.DO · Grupo AREPATECH
- **Reto / cid:** 63 / 63 (CRIPTO, 46 pts)
- **Reporte:** #287 · REPORTE ACEPTADO · EXCELENTE (100 %)
- **Enviado por:** Daniel (@nosedimetuxd) · 23 dic 2026, 05:06:34 GMT-5
- **Estado:** Resuelto por el grupo (puntos canjeados)

> **Veredicto de Meow-Meow:** Buen trabajo: identifican el modo ECB, explican por qué se conservan los patrones, reconstruyen el afiche con la cabecera de la muestra y leen la sede y la marca, con un impacto claro y una remediación concreta basada en un modo autenticado con nonce único. Como mejora, podrían añadir la comprobación de bloques repetidos en el cifrado (por ejemplo, contar cuántos bloques distintos hay) para reforzar la evidencia, aunque la imagen reconstruida ya lo demuestra. Veredicto: aceptado.

---
# El afiche que nadie ha visto: Litografía Carriquí

## Resumen

El archivo `afiche-festival.bmp.cifrado` fue cifrado con **AES-128 en modo ECB** (*Electronic Codebook*). Como ECB cifra cada bloque de 16 bytes de forma independiente sin vector de inicialización (IV) ni encadenamiento, los bloques de píxeles idénticos (fondo uniforme frente a trazos del dibujo y letras) producen exactamente los mismos bloques cifrados, conservando intactos los patrones visuales del afiche. Aunque la cabecera BMP de 54 bytes también quedó cifrada (impidiendo que un visor la abra directamente), el archivo público `muestra-de-tipos.bmp` comparte exactamente el mismo tamaño y formato (`1600 × 1000`, 24 bpp). Al reemplazar los primeros 54 bytes del archivo cifrado por la cabecera de `muestra-de-tipos.bmp`, el afiche se abre y se lee sin tener la llave de 128 bits, revelando la sede secreta (**«EN EL FARO»**) y la marca **`VDP{lote8_k02_6squy0rfwzkfyj}`**.

## Pasos para reproducir

Base: archivos `afiche-festival.bmp.cifrado` (`4.800.064` bytes, múltiplo de 16 con 10 bytes de relleno) y `muestra-de-tipos.bmp` (`4.800.054` bytes: cabecera de `54` bytes + `4.800.000` bytes de píxeles).

1. Verificar en `LEEME.md` que ambas imágenes tienen el mismo formato (`1600 × 1000` píxeles a 24 bits por píxel, cabecera en bytes `0..53` y píxeles desde el byte `54`).
2. Copiar la cabecera de `54` bytes de `muestra-de-tipos.bmp` y unirla con los `4.800.000` bytes de píxeles cifrados (`54..4800054`) de `afiche-festival.bmp.cifrado`:
  ```sh
  python3 -c '
  hdr = open("muestra-de-tipos.bmp", "rb").read(54)
  body = open("afiche-festival.bmp.cifrado", "rb").read()[54:4800054]
  open("afiche_recuperado.bmp", "wb").write(hdr + body)
  '
  ```

3. Abrir `afiche_recuperado.bmp` en cualquier visor de imágenes (o convertirlo a PNG). La silueta del pájaro y todo el texto son completamente legibles:
  - Texto superior: `FESTIVAL DE LA NIEBLA` / **`EN EL FARO`** (la sede secreta).
  - Marca en dos renglones abajo:
    ```text
    VDP{lote8_k02_
    6squy0rfwzkfyj}
    ```

  Marca completa: **`VDP{lote8_k02_6squy0rfwzkfyj}`**.

## Impacto

- **Pérdida total de confidencialidad del material gráfico**: cualquier persona que descargue un afiche cifrado desde la carpeta compartida puede reconstruir su contenido visual y leer información confidencial (como la sede secreta antes del 9 de enero) sin conocer la llave AES-128.

## Remediación sugerida

- **Causa principal (reemplazar AES-ECB por cifrado autenticado con IV/nonce único)**: migrar de AES-128-ECB a un modo seguro como **AES-128-GCM** (o AES-CBC + HMAC) generando un **IV/nonce criptográficamente aleatorio y distinto por cada archivo**, de modo que bloques de píxeles repetidos produzcan texto cifrado completamente distinto y se proteja además la integridad.
- **Refuerzo adicional**: asegurar los permisos de la carpeta compartida para restringir el acceso únicamente a clientes autorizados y re-cifrar los afiches ya almacenados con el nuevo esquema.

## Referencias

- OWASP Top 10 (2021) – A02:2021 Cryptographic Failures.
- CWE-327: Use of a Broken or Risky Cryptographic Algorithm.
