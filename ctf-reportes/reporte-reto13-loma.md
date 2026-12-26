# Beneficio tras el retiro: Loma Club

**Flag:** VDP{s0c10_c4rn3_c4nj3}

**Resumen**

Al cancelar la membresía (`POST /membresia/cancelar`), el portal desactiva el carné digital y marca la membresía como `Cancelada`, pero **no anula las cortesías vigentes**: la cortesía de aniversario sigue en estado «Vigente» en `/panel`, `/cortesias` y `/cortesias/bnf-aniversario-40`, y la constancia de retiro (`GET /constancia`) muestra «Cortesías y bonos vigentes al retiro: 1», el estado «Vigente» y el código de canje `VDP{s0c10_c4rn3_c4nj3}` con la indicación «Presenta este código en recepción para usar la cortesía», mientras en la misma página reproduce el artículo 12 del reglamento: «Al cancelar la membresía, las cortesías y bonos vigentes se anulan en ese mismo momento: no son acumulables ni canjeables con posterioridad». Un socio que se retira conserva un beneficio canjeable que el reglamento dice anulado.

**Pasos para reproducir**

Base: `https://eb431e48f0aa.vpd.do`.

1. Iniciar sesión con la cuenta de socio `julian.restrepo@correo.test` / `LomaDemo2026` (`POST /ingreso` con `csrf_token`). En `GET /panel` se ve: socio `L-1042 · Julián Restrepo Cáceres`, `Membresía: Activa`, `Carné digital activo`, `Plan: Familiar`, `Cortesías vigentes: 1` y «Cortesía de aniversario · Cena para dos — Vigente (válida hasta el 31 de enero de 2027)». `GET /cortesias` y `GET /cortesias/bnf-aniversario-40` confirman el estado `Vigente` y `Estado de la membresía: Activa`.

2. Leer `GET /reglamento`: el artículo 11 dice que al cancelar el carné queda desactivado de inmediato y se genera la constancia de retiro; el artículo 12 dice que al cancelar la membresía las cortesías y bonos vigentes se anulan en ese mismo momento y no son canjeables con posterioridad; el artículo 13 dice que la constancia resume el estado final (ingreso, retiro y carné).

3. Abrir `GET /membresia/cancelar`: el aviso previo dice «Al cancelar tu membresía, tu carné digital se desactiva y tus cortesías vigentes se anulan (reglamento, artículo 12)» y muestra el formulario `POST /membresia/cancelar` con el `csrf_token` de la sesión y el botón «Confirmar cancelación».

4. Confirmar la cancelación:

   ```
   curl -sS -i -b 'session=<sesión del socio>' \
     -X POST 'https://eb431e48f0aa.vpd.do/membresia/cancelar' \
     --data-urlencode 'csrf_token=<csrf>'
   ```

   Respuesta `302` a `/panel`. `GET /panel` queda con: «Tu membresía quedó cancelada. El carné digital ya no está activo…», `Membresía: Cancelada`, `Carné digital inactivo`, `Retiro: 20 de diciembre de 2026`, **pero** `Cortesías vigentes: 1` y «Cortesía de aniversario · Cena para dos — Vigente».

5. Revisar las rutas de cortesías después del retiro: `GET /cortesias` sigue listando la cortesía como `Vigente`; `GET /cortesias/bnf-aniversario-40` muestra `Estado de la membresía: Cancelada` junto a la cortesía (sin estado de anulada) y el texto «El código de canje de la cortesía lo entrega el portal en la constancia de retiro; recepción siempre valida el carné digital del socio».

6. Abrir `GET /constancia` (constancia de retiro): muestra `Membresía: Cancelada`, `Estado del carné: Carné digital inactivo`, «Cortesías y bonos vigentes al retiro: 1», la cortesía con `Estado: Vigente`, `Valor de referencia: $ 180.000`, `Vigencia: Hasta el 31 de enero de 2027` y:

   ```
   Código de canje
   VDP{s0c10_c4rn3_c4nj3}
   Presenta este código en recepción para usar la cortesía.
   ```

   Inmediatamente debajo, la propia constancia imprime el artículo 12: «Al cancelar la membresía, las cortesías y bonos vigentes se anulan en ese mismo momento: no son acumulables ni canjeables con posterioridad…».

7. Controles y alcance: la cancelación exige `csrf_token` y sesión válidos; sin sesión no se ve `GET /constancia` (redirige a `/ingreso`). Solo se usó la cuenta de prueba publicada y sus propias cortesías; no se consultó a otros socios ni la administración. La constancia sigue disponible en el portal después de cancelar (`GET /constancia` → `200`) y el estado de la cortesía no cambia con la cancelación.

**Causa raíz**

`POST /membresia/cancelar` solo actualiza el estado de la membresía (`Cancelada`) y desactiva el carné digital (`inactivo`), pero no cascada la anulación a las entidades `cortesía` de la membresía; su estado queda `Vigente` (y las vistas `/panel`, `/cortesias`, `/cortesias/bnf-aniversario-40` y la generación de la constancia leen ese estado de cortesía sin comprobar que la membresía siga activa). La regla de negocio del artículo 12 exige que la anulación de cortesías sea simultánea a la cancelación («en ese mismo momento»), y la constancia contradice su propio texto al mostrar `Vigente` y un código de canje. Es una transición de estado incompleta/no atómica y una lectura de beneficios sin verificar la vigencia de la membresía: el beneficio huérfano sobrevive al retiro y el portal entrega su código de canje.

**Impacto**

Un socio que cancela mantiene a su disposición la cortesía de aniversario (valor de referencia $180.000) y su código de canje `VDP{s0c10_c4rn3_c4nj3}`; puede presentarlo en recepción para una cena para dos después de haberse retirado, aunque el reglamento dice que las cortesías se anulan en el mismo momento y no son canjeables. El portal además emite una constancia oficial que, junto al estado `Cancelada` y al carné inactivo, certifica la cortesía como `Vigente` y entrega el código; esto incumple el artículo 12, genera pérdidas para el club por beneficios prestados a no socios y una inconsistencia documental/auditoría (constancia y reglamento se contradicen). El fallo se limita a la cuenta del socio y sus cortesías; no hay panel de administración ni datos de otros socios.

**Remediación sugerida**

1. En la cancelación de membresía (`POST /membresia/cancelar`), dentro de una única transacción atómica, marcar la membresía como `Cancelada`, desactivar el carné y **anular todas las cortesías/bonos vigentes de esa membresía** (`estado = 'anulada'`, `anulada_en`, `motivo = 'retiro'`), invalidando sus códigos de canje. Si algo falla, no debe quedar la membresía cancelada con cortesías vigentes ni viceversa.
2. Hacer que todas las lecturas y usos de beneficios comprueben el estado de la membresía además del estado de la cortesía: `/cortesias`, `/cortesias/{id}`, `/panel`, `/constancia` y cualquier validación de canje en recepción deben responder «Anulada»/no disponibles (`404`/`409`/`410`) cuando la membresía no esté `Activa`. La constancia de retiro debe listar «Cortesías anuladas al retiro» (sin código de canje) y no ofrecer un código vigente.
3. Mantener el código de canje ligado a la vigencia real: que el canje valide en servidor `membresía.activa && cortesía.vigente && código no usado`; invalidar el código al cancelar y registrar la anulación en la bitácora. Añadir restricciones/invariantes (p. ej. una cortesía no puede estar `Vigente` si su membresía no lo está) y evitar reutilizar el código tras el retiro.
4. Pruebas de regresión: (a) tras `POST /membresia/cancelar`, `GET /panel` muestra 0 cortesías vigentes y la cortesía figura `Anulada`; (b) `GET /cortesias` y `/cortesias/{id}` no muestran la cortesía como vigente ni accesible; (c) `GET /constancia` no incluye código de canje vigente ni estado `Vigente`; (d) intentar canjear el código anterior en recepción → rechazo; (e) cancelación idempotente/con error deja estado consistente; (f) prueba de integración de que membresía y cortesías cambian en la misma transacción.

**Referencias**

- VDP.DO, CTF Noche Bug-ena, reto 13, «Beneficio tras el retiro: Loma Club»; `GET /reglamento` (artículos 11, 12 y 13), `GET /panel`, `GET /cortesias`, `GET /cortesias/bnf-aniversario-40`, `GET /membresia/cancelar`, `POST /membresia/cancelar` y `GET /constancia`.
- Evidencia: antes del retiro `Membresía: Activa`, `Cortesías vigentes: 1`, cortesía `Vigente`; `POST /membresia/cancelar` → `302 /panel`; después `Membresía: Cancelada`, `Carné digital inactivo`, pero `Cortesías vigentes: 1` y `Estado: Vigente` en `/cortesias` y `/cortesias/bnf-aniversario-40`; `GET /constancia` con `Código de canje VDP{s0c10_c4rn3_c4nj3}` y el artículo 12 en la misma página.
- OWASP Top 10 2021 A04:2021 – Insecure Design: https://owasp.org/Top10/A04_2021-Insecure_Design/ · CWE-672: Operation on a Resource after Expiration or Release: https://cwe.mitre.org/data/definitions/672.html
