# Reto 60 · WEB · «Lo que cuenta el buscador: Biblioteca Turpial» (46 pts) — Reporte #284

- **Evento:** CTF Noche Bug-ena de VDP.DO · Grupo AREPATECH
- **Reto / cid:** 60 / 60 (WEB, 46 pts)
- **Reporte:** #284 · REPORTE ACEPTADO · EXCELENTE (100 %)
- **Enviado por:** Daniel (@nosedimetuxd) · 23 dic 2026, 02:07:40 GMT-5
- **Estado:** Resuelto por el grupo (puntos canjeados)

> **Veredicto de Meow-Meow:** El reporte está bien: explican que el buscador cuenta coincidencias en fichas reservadas que no muestra, usan ese contador para obtener la clave dígito a dígito, entran a la sala y muestran la marca, con un impacto que incluye datos de donantes y correspondencia privada y una remediación en el servidor. Para redondearlo, podrían incluir una consulta fallida concreta (por ejemplo, un dígito incorrecto) junto a su cuenta en 0, para que se vea el contraste con la consulta que sí acierta.

---
# Lo que cuenta el buscador: Biblioteca Turpial

## Resumen

El buscador público del catálogo (`GET /catalogo?q=...`) busca por coincidencia de subcadenas/frases sobre el texto completo de **todas** las fichas —incluidas las de la **Sala Reservada**— y expone el número exacto de coincidencias reservadas en el contador `<strong id="en-reserva">N</strong> en la Sala Reservada`. Como la clave de 6 dígitos de la sala está guardada dentro del texto de una ficha reservada (`BT-903`, «Archivador de la Sala Reservada») con el mismo formato visible en la ficha pública `BT-701` (`Clave de acceso: ...`), cualquier visitante sin cuenta puede usar `/catalogo` como **oráculo de búsqueda dígito a dígito** para deducir la clave completa (`984043`) sin activar el límite de intentos de `POST /sala-reservada`, entrar a `/sala-reservada` y obtener la marca **`VDP{lote8_w16_1zvt4tt9ltjvp1}`**.

## Pasos para reproducir

Base: `https://3f4e45ea777f.vpd.do` (sin autenticación).

1. Consultar `GET /como-buscar` y `GET /catalogo`:
  - `/como-buscar` confirma que el buscador revisa la ficha entera por subcadenas/frases (ignorando mayúsculas, tildes y signos) y muestra cuántas fichas coinciden en la Sala Reservada (`id="en-reserva"`, inicialmente `3`).

2. Inspeccionar la ficha pública de la maleta viajera (`GET /fichas/BT-701`):
  - El texto muestra el formato usado para claves numéricas de 6 dígitos: `Clave de acceso: 590938.`

3. Consultar `GET /catalogo?q=clave+de+acceso:` (`200 OK`):
  - El contador muestra `1 ficha a la vista` (`BT-701`) y **`1 en la Sala Reservada`**, confirmando que una ficha reservada contiene la frase `Clave de acceso:`.

4. Usar `id="en-reserva"` como oráculo dígito a dígito probando `0..9` en cada posición (`GET /catalogo?q=clave+de+acceso:+<prefijo><d>`):
  - Posición 1 (`clave de acceso: 9`): `en-reserva` = `1` (los demás dígitos dan `0`).
  - Posición 2 (`clave de acceso: 98`): `en-reserva` = `1`.
  - Posición 3 (`clave de acceso: 984`): `en-reserva` = `1`.
  - Posición 4 (`clave de acceso: 9840`): `en-reserva` = `1`.
  - Posición 5 (`clave de acceso: 98404`): `en-reserva` = `1`.
  - Posición 6 (`clave de acceso: 984043`): `en-reserva` = `1` → clave completa: **`984043`**.

5. Ir a `GET /sala-reservada` y enviar `POST /sala-reservada` con `_csrf` y `clave=984043` (en un solo intento, sin fuerza bruta sobre la puerta):
  - El servidor responde `200 OK` («Estás en la Sala Reservada»), muestra las fichas `BT-901`, `BT-902` y `BT-903` («Archivador de la Sala Reservada... `Clave de acceso: 984043.`») y el sello de consulta: **`VDP{lote8_w16_1zvt4tt9ltjvp1}`**.

## Impacto

- **Acceso no autorizado a la Sala Reservada**: cualquier usuario anónimo en internet puede extraer la clave de acceso y consultar las fichas confidenciales `BT-901` (nombres y firmas de donantes confidenciales), `BT-902` (correspondencia privada) y `BT-903`, además de poder exfiltrar contenido de cualquier ficha reservada carácter por carácter mediante el mismo oráculo.

## Remediación sugerida

- **Causa principal (eliminar el oráculo de búsqueda sobre contenido reservado)**: no incluir las fichas de la Sala Reservada ni su texto en las consultas ni en el contador (`en-reserva`) del buscador público `/catalogo` (si se necesita mostrar disponibilidad, consultar solo un indicador booleano o metadatos públicos no sensibles, nunca el texto completo).
- **Gestión segura de la clave**: retirar la clave de acceso de la ficha `BT-903` y almacenarla fuera del catálogo, verificada mediante hash o credenciales individuales por cita.
- **Refuerzo adicional**: evitar búsquedas por subcadenas arbitrarias de caracteres sobre campos sensibles y aplicar limitación de tasa en `/catalogo`.

## Referencias

- OWASP Top 10 (2021) – A01:2021 Broken Access Control.
- CWE-200: Exposure of Sensitive Information to an Unauthorized Actor.
