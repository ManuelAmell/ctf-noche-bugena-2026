# Recuperación de imagen eliminada (`CROQUIS.PNG`) en sistema de archivos FAT16 (`memoria-usb.img`) — Topografía Zapote

**Flag / Código del candado:** `VDP{lote9_f08_97qao1peht59h8}`

## Resumen

Antes de entregar la memoria USB (`memoria-usb.img`, 8 MB, sistema de archivos **FAT16**) al cliente, el topógrafo Arnulfo borró el archivo interno `CROQUIS.PNG` de forma lógica (eliminación normal del sistema de archivos). En FAT16, borrar un archivo únicamente marca el primer byte de su entrada en el directorio raíz con `0xE5` y libera sus clústeres en la tabla FAT, **sin sobrescribir los sectores de datos**.

Al inspeccionar el directorio raíz (`0x8200`) de `memoria-usb.img`, se encuentra la entrada eliminada `?ROQUIS.PNG` apuntando al clúster inicial `8` (`0xda00`, tamaño `83.035` bytes). Tallando (*file carving*) esos `83.035` bytes contiguos se recupera íntegro el archivo PNG `croquis.png` (*CROQUIS INTERNO · Finca La Guadua*), que muestra la ubicación de la caja de equipos y el código del candado: `VDP{lote9_f08_97qao1peht59h8}`.

---

## Pasos para reproducir

### 1. Contraste explícito: vista normal de la memoria vs. directorio raíz FAT16

- **Vista normal (archivos activos visibles al montar `memoria-usb.img`):** únicamente aparecen los tres archivos del cliente: `PUNTOS.CSV` (5.963 bytes), `PLANO.PNG` (74.330 bytes) y `ENTREGA.TXT` (212 bytes).
- **Análisis de la estructura FAT16 en Python:**
  - Sector de arranque: `512` bytes/sector, `2` sectores/clúster (`1.024` bytes/clúster), `1` sector reservado, `2` FATs de `32` sectores, `512` entradas de directorio raíz.
  - Desplazamiento del directorio raíz: `(1 + 2 × 32) × 512 = 0x8200`.
  - Inicio del área de datos (clúster `2`): `0x8200 + 512 × 32 = 0xc200`.

```python
import struct

img = open('memoria-usb.img', 'rb').read()
bps, spc, rsv, nfats, nroot, _, _, spf = struct.unpack('<HBHBHHBH', img[11:24])
root_off = (rsv + nfats * spf) * bps
data_off = root_off + nroot * 32

for i in range(nroot):
    ent = img[root_off + i*32 : root_off + (i+1)*32]
    if ent[0] == 0: break
    if ent[11] == 0x0f: continue
    status = 'DEL' if ent[0] == 0xe5 else 'ACT'
    name = (b'?' + ent[1:8] if ent[0] == 0xe5 else ent[0:8]).decode('latin1').rstrip()
    ext = ent[8:11].decode('latin1').rstrip()
    clus, size = struct.unpack('<HI', ent[26:32])
    off = data_off + (clus - 2) * spc * bps if clus >= 2 else 0
    print(f'{status}: {name}.{ext} clus={clus} size={size} off={off:#x}')
```

**Salida:**

```text
ACT: ZAPOTE. clus=0 size=0 off=0x0
ACT: PUNTOS.CSV clus=2 size=5963 off=0xc200
DEL: ?ROQUIS.PNG clus=8 size=83035 off=0xda00
ACT: PLANO.PNG clus=90 size=74330 off=0x22200
ACT: ENTREGA.TXT clus=163 size=212 off=0x34600
```

### 2. Recuperar `CROQUIS.PNG` y leer el código del candado

Como `PLANO.PNG` comienza en el clúster `90` (`0x22200`) y `83.035` bytes ocupan `82` clústeres (`8 + 82 = 90`), los datos de `?ROQUIS.PNG` permanecieron contiguos e intactos entre `0xda00` y `0xda00 + 83035`:

```python
img = open('memoria-usb.img', 'rb').read()
png = img[0xda00 : 0xda00 + 83035]
open('croquis.png', 'wb').write(png)
print('Cabecera:', png[:8].hex(), 'Fin:', png[-12:].hex())
```

El archivo `croquis.png` abre sin errores (cabecera PNG `89504e470d0a1a0a` y cierre `IEND`) y muestra *CROQUIS INTERNO · Finca La Guadua* con el texto:
`Uso interno. Código del candado de la caja: VDP{lote9_f08_97qao1peht59h8}`.

---

## Impacto

- **Robo de equipos de topografía en la finca:** cualquier persona por cuyas manos pasó la memoria USB pudo recuperar el croquis eliminado, ubicar la caja de equipos y abrir el candado con la clave `VDP{lote9_f08_97qao1peht59h8}` sin forzarlo.
- **Fuga inadvertida de datos internos:** confiar en el borrado lógico del sistema operativo deja íntegros todos los archivos previos en la memoria.

---

## Remediación sugerida

### Corrección de la causa raíz

1. **Entregar siempre una memoria nueva o saneada criptográficamente / con borrado seguro:**
   - Para entregas a clientes, usar una memoria dedicada que nunca haya almacenado archivos internos, o realizar un **formato completo con sobrescritura** (ceros/aleatorio en todo el volumen, no formato rápido ni simple `rm`/borrar) antes de copiar los archivos del cliente.
2. **Cambiar de inmediato el código del candado** (`VDP{lote9_f08_97qao1peht59h8}`) y nunca guardar claves físicas ni documentos internos en memorias de campo compartidas.

### Controles adicionales de defensa en profundidad

3. **Cifrado de volumen en memorias de trabajo** (por ejemplo, BitLocker/LUKS) para que los archivos de campo nunca queden en claro si una memoria se extravía o se reutiliza.
4. **Entregas digitales autenticadas:** preferir enlaces de descarga temporales con acceso controlado en lugar de memorias USB físicas reutilizadas.

---

## Referencias

- **CWE-459:** *Incomplete Cleanup*
- **CWE-200:** *Exposure of Sensitive Information to an Unauthorized Actor*
- **NIST SP 800-88 Rev. 1:** *Guidelines for Media Sanitization*
