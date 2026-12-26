# Recuperación de llave de 128 bits por semilla predecible basada en reloj (`random.Random(int(time.time()))` en `respaldo.py`) — Relojería Guabina

**Flag / Marca de control:** `VDP{lote8_k04_hydaw7pa4ulnlt}`

## Resumen

El programa de respaldo `respaldo.py` de la Relojería Guabina afirma generar una llave criptográfica de 128 bits única por cada respaldo (`llave_nueva()`, líneas 20–24). Sin embargo, en lugar de usar un generador criptográficamente seguro (`secrets.token_bytes(16)` / `os.urandom(16)`), inicializa el generador pseudoaleatorio no criptográfico de Python (`random.Random`, Mersenne Twister) usando como única semilla el **tiempo Unix entero en segundos**: `ahora = int(time.time())`.

Aunque el espacio aparente de una llave de 128 bits es $2^{128}$, su entropía real queda reducida al número de segundos en la ventana de creación del respaldo. Según `bitacora-14-12-2026.txt`, el respaldo del 14 de diciembre de 2026 se creó entre las **2:00 p. m.** y las **6:00 p. m.** hora de Bogotá (`UTC-5`), una ventana de apenas **14.401 segundos**. Probando cada segundo de ese intervalo contra el campo `Control` (HMAC-SHA256 del texto cifrado), se recupera en 0,13 segundos la semilla exacta (`1797286755`, correspondiente a `2026-12-14T17:19:15-05:00`), la llave `0a77ca240696cd1572717805ea7369a8` y el documento completo de la bóveda con la marca `VDP{lote8_k04_hydaw7pa4ulnlt}`.

---

## Pasos para reproducir

### 1. Analizar `respaldo.py` y acotar la ventana temporal con `bitacora-14-12-2026.txt`

1. En `respaldo.py` (líneas 20–24):
   ```python
   def llave_nueva():
       """Una llave de 128 bits, distinta para cada respaldo."""
       ahora = int(time.time())  # segundos desde el 1 de enero de 1970, a las 0:00 UTC
       azar = random.Random(ahora)
       return azar.getrandbits(128).to_bytes(16, "big")
   ```
   Además, `cifrar()` y `descifrar()` (líneas 33–50) calculan `Control = HMAC-SHA256(llave, cifrado)`.
2. En `bitacora-14-12-2026.txt` (hora de Bogotá, `UTC-5`):
   - `2:00 p. m.`: *«En la carpeta todavía no está el respaldo de hoy.»* (`2026-12-14T14:00:00-05:00` → timestamp `1797274800`)
   - `6:00 p. m.`: *«Se cierra el taller. El respaldo de hoy ya quedó en la carpeta...»* (`2026-12-14T18:00:00-05:00` → timestamp `1797289200`)

### 2. Recuperar la llave verificando el HMAC `Control` en la ventana de 14.400 segundos

```python
import datetime, hashlib, hmac, random

BOGOTA = datetime.timezone(datetime.timedelta(hours=-5))
t_start = int(datetime.datetime(2026, 12, 14, 14, 0, 0, tzinfo=BOGOTA).timestamp())
t_end   = int(datetime.datetime(2026, 12, 14, 18, 0, 0, tzinfo=BOGOTA).timestamp())

respaldo = open('respaldo-14-12-2026.txt', encoding='utf-8').read()
cabecera, _, contenido = respaldo.partition('Contenido:\n')
control = cabecera.split('Control: ')[1].split()[0]
cifrado = bytes.fromhex(''.join(contenido.split()))

for ts in range(t_start, t_end + 1):
    llave = random.Random(ts).getrandbits(128).to_bytes(16, 'big')
    if hmac.new(llave, cifrado, hashlib.sha256).hexdigest() == control:
        dt = datetime.datetime.fromtimestamp(ts, BOGOTA)
        print(f'ts={ts} ({dt.isoformat()}), llave={llave.hex()}')
        break
```

**Salida observada (0,13 s):**

```text
ts=1797286755 (2026-12-14T17:19:15-05:00), llave=0a77ca240696cd1572717805ea7369a8
```

### 3. Contraste explícito y descifrado con `respaldo.py abrir`

```bash
# Comportamiento normal ante una llave incorrecta
python3 respaldo.py abrir respaldo-14-12-2026.txt 00000000000000000000000000000000 || true

# Descifrado con la llave derivada del timestamp 1797286755
python3 respaldo.py abrir respaldo-14-12-2026.txt 0a77ca240696cd1572717805ea7369a8
```

**Salida observada:**

```text
No se pudo abrir: esa no es la llave de este respaldo
RELOJERÍA GUABINA
LISTA DE LA BÓVEDA · 14 de diciembre de 2026 · RESERVADA

Cajón 1. Reloj de bolsillo de la estación, plata, 1891. Lo recogen el 16.
Cajón 2. Cronómetro marino con estuche de caoba. En custodia hasta marzo.
Cajón 3. Reloj de mesa con autómata, un turpial que canta. Asegurado.
Cajón 4. Vacío.

La bóveda se abre con las dos llaves del mostrador y esta marca de control:
VDP{lote8_k04_hydaw7pa4ulnlt}

No dejar copia de esta lista por fuera del taller.
```

---

## Impacto

- **Exposición completa del inventario reservado de la bóveda:** cualquier atacante con acceso a la carpeta en la nube y una estimación de la fecha de creación (ni siquiera necesita la bitácora exacta: un día entero tiene 86.400 segundos, verificables en menos de 1 segundo) puede descifrar cualquier respaldo histórico sin conocer la llave de la libreta.
- **Compromiso de seguridad física:** el documento descifrado detalla las piezas de alto valor por cajón y revela la marca de control de apertura de la bóveda (`VDP{lote8_k04_hydaw7pa4ulnlt}`).

---

## Remediación sugerida

### Corrección de la causa raíz

1. **Generar las llaves exclusivamente con un CSPRNG del sistema operativo (`secrets`):**
   Reemplazar `llave_nueva()` en `respaldo.py` (líneas 20–24) por:
   ```python
   import secrets

   def llave_nueva():
       """Una llave aleatoria criptográfica de 128 bits (o 256 bits)."""
       return secrets.token_bytes(16)
   ```
   El módulo `random` de Python es determinista (Mersenne Twister) y nunca debe usarse para generar llaves, tokens ni material criptográfico.
2. **Adoptar cifrado autenticado estándar (AEAD) y derivación separada de claves:**
   - Utilizar **AES-256-GCM** o **ChaCha20-Poly1305** con llave de 256 bits (`secrets.token_bytes(32)`) y *nonce* aleatorio único por archivo, o derivar claves independientes para cifrado y HMAC con **HKDF** en lugar de reutilizar la misma `llave` directamente en `flujo()` y `hmac.new()`.

### Controles adicionales de defensa en profundidad

3. **Re-cifrar los respaldos existentes con llaves nuevas generadas por `secrets`** y rotar la marca de control de la bóveda expuesta.
4. **Control de acceso y cifrado de la carpeta en la nube:** restringir el acceso con autenticación multifactor (MFA) y no subir `respaldo.py` ni bitácoras internas junto a los respaldos cifrados.

---

## Referencias

- **CWE-338:** *Use of Cryptographically Weak Pseudo-Random Number Generator (PRNG)*
- **CWE-330:** *Use of Insufficiently Random Values*
- **OWASP Top 10 (A02:2021):** *Cryptographic Failures*
