# Notas del ejecutor — reto cid58 "Relevo: Red Andén"

## Host
- Copia del grupo: https://ed4a1d90baa8.vpd.do
- Cuenta demo: viajera / Planchon-Sinu-38 (titular "Elvira")
- Servidor: gunicorn + Flask. Cookie de sesión firmada `anden_sesion` (JSON: _csrf, sid, uid=viajera).
  Cookie de dispositivo del teléfono `anden_telefono` (token opaco, no firmado).

## Flujo de vinculación (entendido)
1. Computador en `/vincular`: POST `/vincular` con `_csrf` ("Pedir un número") -> genera
   sesión de emparejamiento, pasa a fase `espera`, muestra `numero` (p.ej. JCT-79P). total=5 señas.
2. Teléfono en `/telefono` (sesión/cookies independientes): POST `/telefono` con `_csrf` + `numero`
   -> recibe cookie `anden_telefono`, se une al emparejamiento. Ambas pantallas pasan a fase `senas`.
3. Estado por polling JSON:
   - Computador: GET `/vincular/estado` -> `{fase, listas, numero, piezas:[[casilla,forma]x3], quedan, sena, total}`
   - Teléfono:  GET `/telefono/estado`  -> igual + `opciones:[[6 piezas]x9]`
4. El teléfono elige: POST `/telefono/elegir` con header `X-CSRF-Token` y body `sena=<id>&opcion=<idx>`.
   Responde `{bien: true|false}`. Correcto avanza una seña; incorrecto retrocede una ("Equivocarse de
   mosaico solo devuelve una seña"). Al completar las 5, la app muestra la marca VDP{...}.

## Mecánica de la seña (control de dos pantallas)
- Una "seña" es un mosaico 4x4 (casillas 0..15, letra=col A-D, fila=floor(c/4)+1) con formas
  (cuadrado, circulo, arriba/derecha/abajo/izquierda = triángulo girado).
- El servidor parte la seña en DOS MITADES: 3 piezas al computador, 3 al teléfono.
- El teléfono ve SOLO sus 3 piezas + 9 opciones de mosaico completo (6 piezas cada una).
- La opción correcta = UNIÓN EXACTA de las 3 piezas del computador + las 3 del teléfono.
- Diseño: obliga a una persona a MIRAR LAS DOS PANTALLAS a la vez (confirmación visual fuera de banda)
  para combinar ambas mitades. Es un control anti-emparejamiento-remoto.

## Hallazgo (regla rota)
El control "dos pantallas" es SOLO visual/cosmético: ambas mitades se entregan como **JSON legible por
máquina** en `/vincular/estado` y `/telefono/estado`, y la opción correcta es computable sin ninguna
intervención humana ni mirar las pantallas. Un cliente automatizado que tenga las dos sesiones
(o un atacante que haya obtenido ambas, p.ej. relé/phishing — de ahí "Relevo") completa el
emparejamiento de las 5 señas de forma determinista. El penalti por fallo es solo "retrocede una seña"
(sin bloqueo), y las piezas pueden leerse en texto (la animación no es barrera).

### Confirmación con la seña 1 capturada (sena=75efa3c59b70)
- Computador piezas: (5,circulo),(11,abajo),(12,izquierda)
- Teléfono piezas:  (1,abajo),(3,circulo),(10,derecha)
- Unión = {(1,abajo),(3,circulo),(5,circulo),(10,derecha),(11,abajo),(12,izquierda)}
- opciones[0] == unión exacta  => respuesta correcta = opcion 0
  (verificado: solo opciones 0,3,8 contienen las 3 piezas del teléfono; solo la 0 contiene además
   las 3 del computador).

## Solver (pseudocódigo) — para ejecutar cuando la máquina vuelva
```
loop:
  c = GET /vincular/estado   # piezas computador
  t = GET /telefono/estado   # piezas telefono + opciones + sena
  if t.fase == 'validado' or marca presente: break
  objetivo = set(c.piezas) | set(t.piezas)
  idx = indice de la opcion cuyo set(piezas) == objetivo
  POST /telefono/elegir  (X-CSRF-Token, sena=t.sena, opcion=idx)
  # repetir hasta listas==total (5) -> aparece VDP{...}
```

## Estado actual / BLOQUEO
Tras el primer POST a `/telefono/elegir` la copia dejó de responder: TODAS las rutas devuelven
`404 page not found` en texto plano SIN las cabeceras de seguridad de Flask (CSP, X-Frame-Options...),
es decir el contenedor/upstream cayó (no es un 404 de la app). Encaja con "si queda en un estado raro,
apáguenla y préndanla". Solo el coordinador reinicia la máquina -> pedido enviado por `ask`.

Cuando vuelva: re-login en computador, POST /vincular, re-login teléfono (cookies aparte),
POST /telefono numero=<nuevo>, y correr el solver hasta la marca.
