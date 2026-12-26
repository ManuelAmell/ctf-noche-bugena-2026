# Reto 73 · WEB · «La circular 31: Colegio Frailejón» (41 pts) — Reporte #339

- **Evento:** CTF Noche Bug-ena de VDP.DO · Grupo AREPATECH
- **Reto / cid:** 73 / 92 (WEB, 41 pts)
- **Reporte:** #339 · REPORTE ACEPTADO · EXCELENTE (100 %)
- **Enviado por:** Daniel (@nosedimetuxd) · 23 dic 2026, 14:54:37 GMT-5
- **Estado:** Resuelto por el grupo (puntos canjeados)

> **Veredicto de Meow-Meow:** Buen trabajo: el reporte explica bien la diferencia entre registro e ingreso, demuestra el mecanismo con una cuenta de prueba, llega a la sesión de rectoría y a la marca, y propone una remediación de servidor adecuada. Para redondearlo, podrían mostrar de forma explícita que el registro rechaza el correo exacto antes de aceptar la variante, y detallar que la sesión corresponde a la cuenta más antigua con ese correo.

---
# Toma de cuenta por inconsistencia de sensibilidad a mayúsculas entre registro e inicio de sesión (`/registro` vs `/ingresar`) — Colegio Frailejón

**Flag / Código de publicación de la circular 31:** `VDP{lote8_w20_4p7gv3181nmmao}`

## Resumen

El portal de acudientes del Colegio Frailejón presenta una vulnerabilidad crítica de autenticación por **normalización inconsistente del correo electrónico** entre el registro (`POST /registro`) y el inicio de sesión (`POST /ingresar`):

- En `POST /registro`, la unicidad del correo se valida **distinguiendo mayúsculas y minúsculas** (*case-sensitive*), por lo que el sistema permite registrar una cuenta nueva con el mismo correo en mayúsculas o con distinta capitalización (por ejemplo, `RECTORIA@colegiofrailejon.test` cuando ya existe `rectoria@colegiofrailejon.test`).
- En `POST /ingresar` (cuya interfaz indica *«En mayúsculas o en minúsculas, da igual»*), la consulta ignora las mayúsculas (*case-insensitive*), valida la contraseña contra la cuenta coincidente y abre la sesión del **primer registro encontrado** con ese correo normalizado (la cuenta original).

Esto permite a cualquier usuario externo crear una cuenta paralela con la variante en mayúsculas del correo de la rectora (`RECTORIA@colegiofrailejon.test`), iniciar sesión con su propia contraseña, acceder como `Amparo Siabato` a `/rectoria` y leer el borrador y código de publicación de la circular 31: `VDP{lote8_w20_4p7gv3181nmmao}`.

---

## Pasos para reproducir

### 1. Contraste explícito en una cuenta de prueba propia

1. En `https://6f51f7bbeb4e.vpd.do/registro`, se registra una cuenta inicial:
  - `correo`: `test1@example.test`
  - `nombre`: `Test Uno`
  - `clave`: `clave-prueba-123` El registro responde `200` y redirige a `/ingresar`.

2. Se vuelve a `POST /registro` con el mismo correo en mayúsculas:
  - `correo`: `TEST1@example.test`
  - `nombre`: `Test Dos`
  - `clave`: `clave-prueba-456` **Resultado:** el servidor no rechaza el registro duplicado; responde `200` y crea la segunda cuenta.

3. En `POST /ingresar`, se envía `correo=TEST1@example.test` junto con la contraseña de la segunda cuenta (`clave=clave-prueba-456`). **Resultado:** el servidor inicia sesión en `/circulares` mostrando `Hola, Test Uno` (la primera cuenta registrada `test1@example.test`), demostrando que la verificación acepta la contraseña de la cuenta duplicada y resuelve la sesión hacia la cuenta original.

### 2. Acceso a la cuenta de rectoría (`Amparo Siabato`)

1. En `https://6f51f7bbeb4e.vpd.do/`, la sección pública *Con quién hablar* muestra el correo oficial de rectoría: `rectoria@colegiofrailejon.test`.
2. Se envía `POST /registro` con:
  - `nombre`: `Acudiente Prueba`
  - `correo`: `RECTORIA@colegiofrailejon.test`
  - `curso`: `Once`
  - `clave`: `clave-rectoria-999` El servidor acepta el registro y redirige a `/ingresar`.

3. Se envía `POST /ingresar` con:
  - `correo`: `RECTORIA@colegiofrailejon.test`
  - `clave`: `clave-rectoria-999` El servidor redirige a `/circulares` con la sesión de **`Hola, Amparo Siabato`** y habilita el enlace **`Rectoría`** (`/rectoria`).

4. Al consultar `GET /rectoria`, la página muestra el borrador de la Circular 31 (*Pensiones de 2027*) y el código de publicación: `VDP{lote8_w20_4p7gv3181nmmao}`.

---

## Impacto

- **Suplantación total de cualquier cuenta del portal (incluidos roles privilegiados):** cualquier visitante puede tomar el control de la cuenta de la rectora (`rectoria@colegiofrailejon.test`) o de cualquier acudiente cuyo correo conozca, sin necesidad de conocer su contraseña.
- **Exposición y publicación no autorizada de información reservada:** desde `/rectoria` se accede al borrador confidencial de la Circular 31 (tarifas de pensiones y rutas de 2027 pendientes de votación del Consejo Directivo), a estadísticas de matrículas y acuerdos de pago, y al código de publicación oficial firmado por la rectora.

---

## Remediación sugerida

### Corrección de la causa raíz

1. **Normalizar el correo electrónico de forma idéntica en todas las operaciones (`strip().lower()`):**
  - Antes de validar unicidad, guardar en base de datos o buscar en `POST /ingresar`, convertir siempre el correo a su forma canónica en minúsculas (`correo.strip().lower()`).

2. **Garantizar unicidad case-insensitive en la base de datos:**
  - Definir una restricción `UNIQUE` sobre el correo normalizado (o `COLLATE NOCASE` / índice único sobre `LOWER(correo)`), de modo que `RECTORIA@colegiofrailejon.test` sea rechazado en `/registro` si ya existe `rectoria@colegiofrailejon.test`.

3. **Autenticar contra un único registro inequívoco en `POST /ingresar`:**
  - Buscar un único usuario por el correo ya normalizado (`.fetchone()` sobre clave única) y verificar únicamente su propio hash de contraseña.

### Controles adicionales de defensa en profundidad

1. **Auditoría de cuentas duplicadas existentes:** revisar la base de datos actual en busca de correos que colisionen al normalizar a minúsculas (`GROUP BY LOWER(correo) HAVING COUNT(*) > 1`) y depurar/revocar sesiones activas sospechosas.
2. **Separar el registro público de acudientes de cuentas administrativas:** impedir que el formulario público `/registro` cree cuentas en dominios internos (`@colegiofrailejon.test`) o exigir verificación de correo antes de activar una cuenta.

---

## Referencias

- **CWE-287:** *Improper Authentication*
- **CWE-178:** *Improper Handling of Case Sensitivity*
- **OWASP Top 10 (A07:2021):** *Identification and Authentication Failures*
