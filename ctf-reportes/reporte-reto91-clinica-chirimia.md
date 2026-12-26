# Detección de acceso presencial imposible mediante correlación horaria de registros (`historias-sesiones.csv`, `porteria.csv`, `red-privada.log`) — Clínica Chirimía

**Flag / Marca del acta:** `VDP{lote8_f07_nup6cav9f1kc99}`

## Resumen

La Clínica Chirimía concluyó erróneamente que no hubo accesos indebidos porque todas las sesiones en `historias-sesiones.csv` utilizaron credenciales válidas y no cruzó los registros del sistema clínico (`UTC+01:00`) con los de portería (`UTC-05:00`) y VPN (`UTC`).

Al normalizar los tres registros a una línea de tiempo común (`UTC` / Colombia `UTC-05:00`), se identifica una única sesión físicamente imposible: la sesión **`H-0ea7c3`** a nombre de **`mrengifo`** (Dra. Marta Rengifo, Medicina general) abierta desde el computador fijo **`puesto CONS-2`** el **17 de diciembre de 2026 de 19:40:46 a 20:07:46 (UTC-05:00)** (`2026-12-18 01:40:46` a `02:07:46 UTC+01:00`), donde se consultaron **37 historias clínicas**. Sin embargo, según `porteria.csv`, la Dra. Rengifo (`tarjeta 4108`) había salido del edificio dos horas antes (**`P-50772`**, `17/12/2026 05:45:37 p. m. UTC-05:00`) y se encontraba conectada desde su casa a través del túnel VPN **`T-3b09`** (`2026-12-18T00:13:38Z` a `02:17:44Z`). Con la clave `H-0ea7c3-P-50772-T-3b09` se descifra `acta-reservada.enc` y se obtiene la marca `VDP{lote8_f07_nup6cav9f1kc99}`.

---

## Pasos para reproducir

### 1. Normalizar husos horarios y correlacionar los tres registros

Siguiendo `COMO-LEERLOS.md`:
- `porteria.csv`: `UTC-05:00` (hora de Colombia).
- `red-privada.log`: `UTC`.
- `historias-sesiones.csv`: `UTC+01:00` (servidor en otro país).

Ejecutando en Python el cruce de todas las sesiones contra el estado de presencia física en el edificio y los túneles VPN activos:

```python
import csv, datetime, re

UTC = datetime.timezone.utc
CO = datetime.timezone(datetime.timedelta(hours=-5))
EU = datetime.timezone(datetime.timedelta(hours=1))

card_to_user = {'9003': 'ycaicedo'}
with open('personal.csv', encoding='utf-8') as f:
    for r in csv.DictReader(f, delimiter=';'):
        card_to_user[r['tarjeta']] = r['usuario']

porteria_user = {}
with open('porteria.csv', encoding='utf-8') as f:
    for r in csv.DictReader(f, delimiter=';'):
        u = card_to_user[r['tarjeta']]
        h_str = r['hora'].replace('a. m.', 'AM').replace('p. m.', 'PM')
        dt = datetime.datetime.strptime(f"{r['fecha']} {h_str}", '%d/%m/%Y %I:%M:%S %p').replace(tzinfo=CO).astimezone(UTC)
        porteria_user.setdefault(u, []).append((dt, r['sentido'], r['evento'], r['puerta']))
for u in porteria_user:
    porteria_user[u].sort()

tunnels, open_t = {}, {}
with open('red-privada.log', encoding='utf-8') as f:
    for line in f:
        m = re.match(r'(\S+) tunel=(\S+) usuario=(\S+) accion=(\S+) origen=(\S+) ip=(\S+)', line.strip())
        if not m: continue
        ts, tid, u, act, orig, ip = m.groups()
        dt = datetime.datetime.fromisoformat(ts.replace('Z', '+00:00'))
        if act == 'abre':
            open_t[tid] = (dt, u, orig)
        else:
            start_dt, u2, orig2 = open_t.pop(tid)
            tunnels.setdefault(u, []).append((start_dt, dt, tid, orig2))

with open('historias-sesiones.csv', encoding='utf-8') as f:
    for r in csv.DictReader(f):
        u = r['usuario']
        ini = datetime.datetime.strptime(r['inicio'], '%Y-%m-%d %H:%M:%S').replace(tzinfo=EU).astimezone(UTC)
        evts = [e for e in porteria_user.get(u, []) if e[0] <= ini]
        last_evt = evts[-1] if evts else None
        in_building = (last_evt is not None and last_evt[1] == 'entra')
        if r['origen'].startswith('puesto') and not in_building:
            active_t = [t[2] for t in tunnels.get(u, []) if t[0] <= ini <= t[1]]
            print('Sesión anómala:', r, 'Último paso:', last_evt[2], last_evt[1], 'Túnel:', active_t)
```

**Resultado (única anomalía en toda la semana):**
- **Sesión:** `H-0ea7c3` (`usuario = mrengifo`, `origen = puesto CONS-2`, `registros = 37`, inicio `2026-12-18 01:40:46 UTC+01:00` = `17/12/2026 19:40:46 UTC-05:00`).
- **Último paso en portería:** `P-50772` (`17/12/2026 05:45:37 p. m. UTC-05:00`, `tarjeta = 4108`, `sentido = sale`, `puerta = Principal`).
- **Túnel VPN activo en ese instante:** `T-3b09` (`2026-12-18T00:13:38Z` a `2026-12-18T02:17:44Z`, origen `198.51.100.23`).

*(Contraste: en el resto de sesiones `puesto ...` de la semana, el último evento en `porteria.csv` del usuario correspondiente es siempre `entra` sin salida posterior; y todas las sesiones `red-privada`, incluidas las de `pvallecilla` desde el congreso, ocurren dentro de un túnel VPN activo del propio usuario).*

### 2. Descifrar `acta-reservada.enc` con la clave `H-0ea7c3-P-50772-T-3b09`

```bash
openssl enc -d -aes-256-cbc -md sha256 -pbkdf2 -iter 5000000 \
  -in acta-reservada.enc -pass "pass:H-0ea7c3-P-50772-T-3b09"
```

**Salida obtenida:**

```text
CLÍNICA CHIRIMÍA
ACTA RESERVADA DEL COMITÉ DE HISTORIAS CLÍNICAS

Sesión H-0ea7c3, abierta en el puesto CONS-2 con el usuario de la doctora Marta Rengifo.

1. A esa hora la doctora ya había salido del edificio (portería, P-50772) y trabajaba desde su casa, con su propio túnel (T-3b09).
2. La sesión entró con la clave correcta al primer intento. La clave estaba escrita en un papel pegado debajo del teclado de CONS-2.
3. Desde esa sesión se abrieron 37 historias. Una es la de la paciente que reclamó.
4. El sistema de historias no pide segundo factor en los puestos y nadie compara sus sesiones con la portería.
5. Con estos registros no se sabe quién se sentó en CONS-2. No se señala a nadie hasta revisar el pasillo.

Marca de esta acta:
VDP{lote8_f07_nup6cav9f1kc99}
```

---

## Impacto

- **Acceso no autorizado y fuga de 37 historias clínicas:** un tercero dentro del edificio utilizó la contraseña escrita debajo del teclado de `CONS-2` para acceder como `mrengifo` y consultar 37 historias clínicas (incluida la de la paciente afectada), filtrando diagnósticos médicos confidenciales.
- **Falta de atribución y punto ciego de auditoría:** al no exigir segundo factor ni cruzar los registros con `porteria.csv` en un huso horario unificado, el acceso pasó desapercibido en la revisión inicial de sistemas.

---

## Remediación sugerida

### Corrección de la causa raíz

1. **Habilitar autenticación multifactor (MFA) obligatoria** también en los puestos físicos (`CONS-2`, etc.), idealmente mediante tarjeta personal o llave física (FIDO2/smartcard), de modo que conocer una contraseña escrita no baste para iniciar sesión.
2. **Centralizar y sincronizar los registros en `UTC` (SIEM) con alertas de correlación:**
   - Configurar todos los sistemas (`porteria`, `red-privada`, `historias-sesiones`) para registrar marcas de tiempo en `UTC` (ISO-8601).
   - Implementar reglas automáticas de detección de viajes imposibles / presencia contradictoria (sesión presencial en `puesto` cuando el último registro en portería es `sale` o existe un túnel VPN remoto simultáneo).

### Controles adicionales de defensa en profundidad

3. **Prohibir y eliminar contraseñas anotadas en puestos de trabajo**, rotar la clave de `mrengifo`, configurar bloqueo automático de pantalla por inactividad y restringir el acceso a historias clínicas únicamente a pacientes asignados al médico en turno (*least privilege*).
4. **Revisar las cámaras del pasillo de `CONS-2`** entre las `19:35` y las `20:10` del 17 de diciembre para identificar al responsable físico.

---

## Referencias

- **CWE-287:** *Improper Authentication*
- **CWE-308:** *Use of Single-factor Authentication*
- **CWE-778:** *Insufficient Logging* (registros no correlacionados / zonas horarias inconsistentes)
