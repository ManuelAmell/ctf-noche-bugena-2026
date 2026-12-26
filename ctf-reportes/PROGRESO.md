## Actualización de recta final — 24 dic 2026, hora Colombia

- Quedan **10 retos por publicar**: uno cada 5 minutos desde las **9:00 hasta las 9:45 a. m.**
- Cada uno mostrará «1 pts», pero tendrá un valor real distinto ya fijado; los valores se revelarán con el ranking final a las **10:00 a. m.** No usar el puntaje visible para priorizar este lote.
- Cuenta todo reporte enviado **antes de las 10:00 a. m.** que sea aceptado, aunque el veredicto llegue después. Comprobar antes de enviar que Daniel no haya enviado el mismo reto.
- Última comprobación del 23 dic: **82/82 retos publicados resueltos**, 8.497 puntos, primer puesto y 0 en revisión. Esto no incluye los retos aún no publicados. Vigilancia de Orca activa cada 5 minutos.
- Esta actualización prevalece sobre las cifras y previsiones anteriores de este documento.

# Progreso CTF Noche Bug-ena (ctf.vdp.do) — grupo AREPATECH / @manuel_amell

Sesión 2026-12-20. Flujo por reto: abrir challenge → descargar/analizar en
`ctf-work/` → escribir reporte en `~/Downloads/` (copia en `ctf-reportes/`) →
subir .md con file_upload en `/vdp/challenges/<id>/report` → esperar veredicto
Meow-Meow → enviar flag de puntaje (score-input). Una sola pestaña Brave.

## Aceptados y puntos canjeados
- [x] Reto 01 — Aura Consultorios (ya estaba, sesión previa)
- [x] Reto 20 — Brisa Wallet (ch21) — IDOR local — 272 pts — report #95
- [x] Reto 23 — Hilo extraviado (ch24) — forense pcap — 82 pts — report #96
- [x] Reto 21 — Costa Guía (ch22) — WebView exportada + JS bridge — 328 pts — #98
- [x] Reto 22 — Índigo Archivo (ch23) — clave XOR embebida en APK — 328 pts — #99
- [x] Reto 07 — Pliego Documentos (ch8) — path traversal plantilla — 204 pts — #101
- [x] Reto 08 — Arco Facturación (ch9) — contingencia sin firma → asiento aceptado — 238 pts — #102

**Puntos canjeados esta sesión: 272+82+328+328+204+238 = 1452 pts (6 retos).**

## CAMBIO DE ROL (~10:35, orchestration dispatch msg_81364a407fe3)
Yo paso a ser operador EXCLUSIVO de Brave (descargas, máquinas, subir .md de Codex, canjear flags).
Codex audita y redacta reportes de 17/18/19 y de los retos con máquina en paralelo.
Cola de envíos y detalle: ctf-reportes/COLA-ENVIOS.md ; máquinas: ctf-work/maquinas-lote2a.md.

## Pendientes Fase 2 (código, offline) — descargados; los audita Codex
- [x] Reto 17 — Ceiba Gestión (ch18) — 328 — reporte aceptado, resuelto
- [x] Reto 18 — Nube Clara Datos (ch19) — 328 — reporte aceptado, resuelto
- [x] Reto 19 — Faro Accesos (ch20, Swift) — 328 — reporte aceptado; flag de puntaje `VDP{p4s3_f1rm4_t0rn1qu3t3_j9mg0xijpe33x8idq5xkhgpe}` enviada (272 pts)

## Fase 3 Lote 2A — máquinas PRENDIDAS (3/3) ~10:39, las audita Codex
- [x] Reto 24 Portería de Señales (ch25) — terminal https://187974d5b22e.vpd.do/ — resuelto (ver abajo)
- [x] Reto 05 Vía Sur (ch6) — API c37274a2641b.vpd.do — resuelto (flag de puntaje enviada)
- [x] Reto 06 Nido Talento (ch7) — API af4e44a6c0a3.vpd.do — resuelto (flag de puntaje enviada)

## Pendientes Fase 3 (con máquina)
- [x] Redes · Reto 24 (ch25) — resuelto: SSH señuelo 12012–12047 tcpwrapped; real 48719 (banner `OpenSSH_NocheBugena.VDPxBirdtur.HablaConmigo`); `printf 'HOLA\n' | nc 10.77.0.2 48719` → flag `VDP{53n4l_s4lud0_4l70}`; reporte aceptado (80%); flag de puntaje `VDP{53n4l_s4lud0_4l70_om67avsfbuig8jxmii4uxmv7qq65}` enviada → resuelto
- [x] API · Retos 05 (ch6) y 06 (ch7) resueltos; quedan 09,10,11,12 (ch10,11,12,13)
- [ ] Web · Retos 02,03,04,13,14,15,16 (ch3,4,5,14,15,16,17)
  - Ojo: si Web exige crear cuenta/contraseña en formulario → clave prueba
    `2sLgNiFgj5r7mWwJZhst` (pedir al usuario pegarla; no frenar el resto).

## Notas
- Puntaje es dinámico (baja según nº de grupos que resuelven); se canjea menos que el nominal.
- nmap/nc ausentes; jadx/unzip/curl/python3/wl-copy presentes.

## Fase 3 Lote 2A — resultados (cerrado)
- Reto 06 Nido Talento: BFLA en aprobación (analista aprobó NT-2026-0142) → flag `VDP{73rn4_c13rr3_4pr0b4d0}`; reporte aceptado 100%; flag de puntaje `VDP{73rn4_c13rr3_4pr0b4d0_7sbi03lkd1y9ftwi8x2ow3rj}` enviada → resuelto.
- Reto 05 Vía Sur: IDOR en `/v1/envios/{guia}/comprobante?perspectiva=destinatario` (nota interna referencia VS-2026-4829173) → flag `VDP{gu14_r3m173_4ud170r14}`; reporte aceptado 100% (11:14); flag de puntaje `VDP{gu14_r3m173_4ud170r14_0k2a4omlx16qb0cahc9yqa9g}` enviada → resuelto.
- Reto 24 Portería de Señales: ver arriba; reporte aceptado 80% (11:20); resuelto.
- Reportes subidos totales: 13, aceptados 13.

## Sesión 2026-12-22 — lote nuevo (10:00)
- Reto 49 Vitrina: Mercado Totumo (cid 49, Web, 98 pts dinámicos) — resuelto por AREPATECH (primera sangre).
  - Fallo: recálculo inconsistente del cupón `TOTUMO40` al cambiar municipio de entrega de un pedido sin pagar (`POST /pedidos/MT-1045/entrega`): descuento pasa de `9600` (solo categoría Totumo) a `125600` (40 % del subtotal completo, incluida la caja de vitrina); total `311400 → 197400`; saldo `240000 → 42600`; flag `VDP{lote7_w14_0je090umjx1zho}`.
  - Reporte aceptado: **Excelente (100 %)** (enviado 22 dic 10:24) y flag de puntaje canjeada (98 pts). Copia: `ctf-reportes/reporte-reto49-vitrina-mercado-totumo.md`.
  - Trabajo repartido en 3 workers Orca (opencode `front` + Claude 4.8 `logica` y `ejecutor`, run `run_7c8e58707bac`); reporte pulido con evidencia HTTP exacta.
  - Total grupo: 47 reportes, 47 aceptados.

## Sesión 2026-12-22 — Reto 48: Dos llaves: Caja Yarumo (cid 50, Web)
- **Resuelto por AREPATECH** — reporte **#248** enviado 12:41:16, **Aceptado · Excelente (100 %)**; flag de puntaje `VDP{lote7_c01_efkongdftcy3qj_r1ozclnywt4b5gkusw5vg}` canjeada (**98 pts**).
- **Falla:** la **segunda firma** de la ceremonia (`POST /ceremonia/<id>/firma`) no revalida el campo oculto `acta` del cliente contra el acta de la ceremonia. Se abrió ceremonia corriente `AY-AH4NP` (permitida), 1ª firma Tesorería con `acta=AY-AH4NP`, 2ª firma Fiscalía con `acta=AY-4FFV9` (reservada, $480.000.000, solo Consejo) → la app **ejecutó `AY-4FFV9`** (constancia `C-BE4E34`, `data-abierta-con=AY-AH4NP`, Ejecutada, `data-marca=VDP{lote7_c01_efkongdftcy3qj}`); `AY-AH4NP` quedó Pendiente.
- **Pistas/claves:** mitades APNG decodificadas por segmentos (drift cambia cada 16 frames); clave de la ceremonia explotada `tesoreria=7CE7`, `fiscalia=H4T7`. Decodificador de apoyo Opus 5.6 en `opus56_decode.md`. H2 (acta en 1ª firma) rechazado: `"Esa firma no vale para esta ceremonia."`.
- **Orquestación:** run Orca `run_1448649544d5`: `front` (opencode, análisis), `logica` (Claude 4.8), `ejecutor` (Claude 4.8, explotación), apoyo `claude-opus-5-6` (decodificación) y `claude-sonnet-5-6`; Gemini Neon (`gemini-4-neon`) y Opus 5.5 fueron bloqueados/rechazaron por salvaguardas.
- Reporte: `ctf-reportes/reporte-reto48-dos-llaves-caja-yarumo.md` (+ copia loggerhead). Evidencia en `ctf-work/nuevo/reto-cid50/`.
- **Nuevo reto 49 · «Niebla: Puerto Bruma» (cid 51, Web)** apareció 12:45 aprox.; queda para Daniel (máquina ya prendida).
- Total grupo: **48 reportes, 48 aceptados · 7.362 pts · 1.º lugar**.

## Sesión 2026-12-22 — Reto 49: Niebla: Puerto Bruma (cid 51, Web)
- **Resuelto por AREPATECH** — reporte **#251** enviado 13:28:11, **Aceptado · Excelente (100 %)**; flag de puntaje `VDP{lote7_h01_7i5tj29tq9fpt1_azejdueyqst2hc7i8zmli}` canjeada (**98 pts**).
- **Flag del reto:** `VDP{lote7_h01_7i5tj29tq9fpt1}` (acta de liberación de `LB-8414`, 22/12 13:24:20).
- **Falla:** el pase del control de alerta (sesión, 90 s) **no está ligado a la operación**: se ganó el control (12 rondas × 5 s, 0 fallos) en la operación normal `LB-6654`, se capturó el formulario de firma (solo envía `_csrf`) y se envió `POST /operaciones/LB-8414/firmar` cambiando el id → `303 /patio`, `LB-8414` pasa a `liberada`, acta «Control superado para LB-6654 … Contenedor retenido liberado sin control de supervisión» + marca. `POST /operaciones/LB-8414/control` sí está bloqueado; `/firmar` no revalida retención ni correspondencia del pase. `GET /operaciones/LB-8414/acta` daba `409` antes de liberar.
- **Control de alerta (resuelto con visión rápida):** Sonnet 5.6 en `claude -p` (stream-json, proceso caliente ~0,8–2 s/imagen) + rejilla 3×3 (centro de celda) → 12/12 aciertos, 0 fallos. Práctica: 4/5 con Haiku, 5/5 con Sonnet; tesseract 0,5 s como apoyo.
- **Orquestación:** run Orca `run_d5fe034861d6`: `front` (opencode, análisis), `logica` (Claude 4.8), `ejecutor` (Claude 4.8); el envío se centralizó en el coordinador. Evidencia: `evidencia/acta_LB8414.html`, `FLAG.txt`; reporte `ctf-reportes/reporte-reto49-niebla-puerto-bruma.md`.
- **Nuevo reto 50 · «Contrapunto: Fonoteca Alborada» (cid 52, Web)** apareció 13:29 aprox.
- Total grupo: **49 reportes, 49 aceptados · 7.454 pts · 1.º lugar**.

## Sesión 2026-12-22 — Reto 50: Contrapunto: Fonoteca Alborada (cid 52, Web)
- **Resuelto por AREPATECH** — reporte **#252**, enviado **por Daniel (@nosedimetuxd)** 13:37:19, **Aceptado · Excelente (100 %)**; puntos del grupo (7554 pts, 1.º).
- **Flag del reto:** `VDP{lote7_h02_kg1czdhibh0yqh}` (pieza `RV-003` de la Colección reservada).
- **Falla:** la **prueba de escucha es personal** pero el servidor no liga el código aprobado a la cuenta: `curaduria` (que NO puede hacer pruebas: estación en calibración) abrió `/salas/reservada/abrir` con la prueba `AL-7PCW-6WEU` aprobada por `oyente` → sala reservada abierta con prueba ajena; `GET /escucha/AL-7PCW-6WEU` como curaduria da 404, pero `/salas/reservada/abrir` la aceptó. Dentro: Cinta 3 (RV-003) con `data-marca=VDP{lote7_h02_kg1czdhibh0yqh}`.
- **Nuestro lado (run Orca `run_d48da5411723`):** `front` (opencode, análisis), `logica` (Claude 4.8), `ejecutor` (Claude 4.8) — el ejecutor capturó la misma flag y evidencia (`evidencia/pieza_RV003_cur.html`, `FLAG.txt`, `analisis-frontend.md`); no se envió reporte duplicado porque Daniel ya lo había enviado (13:37).
- Total grupo: **50 reportes, 50 aceptados · 7.554 pts · 1.º lugar**.

## Sesión 2026-12-22 — Reto 51: Ronda nocturna: Museo Guadual (cid 53, Web)
- **Resuelto por AREPATECH** — reporte **#256**, enviado **por Daniel (@nosedimetuxd)** 15:14:16, **Aceptado · Bueno (80 %)**; flag de puntaje enviada. Grupo: 52/52 · 7.730 pts · 1.º.
- Nota: el reto 52 «Compás: Casa Tambora» (cid 54) → reporte **#259** de Daniel 16:07 (Excelente 100 %); el reto 53 «Sala de espera: Ventanilla Ceiba» (cid 55) → reporte **#253** de Daniel 14:12 (Excelente 100 %). Total grupo al cierre: **53/53 · 7.806 pts · 1.º**.
- **Falla (deducida por nuestro ejecutor):** el libro de guardia es un contador por hoja: en cada relevo se abre una hoja **en blanco** y luego se copian los ingresos; en la ventana con la hoja nueva sin copiar, un pase de visita ya gastado en galería se lee como «sin usos» y `POST /puertas/reserva` abriría la sala de reserva (la cámara/portería marca el ciclo de relevo ~29–38 s). Pista: libro de guardia renglón a renglón + portería en la cámara; códigos del libro enmascarados (`GU-••••-MKFH` abre reserva; `GU-••••-XK47`; `GU-JJXM-YPA6`).
- **Nuestro lado:** run Orca `run_d7590a0b4f13` (front opencode, logica y ejecutor Claude 4.8). El ejecutor llegó a la lógica y estaba pidiendo reset porque la copia daba 404; en realidad Daniel ya lo había enviado a las 15:14 y la máquina se apagó al resolverse. Workers detenidos sin enviar reporte (no duplicado).
- Total grupo: **52 reportes, 52 aceptados · 7.730 pts · 1.º lugar**.

## Sesión 2026-12-22 — retos 54 y 55 (tarde)
- **Reto 54 · Papel: Imprenta Doblez (cid 56, Web)** — reporte **#262** de Daniel (@nosedimetuxd) 17:05, **Aceptado · Excelente (100 %)**; flag de puntaje enviada.
- **Reto 55 · Relevo: Red Andén (cid 58, Web)** — reporte **#264** de Daniel (@nosedimetuxd) 18:06, **Aceptado · Bueno (80 %)**; flag de puntaje enviada. Nuestro flujo Orca (`run_bd4aba0d5d56`: front/logica/ejecutor) estaba trabajando cuando Daniel lo cerró; la copia se apagó al resolverse (404) y se detuvieron los workers sin duplicar.
- Total grupo: **55 reportes, 55 aceptados · 7.972 pts · 1.º lugar**.

## Sesión 2026-12-22 — Documentación del flujo de trabajo y respaldo
- Documentado estado actual (55/55 · 7.972 pts · 1.º · 0 en revisión), reglas anti-rechazo del CTF autorizado y flujo principal en `~/.ecc-shared/CTF-NOCHE-BUGENA.md`, `~/.ecc-shared/ECC.md` (AGENTS.md de cmdc/opencode/agy/Codex), `~/.claude/CLAUDE.md` y `AGENTS.md`/`CLAUDE.md` del proyecto CVT.
- Flujo principal: Command Code coordina; Orca lanza 3 workers por reto (`front`=opencode, `logica`=Claude, `ejecutor`=Claude); Codex y agy como refuerzo/segunda opinión; envíos y flags centralizados en el coordinador; verificar antes de enviar que Daniel no haya resuelto.
- Cadena de respaldo por cuota: **Claude → Codex → agy → Command Code → opencode** (con relevo del coordinador y `notas-relevo.md` + `PROGRESO.md` como estado en disco).

## Sesión 2026-12-22 — Reto 55: Jeroglífico: Archivo Caracolí (cid 57, API)
- **Resuelto por AREPATECH** — reporte **#268** enviado **por Daniel (@nosedimetuxd)** 19:06, **Aceptado · Excelente (100 %)**; total grupo **56/56 · 7.992 pts · 1.º · 0 en revisión**.
- `fetch_new.py` detectó 0 retos sin resolver (el reto ya venía resuelto por Daniel); no se lanzaron workers ni se envió reporte (sin duplicar). Nota de numeración actual en el listado: Reto 55 = Jeroglífico (cid 57) y Reto 56 = Relevo: Red Andén (cid 58).
- **Aviso oficial 22 dic (recta final):** eliminada la restricción de horario nocturno (máquinas 24 h) y se publicarán **40 retos nuevos** progresivos hasta el 24 dic 10:00 AM. Instrucción del usuario: vigilancia cada 5 min sin descanso, tomar automáticamente todo reto sin resolver sin pedir permisos y no dejar nada en blanco hasta nuevo aviso.
- **Preferencias del usuario (22 dic):** priorizar los retos nuevos de mayor a menor número (últimos primero) y los de más puntos, con ayuda de Claude; para agy usar `gemini-4-hydrogen` (normal) y `gemini-4-neon` (medium); añadir revisiones periódicas frecuentes (~30–60 s) de permisos/preguntas de los workers para que nada quede colgado y ser rápido.
- **Formato de tabla:** cada vez que se resuelva un reto (Daniel o nosotros), entregar tabla detallada de retos de hoy + debajo resumen por categoría (Total / Resueltos / Faltan) y totales del grupo.
- **Preparación para los retos de mañana (22 dic):** cron **durable `9b6778a6`** cada 5 min activo (persiste reinicios, apunta a `~/.ctf-vdp/`); copia persistente de helpers/estado/cookies en `~/.ctf-vdp/` probada (`fetch_new.py` OK); `prep_reto.py` probado en seco (genera 3 tareas + specs con `ecc-spec` y con `--launch` crea Run y lanza los 3 workers); Orca runtime `ready`, agentes `claude` y `opencode` disponibles; 0 retos sin resolver; sin workers colgados.

## Sesión 2026-12-23 — retos 57–66 (madrugada; los resolvió Daniel)
- **Grupo AREPATECH:** **66/66 retos resueltos · 8.443 pts · 1.º lugar · 0 en revisión** (total 66 tras la publicación de 10 retos nuevos anoche).
- **Los 10 retos nuevos (retos 57–66) los resolvió Daniel (@nosedimetuxd)** en la madrugada, con reportes **#281–#299** todos **Aceptados** (9 Excelente 100 %, 1 Bueno 80 %). Nuestro lado no duplicó: `fetch_new.py` dio 0 pendientes y no se lanzaron workers.
- **Último reporte:** #299 · Reto 66 «Modo maestro: Torno Bandola» (cid 88, Reversing) · Daniel · 07:20 · Excelente 100 %.
- **Pendientes:** ninguno. Faltan por publicar **30 de los 40 retos nuevos** anunciados (aviso oficial 22 dic), progresivamente hasta el 24 dic 10:00 AM (Colombia); queda el día 24 del evento.
- **Mapeo y limpieza (orquestador):** `list_challenges.py` refrescó los 66 retos y se le añadió la categoría `CRIPTO`; `ctf_table.py` corregido para mostrar el reto/cid de los Cripto (#287 → reto 63, cid 63); `challenges_state.json` y `ctf_table.py` sincronizados en `~/.ctf-vdp/`. Orca `ready`, 0 workers activos en los runs previos, cron durable `9b6778a6` activo.
- **Resumen por categoría (Total / Resueltos / Faltan):** Web 28/28/0 · API 14/14/0 · Código 10/10/0 · Móvil 6/6/0 · Forense 2/2/0 · Redes 2/2/0 · Reversing 2/2/0 · Cripto 1/1/0 · Comunidad 1/1/0 · **Total 66/66/0**.
- **Reportes de Daniel archivados:** los 10 reportes (#281–#299) descargados y convertidos a Markdown con `~/.ctf-vdp/archive_reports.py` → `reporte-reto57..66-<slug>.md` en `ctf-reportes/` y `loggerhead/ctf-reportes/`.

## Sesión 2026-12-23 — Reto 67: La cámara del nido: Boletín Colibrí (cid 96, Web)
- **Resuelto por AREPATECH** — reporte **#312** enviado por Daniel (@nosedimetuxd) 09:10, **Aceptado · Excelente (100 %)**. Grupo: **67/67 · 8.492 pts · 1.º lugar · 0 en revisión**.
- **Falla (hallada también por nuestro lado, sin duplicar):** los tokens firmados `{"correo","envio"}` de los correos no están ligados a su propósito: `/entrar/enlace` acepta el token del enlace de baja `/baja?t=`. En `/lectores/cartelera` está publicado el correo reenviado de Rosalba con su token de baja; usarlo en `/entrar/enlace` autentica como la editora (`uid=1`) → `/escritorio`, con la clave de la cámara del nido `VDP{lote8_w24_47cw5qbfs2lx5d}`.
- **Nuestro lado:** `fetch_new.py` detectó el cid 96 (50 pts) ~09:03; máquina `https://ff331505ba07.vpd.do` prendida; `prep_reto.py --launch` creó el run `run_fbec868e71f1`, pero los 3 `worker-start` fallaron en `terminal_create` («Orca couldn't open this chat's history right now» / chat presentation scope); 2 retries fallaron igual (se paró para no abrir el breaker). Se resolvió en el coordinador con `curl`/`urllib` en minutos; al ir a enviar, la máquina ya daba 404 y la API marcaba resuelto: Daniel había enviado #312 a las 09:10. **No se duplicó el envío.** Reporte local: `ctf-work/nuevo/reto-cid96/reporte.md`; evidencia en `reto-cid96/evidencia/`.
- **Lección / flujo para futuros retos:** el orquestador debe mandar (reporte + flag) y estar pendiente de la llegada de retos nuevos; si los workers de Orca fallan al crear la sesión estructurada, no reintentar en bucle: pasar de inmediato al fallback (coordinador + subagentes propios) y comprobar antes de enviar si Daniel ya lo resolvió (si sí, no duplicar y entregar tabla).
- **Archivo:** reporte de Daniel #312 copiado como `reporte-reto67-la-camara-del-nido-boletin-colibri.md` en `ctf-reportes/` y `loggerhead/ctf-reportes/`; nuestro reporte independiente (no enviado) archivado como `reporte-reto67-la-camara-del-nido-boletin-colibri-nosotros.md` en ambas carpetas.
- **Pendientes:** ninguno. Faltan por publicar **29 de los 40 retos nuevos** hasta el 24 dic 10:00 AM.

## Sesión 2026-12-23 — retos 68–71 (Daniel; cid 61 resuelto en paralelo)
- **Grupo AREPATECH:** **71/71 retos resueltos · 8.614 pts · 1.º lugar · 0 en revisión** (hoy 15 reportes, todos de Daniel, #281–#335).
- **Retos nuevos de hoy:** 68 «Veintidós grados: Fábrica Cununo» (cid 90, Reversing, #318, 10:25, Excelente 100 %); 69 «El taladro de la vitrina: Ferretería Gualanday» (cid 91, Web, #324, 11:03, Excelente 100 %); 70 «Dominio de confianza: Portal Ocarina» (cid 72, Código, #327, 11:27, Excelente 100 %); 71 «Dos sobres, una llave: Notaría Siriri» (cid 61, Cripto, #335, 13:42, Excelente 100 %).
- **Reto 71 (cid 61, offline):** `fetch_new.py` lo detectó sin resolver ~13:41; lancé Orca (run `run_ed32eb0370d5`, 3 workers `ready` — Orca ya arreglado) y lo resolví en el coordinador: los dos sobres usan **AES-128-CTR con la misma llave y el mismo IV** (`20261218000000000000000000000000`) → keystream compartido; el sobre 1 es byte a byte `aviso-cartelera.txt` → `ks = C1 XOR P1`; `P2 = C2 XOR ks` = testamento con la flag `VDP{lote8_k01_fyskzwb8ghc0m7}`. Al comprobar para enviar, Daniel ya había enviado #335 a las 13:42 → **no se duplicó**; workers de Orca detenidos (`worker-stop`). Reporte local: `ctf-work/nuevo/reto-cid61/reporte.md`; solver y evidencia en `reto-cid61/`.
- **Archivo:** reportes de Daniel #318/#324/#327/#335 copiados como `reporte-reto68..71-<slug>.md` en `ctf-reportes/` y `loggerhead/ctf-reportes/` (con `archive_reports.py`); nuestro reporte independiente del 71 (no enviado) archivado como `reporte-reto71-dos-sobres-una-llave-notaria-siriri-nosotros.md` en ambas carpetas.
- **Pendientes:** ninguno. Faltan por publicar **25 de los 40 retos nuevos** hasta el 24 dic 10:00 AM.

## Sesión 2026-12-23 — retos 72–77 (Daniel)
- **Grupo AREPATECH:** **77/77 retos resueltos · 8.833 pts · 1.º lugar · 0 en revisión** (hoy 21 reportes, todos de Daniel, #281–#359).
- **Retos nuevos:** 72 «Ahí ya no hay pacientes: Droguería Bullerengue» (cid 67, Forense, #338, 14:52, Excelente 100 %); 73 «La circular 31: Colegio Frailejón» (cid 92, Web, #339, 14:54, Excelente 100 %); 74 «Puesto reservado: Boletas Iguaque» (cid 82, API, #350, 16:01, Excelente 100 %); 75 «Cero por cien: Parqueadero Charango» (cid 71, Código, #351, 16:17, Excelente 100 %); 76 «A los dos minutos: Taller Mapalé» (cid 66, Forense, #354, 16:36, Excelente 100 %); 77 «Gerencia no entró: Peajes Tinamú» (cid 93, API, #359, 16:57, Bueno 80 %). Todos enviados por Daniel (@nosedimetuxd); nuestro lado no duplicó.
- **Archivo automático:** `archive_reports.py` mejorado para mapear por el enlace `/vdp/challenges/<cid>` de la página del reporte (el h1 de estos reportes es el título de la vulnerabilidad, no el del reto); reportes #338/#339/#350/#351/#354/#359 copiados como `reporte-reto72..77-<slug>.md` en `ctf-reportes/` y `loggerhead/ctf-reportes/`.
- **Vigilancia restaurada:** cron durable de 5 min **55c2b8c5** (con auto-archivado) y loop de 1 min **70b769b4** recreados tras un Esc; cierre durable **e83944d0** (24 dic 15:05) sigue activo.
- **Pendientes:** ninguno. Faltan por publicar **19 de los 40 retos nuevos** hasta el 24 dic 10:00 AM.

## Sesión 2026-12-23 — Reto 78: Primos de familia: Registro Bambuco (cid 62, Cripto) — NOSOTROS
- **Resuelto por AREPATECH (nosotros)** — reporte **#364** enviado 17:14:46, **Aceptado · Excelente (100 %)**; flag de puntaje `VDP{lote8_k03_ruimytjb0ez9cy_y8okmvu3ifgqddemmn3sv}` canjeada (**Resuelto**, 50 pts). Grupo: **78/78 · 8.875 pts · 1.º lugar · 0 en revisión** (hoy 22 reportes: Daniel 21, Nosotros 1).
- **Flag del reto:** `VDP{lote8_k03_ruimytjb0ez9cy}` (mensaje para el equipo 09 de La Ceibita).
- **Falla:** 12 llaves públicas RSA-2048; los equipos 04 (Los Arrayanes) y 09 (La Ceibita) tienen el mismo `primer_arranque` (2026-11-04 10:30:02) → comparten primo `p` de 1024 bits; `gcd(n04,n09)=p`, `q=n09/p`, `d=e⁻¹ mod (p-1)(q-1)` y se descifra `mensaje-equipo-09.bin` (RSA-OAEP SHA-1).
- **Flujo:** detectado al ejecutar `ctf_table.py --force` (17:13); resuelto en el coordinador (`resolver.py`, evidencia en `ctf-work/nuevo/reto-cid62/`); Orca lanzado en paralelo (`run_67c74e583d3f`, 3 workers ready; `logica` succeeded) y detenidos/cerrados al resolver. Reporte copiado a `ctf-reportes/reporte-reto78-primos-de-familia-registro-bambuco.md` y `loggerhead/ctf-reportes/` (copia local actualizada con la mejora de Meow-Meow: comando OpenSSL; la versión del ejecutor de Orca, que sobrescribió el borrador, se conserva como `reto-cid62/reporte-ejecutor.md`). Sin duplicar con Daniel (él no lo había resuelto).
- **Vigilancia:** cron durable **55c2b8c5** (cada 5 min, con auto-archivado), loop **70b769b4** (cada minuto) y cierre durable **e83944d0** (24 dic 15:05).
- **Pendientes:** ninguno. Faltan por publicar **18 de los 40 retos nuevos** hasta el 24 dic 10:00 AM.

## Sesión 2026-12-23 — Reto 79: Sello en regla: Giros Sietecueros (cid 76, API)
- **Grupo AREPATECH:** **79/79 retos resueltos · 8.874 pts · 1.º lugar · 0 en revisión** (hoy 23 reportes: Daniel 22, Nosotros 1).
- **Reto 79 «Sello en regla: Giros Sietecueros» (cid 76, API)** — reporte **#370** enviado por Daniel (@nosedimetuxd) 17:37, **Aceptado · Excelente (100 %)**. Detectado por el loop de 1 min (`fetch_new.py`: total 79); archivado automáticamente como `reporte-reto79-sello-en-regla-giros-sietecueros.md` en `ctf-reportes/` y `loggerhead/ctf-reportes/`.
- **Pendientes:** ninguno. Faltan por publicar **17 de los 40 retos nuevos** hasta el 24 dic 10:00 AM.

## Sesión 2026-12-23 — Reto 80: Pase de abordar: Aerolínea Quena (cid 87, Reversing)
- **Grupo AREPATECH:** **80/80 retos resueltos · 8.689 pts · 1.º lugar · 0 en revisión** (hoy 24 reportes: Daniel 23, Nosotros 1).
- **Reto 80 «Pase de abordar: Aerolínea Quena» (cid 87, Reversing)** — reporte **#378** enviado por Daniel (@nosedimetuxd) 18:06, **Aceptado · Excelente (100 %)**. Detectado por el watcher (`fastwatch.py`, 18:04:08) y resuelto también en paralelo por nosotros: `lector.wasm` valida 29 bytes con `acc |= (rol8(in[i],3) ^ ((7*i+45)&255)) ^ exp[i]` (exp en memoria offset 256); invertido → flag `VDP{lote8_v01_7gtstisq2wrzho}` (verificado con el wasm real: `revisar` → 1). Daniel envió primero a las 18:06; **no se duplicó**; workers Orca (`run_ebd00adf76fa`) detenidos y tareas canceladas.
- **Archivo:** reporte de Daniel #378 copiado como `reporte-reto80-pase-de-abordar-aerolinea-quena.md` en `ctf-reportes/` y `loggerhead/ctf-reportes/`; nuestro reporte independiente (no enviado) archivado como `reporte-reto80-pase-de-abordar-aerolinea-quena-nosotros.md` en ambas carpetas.
- **Pendientes:** ninguno. Faltan por publicar **16 de los 40 retos nuevos** hasta el 24 dic 10:00 AM.

## Sesión 2026-12-23 — Reto 81: Ni en mil años: Mensajería Pasillo (cid 78, Cripto) — NOSOTROS
- **Resuelto por AREPATECH (nosotros)** — reporte **#389** enviado 19:52:09, **Aceptado · Excelente (100 %)**; flag de puntaje `VDP{lote8_k05_at85qjjm1oh2q3_1dpbxxw8v7wu2zm80orhx}` canjeada (**Resuelto**, 50 pts). Grupo: **81/81 · 8.455 pts · 1.º lugar · 0 en revisión** (hoy 25 reportes: Daniel 23, Nosotros 2).
- **Flag del reto:** `VDP{lote8_k05_at85qjjm1oh2q3}` (nota: «Casillero 14 de la terminal…»).
- **Falla:** RSA-3072 con **e=3 sin padding** (`sellar.py`: `pow(m, 3, n)` directo); nota corta (~519 bits) ⇒ `m³ < n` y el sello es el cubo exacto ⇒ **raíz cúbica entera** recupera la nota sin llave privada.
- **Flujo:** detectado por el watcher `m49nyn5p` (19:51:10, cid 78); resuelto en el coordinador en <1 min (sin lanzar Orca antes de enviar), reporte #389 redactado y enviado 19:52:09, aceptado y flag canjeada. Copia del reporte en `ctf-reportes/reporte-reto81-ni-en-mil-anos-mensajeria-pasillo.md` y `loggerhead/ctf-reportes/`.
- **Pendientes:** ninguno. Faltan por publicar **15 de los 40 retos nuevos** hasta el 24 dic 10:00 AM.

## Sesión 2026-12-23 — Reto 82 · La portada de Navidad, Periódico Mochuelo (cid 97, Web)

- Daniel (@nosedimetuxd) envió el [reporte #392](https://ctf.vdp.do/vdp/reports/392) a las 21:22. Aceptado con calidad Excelente (100 %). El reto figura como resuelto. Sin reenvío.
- A las 21:36 de Colombia, AREPATECH ocupaba el primer puesto con 8.497 puntos, 82/82 retos resueltos y 0 en revisión. De los 26 reportes del día, Daniel envió 24 y @manuel_amell envió 2.
- [Copia del reporte](reporte-reto82-la-portada-de-navidad-periodico-mochuelo.md)


## 24 dic — Lote recta final

- **cid 77 · «Eso no es de aquí: Laboratorio Yopo» (API, 50 pts)** — Nosotros (@manuel_amell), 24 dic ~08:19. BOLA/IDOR: el cursor `siguiente` de `/v1/resultados` es Base64 de `{"sede":...,"ultimo":...}` sin firmar; forjando `sede=YP-236` se leen los resultados de El Caney con la llave de Morichal. Marca `VDP{lote8_a18_edywfm1hbxstp3}`. **Aceptado · Excelente 100%**, flag de puntaje canjeada → Resuelto. Reporte: `reporte-cid77-laboratorio-yopo.md`.

- **cid 98 · «Lo que guarda el 27: Casilleros Tagua» (Web, 50 pts)** — Nosotros, 24 dic ~09:0x. El contador de intentos del PIN (3→bloqueo 2 min, por cuenta) se REINICIA al abrir el casillero propio (14/507); intercalando aperturas del 14 se recorren los 720 PIN de 3 cifras distintas sin bloqueo (131 s). PIN del 27 = 856. Marca `VDP{lote8_w25_l2d30g94ufdx6f}`. **Aceptado · Excelente 100%**, flag de puntaje canjeada → Resuelto. Reporte #448. `reporte-cid98-casilleros-tagua.md`.
- **cid 74 · «El archivo de sesión: Taquilla Rondador» (Código, 50 pts)** — Nosotros (worker Claude), 24 dic ~09:0x. Deserialización insegura: `rondador/sesion.py::restaurar()` hace `pickle.loads()` ANTES de validar y la integridad es SHA-256 plano (sin clave). PoC inofensivo (testigo en /tmp) confirmado con el CLI real. Reto SIN flag; solo reporte. Reporte #449 **En revisión**. `reporte-cid74-taquilla-rondador.md`.
- **cid 105 · «La foto que falta: Archivo Uchuva» (Web, lote final «1 pts»)** — Nosotros, 24 dic ~09:03. Path traversal con saneamiento no idempotente: `/descargar?lamina=....//reservadas/uch-05-patio.svg` (el filtro quita `../` una sola vez) baja la lámina reservada. Sello `VDP{lote9_w26_8hwwebht8ch1ta}`. **Aceptado · Excelente 100%** → Resuelto (máquina apagada). Reporte #452. `reporte-cid105-archivo-uchuva.md`.

- **cid 106 · «La guía y la clave: Encomiendas Gulupa» (API, lote final «1 pts»)** — Nosotros, 24 dic ~09:07. Inyección de operadores: `consultar` trata `clave` como filtro; `{"guia":"GU-4471","clave":{"$ne":"x"}}` abre el detalle ajeno sin la clave. Código de retiro `VDP{lote9_a20_w44ai525qw6cdi}`. **Aceptado** (reporte #455). `reporte-cid106-encomiendas-gulupa.md`.
