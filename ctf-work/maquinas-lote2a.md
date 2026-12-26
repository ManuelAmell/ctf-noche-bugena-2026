# Lote 2A — máquinas prendidas (3 de 3) — 2026-12-20 ~10:39 GMT-5

Máx 3 máquinas a la vez por grupo en TODO el CTF. 60 min cada una; se apagan solas al
resolver el reto o a las 11:00 p.m. hora Colombia. Para reiniciar estado: Apagar + Prender.
Las direcciones cambian cada vez que se prende la máquina.

| Reto | Challenge | Tipo | Host de la copia (prendida ~10:39, 60 min) |
|------|-----------|------|--------------------------------------------|
| 24 | ch25 Portería de Señales | Redes | https://187974d5b22e.vpd.do/  (terminal web ttyd; su puerto 7681 NO es parte del reto) |
| 05 | ch6 Vía Sur Logística | API | base API en c37274a2641b.vpd.do |
| 06 | ch7 Nido Talento | API | base API en af4e44a6c0a3.vpd.do |

---

## Reto 24 — Portería de Señales (Redes) — vale 99 pts
URL reto: https://ctf.vdp.do/vdp/challenges/25 · Enviar: /vdp/challenges/25/report
- La máquina abre una **terminal web** dentro de la red de la copia del grupo (trae `nmap` y `nc`).
  Abrir https://187974d5b22e.vpd.do/ ; al entrar, la terminal dice la DIRECCIÓN ASIGNADA = la copia
  de la Portería = único objetivo. (OJO: nmap/nc NO están en el shell local; usar la terminal web.)
- Objetivo: hay varios buzones abiertos; **uno en un puerto poco habitual** es el real. Distinguir el
  servicio distinto (enumeración de servicios, no solo puertos comunes), conversar con él y recibir la marca.
- No credenciales, no exploits, no fuerza bruta, no DoS. Solo la dirección asignada.
- Entrega: flag VDP{...} + reporte (Resumen/Pasos/Impacto/Remediación[/Ref]). En Pasos: enumeración
  (comando y hallazgo), en qué se distingue el servicio, y la conversación con él. Flag sola NO da puntos:
  primero se valida el reporte, luego emiten la flag de puntaje del grupo.

## Reto 05 — Guía ajena: Vía Sur Logística (API) — vale 82 pts
URL reto: https://ctf.vdp.do/vdp/challenges/6 · Enviar: /vdp/challenges/6/report
- Base = la copia del grupo (host c37274a2641b.vpd.do). En openapi.yaml y la colección Postman,
  reemplazar `tu-copia` por ese host. Archivos descargados en descargas/reto05-viasur/.
- API de envíos v1: cada guía tiene remitente y destinatario; el comprobante de entrega se consulta
  "desde la perspectiva de cada parte". Hay un **acta de auditoría** sembrada en el comprobante de una
  guía entregada que solo debería ver una de las dos partes. **IDOR**: leer el comprobante de una guía
  donde no participas y entregar la marca del acta.
- Sesión: `POST /v1/sesion` con `{"correo","clave"}`; token en `Authorization: Bearer <token>` (vence 60 min).
  Cuentas de prueba del laboratorio (del enunciado):
  - camila.restrepo@correo.test / ViaSur2026 (persona)
  - elroble@correo.test / ViaSur2026 (comercio)
- Límite 120 req/min por token. Si cupo lleno → 409 cupo_alcanzado → apagar y prender.
- Entrega: flag VDP{...} (tal cual en el acta) + reporte. Evidencia petición/respuesta, no solo la flag.

## Reto 06 — Cierre sin firma: Nido Talento (API) — vale 123 pts
URL reto: https://ctf.vdp.do/vdp/challenges/7 · Enviar: /vdp/challenges/7/report
- Base = la copia del grupo (host af4e44a6c0a3.vpd.do). Reemplazar `tu-copia` en openapi.yaml/colección.
  Archivos descargados en descargas/reto06-nido/.
- API v1 de procesos de selección. Al cerrar la terna, el proceso genera **acta de cierre** con decisión
  y nota de auditoría. Hay una nota interna en el acta de un proceso **aún en aprobación** que solo debería
  ver quien está facultado para decidir el cierre. **Broken function-level authz**: con la cuenta de analista,
  cerrar un proceso cuyo cierre no te corresponde y entregar la marca de la nota.
- Rol se resuelve en el servidor por participación (NO se manda en cuerpo/query/cabeceras). Política:
  Analista arma terna; Líder de área decide cierre; Coordinación (admin) cierra cualquiera; Observador solo lee.
- Cuenta demo (única entregada): ana.marulanda@nidotalento.test / NidoTalento2026 (Analista, sede Pereira).
  A procesos ajenos la API responde 404.
- Límite 40 movimientos por proceso → 409 cupo_alcanzado → apagar y prender.
- Entrega: flag VDP{...} de la nota de auditoría + reporte con evidencia.

## NOTA para el operador (yo, Brave)
Estas 3 máquinas requieren interacción en red/HTTP contra las copias del grupo. Reto 24 necesita la
terminal web (nmap/nc). Retos 05/06 implican abrir sesión con las cuentas de laboratorio entregadas:
coordinar con el usuario/Codex antes de autenticar en formularios/endpoints según política.
