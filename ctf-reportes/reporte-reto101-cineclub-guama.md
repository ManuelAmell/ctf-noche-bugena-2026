# Reconstrucción de afiche secreto por descarga HTTP sin cifrado en fragmentos `206 Partial Content` (`red-del-salon.pcap`) — Cineclub Guama

**Flag / Código de entrada:** `VDP{lote9_n05_urei9xa6nfpba5}`

## Resumen

La pantalla del salón (`192.168.40.21`) descarga el afiche de la función sorpresa (`/afiches/funcion-22.png`, `441.210` bytes) desde el servidor de cartelera `cartelera.guama.test` (`192.168.40.5`) mediante **HTTP en texto claro (puerto `80`, sin TLS)** compartiendo la misma red wifi que el público (`192.168.40.63` y `192.168.40.88`).

Aunque en el registro del servidor no apareció una descarga única completa (`200 OK` de `441.210` bytes), la pantalla solicitó el archivo en **8 peticiones parciales por rangos de bytes** (`Range: bytes=...`), recibiendo respuestas `HTTP/1.1 206 Partial Content` (de `57.344` bytes cada una, salvo el último tramo de `39.802` bytes y una repetición del segundo tramo). Cualquier persona conectada al wifi pudo capturar esas respuestas en texto claro, reensamblar los 8 rangos contiguos en su desplazamiento `Content-Range` y recuperar íntegramente `funcion-22.png` con el código `VDP{lote9_n05_urei9xa6nfpba5}` antes de la función.

---

## Pasos para reproducir

### 1. Identificar el tráfico HTTP en claro y los rangos `206 Partial Content`

Analizando `red-del-salon.pcap`, la comunicación entre `192.168.40.21` (pantalla) y `192.168.40.5:80` (`cartelera.guama.test`) ocurre en HTTP sin cifrar:

- Peticiones iniciales: `GET /pantalla` y `GET /afiches/funcion-22.png` con cabecera `Range`.
- Respuestas del servidor `192.168.40.5:80` con `HTTP/1.1 206 Partial Content` y `Content-Range`:
  1. `0-57343/441210` (`57.344` bytes)
  2. `57344-114687/441210` (`57.344` bytes, solicitada dos veces)
  3. `114688-172031/441210` (`57.344` bytes)
  4. `172032-229375/441210` (`57.344` bytes)
  5. `229376-286719/441210` (`57.344` bytes)
  6. `286720-344063/441210` (`57.344` bytes)
  7. `344064-401407/441210` (`57.344` bytes)
  8. `401408-441209/441210` (`39.802` bytes)

*(Contraste: aunque cada respuesta individual en el log del servidor es parcial y no completa los `441.210` bytes por sí sola, la unión de los 8 rangos cubre del byte `0` al `441.209` sin huecos).*

### 2. Reensamblar el archivo PNG completo desde `red-del-salon.pcap`

Ejecutando en Python para reconstruir los flujos TCP y ubicar cada respuesta `206` en su desplazamiento `Content-Range`:

```python
import re, struct

data = open('red-del-salon.pcap', 'rb').read()
off, streams = 24, {}
while off + 16 <= len(data):
    incl_len = struct.unpack('<I', data[off+8:off+12])[0]
    pkt = data[off+16 : off+16+incl_len]
    off += 16 + incl_len
    if struct.unpack('>H', pkt[12:14])[0] != 0x0800: continue
    ip = pkt[14:]
    ihl = (ip[0] & 0x0f) * 4
    if ip[9] != 6: continue
    src = '.'.join(map(str, ip[12:16]))
    dst = '.'.join(map(str, ip[16:20]))
    tcp = ip[ihl:]
    sport, dport, seq = struct.unpack('>HHI', tcp[:8])
    payload = tcp[(tcp[12] >> 4) * 4:]
    if not payload: continue
    key = tuple(sorted([(src, sport), (dst, dport)]))
    streams.setdefault(key, []).append((src, sport, seq, payload))

out = bytearray(441210)
for pkts in streams.values():
    dirs = {}
    for src, sport, seq, pl in pkts:
        dirs.setdefault((src, sport), {})[seq] = pl
    for (src, sport), seq_map in dirs.items():
        if src == '192.168.40.5' and sport == 80:
            buf = b''.join(seq_map[s] for s in sorted(seq_map))
            pos = 0
            while (idx := buf.find(b'HTTP/1.1 ', pos)) != -1:
                hdr_end = buf.find(b'\r\n\r\n', idx)
                hdr = buf[idx:hdr_end].decode('latin1')
                cl = int(re.search(r'Content-Length:\s*(\d+)', hdr, re.I).group(1))
                body = buf[hdr_end+4 : hdr_end+4+cl]
                cr = re.search(r'Content-Range:\s*bytes\s+(\d+)-(\d+)/(\d+)', hdr, re.I)
                if cr:
                    s = int(cr.group(1))
                    out[s : s+len(body)] = body
                pos = hdr_end + 4 + len(body)

open('afiche.png', 'wb').write(out)
print('PNG:', bytes(out[:8]).hex(), bytes(out[-12:]).hex())
```

### 3. Leer el código de entrada en `afiche.png`

Al abrir `afiche.png` (`441.210` bytes, cabecera `89504e470d0a1a0a` y cierre `IEND`), se visualiza el afiche *CINECLUB GUAMA · Función sorpresa · martes 22, 7:30 p. m.* con el texto:
`Código de entrada de los socios: VDP{lote9_n05_urei9xa6nfpba5}`.

---

## Impacto

- **Acceso gratuito no autorizado al cineclub:** más de treinta personas conectadas a la red wifi del salón pudieron capturar la descarga en claro, reconstruir el afiche antes de la función y entrar gratis usando `VDP{lote9_n05_urei9xa6nfpba5}`.
- **Falsa sensación de seguridad en los registros:** verificar únicamente que no hubo respuestas `200 OK` completas oculta la transferencia íntegra realizada por rangos `206 Partial Content`.

---

## Remediación sugerida

### Corrección de la causa raíz

1. **Cifrar el tráfico con HTTPS (TLS) entre la pantalla y `cartelera.guama.test`:**
   - Habilitar TLS en `192.168.40.5` (puerto `443`), redirigir o desactivar HTTP en texto claro (puerto `80`) y validar el certificado en la pantalla para impedir la captura pasiva en la red wifi.
2. **Segmentar la red wifi del público de los dispositivos internos:**
   - Colocar la pantalla (`192.168.40.21`) y el servidor de cartelera (`192.168.40.5`) en una VLAN interna aislada de la red wifi de invitados (`192.168.40.63`, `.88`) con reglas de firewall y *client isolation*.

### Controles adicionales de defensa en profundidad

3. **Autenticación en el servidor de cartelera:** exigir un token/credencial de la pantalla para descargar `/afiches/*` (y en el acceso al cineclub, usar pases individuales por socio en lugar de un código único reutilizable).
4. **Rotar el código de entrada** (`VDP{lote9_n05_urei9xa6nfpba5}`) antes de la función.

---

## Referencias

- **CWE-319:** *Cleartext Transmission of Sensitive Information*
- **CWE-200:** *Exposure of Sensitive Information to an Unauthorized Actor*
- **OWASP Top 10 (A02:2021):** *Cryptographic Failures*
