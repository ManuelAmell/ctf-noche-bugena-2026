# Recuperación de contraseña y descifrado de archivo reservado por baja entropía de política rígida y hash SHA-256 rápido (`politica-de-claves.txt` y `cuentas.csv`) — Hotel Joropo

**Flag / Clave maestra de cajas fuertes:** `VDP{lote8_k06_8srzhzyotyz5qq}`

## Resumen

La política interna de contraseñas del Hotel Joropo (`politica-de-claves.txt`, versión 4) exige una estructura rígida de cuatro partes (`Temporada` + `Año` + `Signo` + `Habitación`) para satisfacer reglas de composición tradicionales (longitud >= 12, mayúsculas, minúsculas, números y símbolos) y obtener la calificación `muy fuerte` en el medidor del sistema. Sin embargo, al restringir cada componente a un conjunto diminuto y predecible (`4 × 12 × 8 × 120 = 46.080` combinaciones posibles, equivalentes a ~15,5 bits de entropía), las contraseñas resultan trivialmente enumerables sin conexión.

Adicionalmente, el sistema almacena las credenciales en `cuentas.csv` usando un único `SHA-256(sal + clave)` sin estiramiento de clave (*key stretching*). Probando las 46.080 candidatas contra el registro de `gerencia.noche` (`sal = cb832d0f4d78d099`), se recupera su contraseña (`Baja2019#210`) en **0,035 segundos** y se descifra `cajas-fuertes.enc` con OpenSSL, obteniendo la clave maestra de las 120 cajas fuertes de las habitaciones: `VDP{lote8_k06_8srzhzyotyz5qq}`.

---

## Pasos para reproducir

### 1. Calcular el espacio real de claves según `politica-de-claves.txt`

De acuerdo con la sección 1 de `politica-de-claves.txt`:
- **a) Temporada:** 4 valores (`Alta`, `Media`, `Baja`, `Puente`).
- **b) Año de ingreso:** desde apertura en `2015` hasta `2026` (12 valores).
- **c) Signo:** 8 valores (`!`, `#`, `$`, `%`, `&`, `*`, `+`, `?`).
- **d) Habitación:** 5 pisos × 24 habitaciones (`101`–`124` hasta `501`–`524`, 120 valores).

Total de combinaciones posibles: $4 \times 12 \times 8 \times 120 = 46.080$ claves.

### 2. Obtener la contraseña de `gerencia.noche` desde `cuentas.csv`

En `cuentas.csv`:
- `cuenta`: `gerencia.noche`
- `sal`: `cb832d0f4d78d099`
- `huella`: `dcc6ec7ef10becbd07ddccf638cd07a34e0e1f68ea1235f7882e6ffdec31d9fa`

Ejecutando la búsqueda sobre las 46.080 candidatas con `SHA-256(sal + clave)` en Python:

```python
import hashlib, time

sal = 'cb832d0f4d78d099'
target = 'dcc6ec7ef10becbd07ddccf638cd07a34e0e1f68ea1235f7882e6ffdec31d9fa'
temps = ['Alta', 'Media', 'Baja', 'Puente']
years = [str(y) for y in range(2015, 2027)]
signs = ['!', '#', '$', '%', '&', '*', '+', '?']
rooms = [f'{p}{h:02d}' for p in range(1, 6) for h in range(1, 25)]

for t in temps:
    for y in years:
        for s in signs:
            for r in rooms:
                pw = f'{t}{y}{s}{r}'
                if hashlib.sha256((sal + pw).encode()).hexdigest() == target:
                    print('Clave:', pw)
                    raise SystemExit(0)
```

**Salida observada (0,035 s):**

```text
Clave: Baja2019#210
```

### 3. Contraste explícito y descifrado de `cajas-fuertes.enc` con OpenSSL

1. **Comportamiento normal con clave incorrecta (por ejemplo `Media2018#307`):**
   ```bash
   openssl enc -d -aes-256-cbc -pbkdf2 -iter 200000 -md sha256 -in cajas-fuertes.enc -pass "pass:Media2018#307"
   ```
   Falla con `bad decrypt`.
2. **Descifrado con la clave recuperada `Baja2019#210`:**
   ```bash
   openssl enc -d -aes-256-cbc -pbkdf2 -iter 200000 -md sha256 -in cajas-fuertes.enc -pass "pass:Baja2019#210"
   ```
   **Salida observada:**
   ```text
   HOTEL JOROPO · CAJAS FUERTES DE LAS HABITACIONES
   Preparado por gerencia.noche · 19 de diciembre de 2026 · RESERVADO

   Cada huésped le pone su propia clave a la caja. Si la olvida, se abre con la clave maestra.

   Habitación 118   Pasaportes de una familia de cuatro. Salen el 23.
   Habitación 212   Joyas de la novia. La boda es el 26.
   Habitación 305   Efectivo de la orquesta. Pidió que no se anote cuánto.
   Habitación 421   Computador de la perito. No abrir sin ella.

   Clave maestra, la misma para las 120 cajas:
   VDP{lote8_k06_8srzhzyotyz5qq}
   ```

---

## Impacto

- **Compromiso físico y robo de bienes de huéspedes:** al descifrar `cajas-fuertes.enc`, cualquier persona que copió la carpeta obtiene la **clave maestra única de las 120 cajas fuertes** (`VDP{lote8_k06_8srzhzyotyz5qq}`) y el detalle de objetos de valor por habitación (pasaportes, joyas, efectivo y equipos periciales).
- **Compromiso masivo de cuentas internas:** todas las cuentas del personal marcadas como `muy fuerte` (`recepcion`, `reservas`, `ama.de.llaves`, `cocina`, `mantenimiento`, `gerencia.dia`, `gerencia.noche`, `contabilidad`) comparten el mismo espacio de 46.080 claves y pueden obtenerse en milisegundos.
- **Contradicción con la cuenta `auditoria`:** paradójicamente, la única contraseña realmente fuerte (20 caracteres aleatorios de un gestor de claves) fue marcada como `regular` y se pidió cambiarla por no cumplir reglas cosméticas de composición.

---

## Remediación sugerida

### Corrección de la causa raíz

1. **Sustituir la política de plantilla rígida por entropía real (NIST SP 800-63B):**
   - Eliminar el formato obligatorio `Temporada+Año+Signo+Habitación` y los medidores basados únicamente en reglas de composición (mayúsculas/símbolos).
   - Permitir y fomentar **frases de paso largas** (mínimo 14–16 caracteres aleatorios o 4–5 palabras aleatorias generadas por gestor de contraseñas, como la de `auditoria`) verificadas contra listas de contraseñas filtradas/comunes.
2. **Almacenar las contraseñas con una KDF resistente a fuerza bruta (Argon2id / bcrypt / scrypt):**
   - Reemplazar `SHA-256(sal + clave)` por **Argon2id** (con sal aleatoria por cuenta y parámetros de memoria/tiempo adecuados) para encarecer drásticamente cualquier intento de ataque sin conexión.

### Controles adicionales de defensa en profundidad

3. **Rotar de inmediato** la clave maestra de las 120 cajas fuertes y todas las contraseñas de las cuentas del personal en `cuentas.csv`.
4. **No cifrar archivos críticos con la contraseña de inicio de sesión** de un usuario ni dejar archivos sensibles (`cuentas.csv`, `cajas-fuertes.enc`, `politica-de-claves.txt`) en un equipo compartido de sala de espera.

---

## Referencias

- **CWE-521:** *Weak Password Requirements*
- **CWE-916:** *Use of Password Hash With Insufficient Computational Effort*
- **OWASP Top 10 (A07:2021):** *Identification and Authentication Failures*
- **NIST SP 800-63B:** *Digital Identity Guidelines — Authentication and Lifecycle Management*
