# COLA DE ENVÍOS — operador Brave (@manuel_amell / AREPATECH)

Rol actual (aprobado vía orchestration, dispatch msg_81364a407fe3 ~10:35): yo opero Brave en
exclusiva (descargas, máquinas, subir .md de Codex, canjear flags). Codex audita y redacta
reportes de Reto 17/18/19 y de los retos con máquina en paralelo.

## Cómo subo un reporte cuando Codex lo deja listo
1. Codex deja el .md en /home/amell/Downloads/ (y copia en ctf-reportes/).
2. Navego a https://ctf.vdp.do/vdp/challenges/<id>/report (una sola pestaña Brave).
3. Subo el .md con file_upload al input `ref` del file-input; verifico que el textarea se llenó.
4. (Si el reto pide flag junto al reporte: relleno el campo "Flag" antes de enviar.)
5. Clic "Enviar reporte" → espero veredicto Meow-Meow (~20–60s).
6. Si ACEPTADO: copio la flag de puntaje mostrada → la pego en score-input → "Enviar" → confirmo pts.
   Si DEVUELTO con observaciones: aviso a Codex para corregir y reenviar.

## Estado por reto
### Ya ACEPTADOS y canjeados (hechos por mí antes del cambio de rol)
- Reto 20 Brisa Wallet (ch21) — 272 pts — report #95 ✅
- Reto 23 Hilo extraviado (ch24) — 82 pts — report #96 ✅
- Reto 21 Costa Guía (ch22) — 328 pts — report #98 ✅
- Reto 22 Índigo Archivo (ch23) — 328 pts — report #99 ✅
- Reto 07 Pliego Documentos (ch8) — 204 pts — report #101 ✅
- Reto 08 Arco Facturación (ch9) — 238 pts — report #102 ✅

### En cola — esperando reporte de Codex (NO subir hasta que avise "reporte listo")
- [x] Reto 17 Ceiba Gestión → /vdp/challenges/18/report — aceptado, resuelto
- [x] Reto 18 Nube Clara → /vdp/challenges/19/report — aceptado, resuelto
- [x] Reto 19 Faro Accesos → /vdp/challenges/20/report — aceptado; flag de puntaje enviada (ch20 resuelto)
- [x] Reto 24 Portería de Señales → /vdp/challenges/25/report — flag `VDP{53n4l_s4lud0_4l70}`; aceptado 80%; flag de puntaje `VDP{53n4l_s4lud0_4l70_om67avsfbuig8jxmii4uxmv7qq65}` enviada (11:20) → resuelto
- [x] Reto 05 Vía Sur → /vdp/challenges/6/report — flag `VDP{gu14_r3m173_4ud170r14}`; aceptado 100%; flag de puntaje `VDP{gu14_r3m173_4ud170r14_0k2a4omlx16qb0cahc9yqa9g}` enviada → resuelto
- [x] Reto 06 Nido Talento → /vdp/challenges/7/report — flag `VDP{73rn4_c13rr3_4pr0b4d0}`; aceptado 100%; flag de puntaje `VDP{73rn4_c13rr3_4pr0b4d0_7sbi03lkd1y9ftwi8x2ow3rj}` enviada → resuelto

## Descargado y listo para Codex
- reto17-ceiba/ (repo + enunciado.md), reto18-nubeclara/ (repo + enunciado.md),
  reto19-faro/ (repo Swift + enunciado.md)  — en ctf-work/descargas/
- reto05-viasur/ y reto06-nido/: openapi.yaml + colección Postman — en ctf-work/descargas/

## Máquinas prendidas (3 de 3 — el máximo) ~10:39, 60 min
- Reto 24: terminal web https://187974d5b22e.vpd.do/  (trae nmap/nc)
- Reto 05: base API c37274a2641b.vpd.do
- Reto 06: base API af4e44a6c0a3.vpd.do
Detalle completo: ctf-work/maquinas-lote2a.md. (Se apagan solas en ~60 min / al resolver /
11pm Colombia. Si expiran, re-prender; las direcciones cambiarán.)

## Estado del turno
Hechos los 3 pasos del dispatch. PAUSA a la espera del aviso de Codex con reportes listos.

## Cierre Lote 2A (11:21)
- Los 6 retos de la cola (17,18,19,24,05,06) quedaron ACEPTADOS; en 24,05,06 ya se canjeó la flag de puntaje y la plataforma marca resuelto.
- Máquinas del lote 2A: apagadas (se apagan al resolver/enviar reporte).
- Pendientes: API 09–12 (ch10–13) y Web 02,03,04,13–16 (ch3–5,14–17).
