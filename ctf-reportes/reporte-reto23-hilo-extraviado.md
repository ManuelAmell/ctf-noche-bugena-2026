# Reporte — Reto 23 (Forense) · Hilo extraviado

**Flag:** `VDP{h3br4_p4r735_0rd3n_un1d0}`

## 1. Resumen
La captura `hilo-extraviado.pcap` contiene dos conversaciones TCP entremezcladas sobre el mismo enlace. Una es señuelo (`HILO=prueba-00`) y la otra (`HILO=acta-07`) transporta, fragmentado y desordenado, un comprobante dividido en 6 piezas. Siguiendo el hilo correcto y aplicando el criterio de orden que el propio tráfico declara, se reconstruye la marca `VDP{h3br4_p4r735_0rd3n_un1d0}`.

## 2. Pasos para reproducir
1. Abrir la captura con un lector de pcap (Wireshark / tshark / tcpdump). También basta extraer las cargas ASCII:
   `strings hilo-extraviado.pcap | grep -E 'HILO=|DATA='`
2. Se observan dos hilos, identificados por el campo `HILO=` de cada mensaje de aplicación:
   - `HILO=prueba-00` → un único mensaje `ID=01|DATA=NO_ES_LA_PISTA`, respondido con `RECIBIDO prueba-00`.
   - `HILO=acta-07` → un mensaje de control y 6 fragmentos de datos, respondido con `RECIBIDO acta-07:06`.
3. **Conversación elegida:** `acta-07`. **Por qué se descarta la otra:** `prueba-00` es un hilo de prueba de una sola pieza cuyo contenido es literalmente `NO_ES_LA_PISTA`; no forma un comprobante ni tiene mensaje de control de partes.
4. **Criterio de orden:** el propio hilo lo declara en su cabecera de control:
   `HILO=acta-07|PARTES=06|ORDEN=ID_ASC` → son 6 partes y se ordenan por `ID` ascendente.
5. Fragmentos de `acta-07` ordenados por `ID` y su `DATA`:

   | ID | DATA |
   |----|----------|
   | 01 | `VDP{` |
   | 02 | `h3br4` |
   | 03 | `_p4r735_` |
   | 04 | `0rd3n_` |
   | 05 | `un1d0` |
   | 06 | `}` |

6. Concatenando `DATA` en ese orden:
   `VDP{` + `h3br4` + `_p4r735_` + `0rd3n_` + `un1d0` + `}` = **`VDP{h3br4_p4r735_0rd3n_un1d0}`**

## 3. Impacto
La captura de diagnóstico circuló con información de un comprobante en claro (sin cifrar) sobre el enlace interno. Cualquiera con acceso a la captura —o capacidad de interceptar el enlace— puede reconstruir el comprobante siguiendo el campo de hilo y el orden declarado, pese a que las piezas viajan fragmentadas y entremezcladas con otro tráfico. El entremezclado no aporta confidencialidad: es seguridad por oscuridad.

## 4. Remediación sugerida
- Transportar los comprobantes sobre un canal cifrado (TLS) en lugar de texto plano, también en enlaces "internos".
- No conservar ni compartir capturas de diagnóstico que incluyan datos de comprobantes; si se requieren para soporte, anonimizar/redactar las cargas antes de archivarlas.
- No depender del entremezclado de conversaciones ni de la fragmentación como medida de protección: no es confidencialidad.

## 5. Referencias (opcional)
- OWASP — Sensitive Data Exposure / Cryptographic Failures: https://owasp.org/Top10/A02_2021-Cryptographic_Failures/
- CWE-319: Cleartext Transmission of Sensitive Information: https://cwe.mitre.org/data/definitions/319.html
