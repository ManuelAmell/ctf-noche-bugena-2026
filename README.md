# 🏆 CTF Noche Bug-ena 2026 — Campeones · Equipo AREPATECH

> **Constancia de victoria.** El equipo **AREPATECH** (`@manuel_amell` + `@nosedimetuxd`) ganó el
> **CTF Noche Bug-ena** de **VDP.DO × Birdtur** (19–24 de diciembre de 2026): **1.er puesto en la fase
> de retos** y **campeones de la Gran Final attack-defense (Red vs. Blue)**.
>
> Este repositorio documenta **qué retos se resolvieron, cómo, y cómo se ganó la final**: estrategias,
> búsquedas, vulnerabilidades y la cadena de explotación. Datos y entorno del evento eran inventados y
> aislados; el evento ya cerró.

<p align="center">
  <img src="imagenes/campeones.png" alt="Pantalla final: ¡CAMPEONES! AREPATECH — 2 de 3 flags" width="760"><br>
  <img src="imagenes/ranking.png" alt="Ranking final: AREPATECH 1.º — 9.567 puntos" width="420">
  <img src="imagenes/certificado-top1.png" alt="Certificado TOP 1 — manuel_amell, grupo AREPATECH" width="330">
</p>

---

## 1. Resultado

| | |
|---|---|
| **Evento** | CTF Noche Bug-ena · VDP.DO × Birdtur (Rep. Dominicana / Caribe) |
| **Fechas** | 19–24 dic 2026 |
| **Equipo** | AREPATECH — `@manuel_amell`, `@nosedimetuxd` (capitán) |
| **Fase de retos** | **1.er puesto** · 82+ retos resueltos · 0 en revisión |
| **Gran Final (Red vs Blue)** | **🏆 Campeones** — **2 de 3** pedazos de la llave capturados |
| **Final — marcador** | 0 bloqueos sufridos por Red · 17 bloqueos fallados de Blue · bonus 11:32 · ataque 65:50 |

---

## 2. La fase de retos

Durante el evento resolvimos retos de **Web, API, Código, Cripto, Reversing, Forense, Redes y Móvil**.
Cada uno se entregó con un reporte formal (`01 Resumen · 02 Pasos para reproducir · 03 Impacto ·
04 Remediación · 05 Referencias`). Están todos en **[`ctf-reportes/`](./ctf-reportes/)**.

Algunas técnicas destacadas de la recta final (lote 8–9), en **[`ctf-work/nuevo/`](./ctf-work/nuevo/)**:

| Reto | Categoría | Vulnerabilidad / técnica |
|---|---|---|
| **Eso no es de aquí: Laboratorio Yopo** | API | **BOLA/IDOR** por **cursor de paginación sin firmar** (`{"sede":...}` en Base64): forjar la sede del cursor devuelve los resultados de otra sede. |
| **Lo que guarda el 27: Casilleros Tagua** | Web | **Contador de intentos reiniciable**: abrir el casillero propio (PIN correcto) pone a cero el anti-fuerza-bruta → se recorren los 720 PIN del casillero ajeno sin bloqueo. |
| **El archivo de sesión: Taquilla Rondador** | Código | **Deserialización insegura (pickle)**: `pickle.loads()` antes de validar, integridad = SHA-256 sin clave → RCE con PoC inofensivo. |
| **La foto que falta: Archivo Uchuva** | Web | **Path traversal con saneamiento no idempotente**: `....//` sobrevive al filtro que quita `../` una sola vez → se baja la lámina en reserva. |
| **La guía y la clave: Encomiendas Gulupa** | API | **Inyección de operadores (NoSQL-style)**: `clave` como `{"$ne":"x"}` abre el detalle de un envío ajeno sin su clave. |

> Metodología, scripts y evidencia de cada uno en sus carpetas. Las playbooks Red/Blue que preparamos
> para el formato attack-defense están en **[`ctf-reportes/playbooks/`](./ctf-reportes/playbooks/)**.

---

## 3. La Gran Final — Red vs Blue 🔴🔵

**Formato.** El Blue Team (PWN2OWN) defiende una web con **3 flags** escondidas; **Red gana con 2 de 3**
antes de que acabe el reloj. Fases: *Elección* (herramientas) → *Práctica* → *Ataque* (60 min) → *Bonus*.
Blue ve el tráfico en vivo y puede **bloquear la IP de Red** (1–5 min); Red puede **rotar IP**, hacer
ruido, apagar el panel de Blue y dejar cebos. **Una de las 3 "flags" es un señuelo que no vale.**

**La web objetivo:** *Posada Tamarúa* — reservas de una posada (cuentas, habitaciones, reservas y
**comprobantes**). Flask/gunicorn, SQLite, sin CSRF.

### Preparación (Elección + Práctica)
- **Herramientas elegidas** (4 cupos): `Python 3`, `ffuf`, `sqlmap`, `Análisis de archivos` — con la
  caja gratis (`curl`, `grep`, `sed`, wordlists). Lección de la práctica: **sin sigilo, Blue te bloquea**
  (ffuf por defecto = ~250 pet/10 s, "te ven de lejos"); el ataque se hizo **con freno y rotando IP**.
- En la práctica («Biblioteca Turpial») validamos la técnica de **oráculo de conteo** (extraer texto
  reservado carácter a carácter con un buscador que filtra cuántas fichas coinciden).

### Las 3 flags y cómo caímos sobre 2
Las pistas (minutos 10/22/35) mapearon cada flag a una vulnerabilidad:

**🔑 Flag 3 — «La clave de la bodega» (reset de contraseña)** → capturada por `@nosedimetuxd`.
El endpoint de recuperación `/recuperar/codigo` entregaba un **código de 4 cifras sin límite de intentos**.
Descubriendo que el código era **determinista por cuenta**, se reconstruyó y se **tomó la cuenta de
gerencia** (`gerencia@tamarua.example`, correo visible en la portada) → el tablero `/gerencia` mostró la
flag.

**🔑 Flag 2 — «La nota de la familia dueña» (IDOR)** → capturada por Claude (asistente del equipo).
`GET /reservas/<id>/comprobante` **no valida propietario** (IDOR confirmado leyendo comprobantes de otras
cuentas → `200`). El id **no es aleatorio del todo**: `{nº habitación}{MMDD de llegada}{RRR aleatorio}`
(deducido comparando reservas propias). La familia dueña = **la estadía más larga** (Altillo del Mirador,
hab 7, 2027-02-08 → 02-18, 10 noches) → id = `70208RRR`, solo 3 cifras por adivinar.

El muro fue la **defensa de Blue: un rate-limit (`429`)** que frenaba a las ~19 peticiones. El bypass:
descubrir que **el límite era por sesión, no por IP** → **registrar una cuenta nueva por tanda** devolvía
presupuesto fresco (y el spoof de `X-Forwarded-For` no servía, el límite no leía esa cabecera). Con eso se
recorrió el espacio de RRR en segundos y cayó el comprobante **`70208062`** — *a nombre de «La familia»* —
cuya **Nota** era la flag.

**🚩 Flag 1 — «El sobre sellado de la caja» (SQLi)** → no hizo falta.
Inyección en el buscador de habitaciones (`tipo`): la comilla rompía la consulta, pero el escape exacto se
nos resistió a ambos (y `sqlmap` dudaba). **Con 2 de 3 ya éramos campeones.**

### Pedazos de la llave capturados (prueba)
```
Flag 2 (nota de la familia): VDP{final_b_358b0ce2eb8038fa}
Flag 3 (clave de la bodega): VDP{final_c_17b9374509655415}
```

---

## 4. Estrategias que ganaron la final

- **Equipo mixto humano + IA, con roles claros:** capitán (`@nosedimetuxd`) + operador/árbitro
  (`@manuel_amell`) + asistente (Claude) pilotando la terminal del panel. Reparto para **no pisarnos** el
  presupuesto compartido (rate-limit y medidor comunes): uno al **reset→gerencia**, otro a la **IDOR**.
- **Sigilo como prioridad:** medir "cuánto te ve Blue", ir con freno (pausas entre peticiones,
  `User-Agent` de navegador), y **rotar IP** antes de cada ráfaga, dejando la IP vieja como trampa.
- **Reconocimiento dirigido > fuerza bruta a ciegas:** mapear rutas, formularios y el esquema de ids
  **con el enunciado y las pistas** antes de disparar; curl + wordlists gratis antes que escáneres ruidosos.
- **Romper la defensa, no solo el reto:** cuando el `429` frenó la IDOR, el trabajo fue **caracterizar el
  limitador** (por sesión) y **evadirlo** (cuentas nuevas por tanda) — no insistir contra el muro.
- **Segunda opinión con un modelo potente:** durante una pausa técnica se consultó un subagente **Opus
  5.6 (máximo esfuerzo)** para analizar las rutas restantes.
- **No caer en la decepción del Blue:** `/admin`, `/backup`, `/.env` devolvían `200` → eran **señuelos**;
  se identificaron y se evitaron en vez de martillarlos.

---

## 5. Qué hay en el repo

- **[`README.md`](./README.md)** — esta constancia.
- **[`EMPEZAR-AQUI.md`](./EMPEZAR-AQUI.md)** — punto de entrada / mapa detallado.
- **[`ctf-reportes/`](./ctf-reportes/)** — todos los reportes por reto + `PROGRESO.md` (historial) +
  `playbooks/` (guías Red/Blue).
- **[`ctf-work/`](./ctf-work/)** — scratch de trabajo: análisis, solvers y notas por reto.
- **`imagenes/`** — capturas de la victoria (pantalla de campeones, ranking). *(añadir)*
- `CLAUDE.md` / `AGENTS.md` — instrucciones del flujo multi-agente usadas durante el evento.

---

*Hecho por el equipo **AREPATECH**. Datos del evento inventados y en entorno aislado; publicado como
registro tras el cierre del CTF. 🎄*
