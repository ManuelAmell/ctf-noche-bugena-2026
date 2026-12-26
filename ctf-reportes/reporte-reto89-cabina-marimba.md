# Exposición de pulsaciones de teclado en captura USB (`usbmon` / `ruido-consola.pcap`) — Cabina Marimba

**Flag / Clave del transmisor:** `VDP{lote8_n01_1wu9kvwu86fkwk}`

## Resumen

Al diagnosticar el ruido del canal 3 de la consola de sonido, Arley capturó el tráfico del bus USB completo (`ruido-consola.pcap`, formato `LINKTYPE_USB_LINUX_MMAPPED` / `usbmon`, link-layer type `220`) mientras la consola, el ratón y el teclado estaban conectados al mismo concentrador USB de cuatro puertos, y subió la captura íntegra a un foro público.

Aunque la consola no transmite audio ni archivos, el archivo `ruido-consola.pcap` registró también las transferencias de interrupción (`URB_INTERRUPT in`) de todos los dispositivos del concentrador, incluyendo **472 reportes HID de 8 bytes del teclado** (`bus 1, dispositivo 7, endpoint 0x81`, distribución US). Al decodificar los códigos de barrido USB HID (*HID Usage IDs*), se reconstruye exactamente el mensaje que Dayra escribió durante la grabación, revelando la clave del transmisor: `VDP{lote8_n01_1wu9kvwu86fkwk}`.

---

## Pasos para reproducir

### 1. Identificar los dispositivos USB capturados en `ruido-consola.pcap`

Inspeccionando la cabecera PCAP (`link = 220`, `LINKTYPE_USB_LINUX_MMAPPED` con cabecera `usbmon` de 64 bytes) y agrupando los paquetes completados (`type == 'C'`, `xfer_type == 1` *Interrupt*, `ep == 0x81`):

- **Dispositivo `5` (`bus 1, dev 5, ep 0x81`):** 993 paquetes de 16 bytes (consola de 8 canales).
- **Dispositivo `6` (`bus 1, dev 6, ep 0x81`):** 197 paquetes de 4 bytes (ratón).
- **Dispositivo `7` (`bus 1, dev 7, ep 0x81`):** 472 paquetes de **8 bytes** (teclado USB HID estándar: `[modificador, reservado, tecla1..tecla6]`).

*(Contraste: si se filtra únicamente `usb.device_address == 5` en Wireshark, solo se observan las tramas de 16 bytes de la consola; al incluir todo el bus, queda expuesto `dev 7`).*

### 2. Decodificar las pulsaciones del teclado (`dev 7`) según la distribución US

Según `equipo-cabina.txt`, el teclado usa distribución inglés de Estados Unidos (`us`). Ejecutando en Python el decodificador de códigos HID (`0x04`–`0x38`, aplicando `Shift` cuando `mod & 0x22 != 0` y procesando `Backspace` `0x2a` solo en flancos de nueva pulsación):

```python
import struct

HID = {
    0x04:('a','A'), 0x05:('b','B'), 0x06:('c','C'), 0x07:('d','D'), 0x08:('e','E'),
    0x09:('f','F'), 0x0a:('g','G'), 0x0b:('h','H'), 0x0c:('i','I'), 0x0d:('j','J'),
    0x0e:('k','K'), 0x0f:('l','L'), 0x10:('m','M'), 0x11:('n','N'), 0x12:('o','O'),
    0x13:('p','P'), 0x14:('q','Q'), 0x15:('r','R'), 0x16:('s','S'), 0x17:('t','T'),
    0x18:('u','U'), 0x19:('v','V'), 0x1a:('w','W'), 0x1b:('x','X'), 0x1c:('y','Y'),
    0x1d:('z','Z'), 0x1e:('1','!'), 0x1f:('2','@'), 0x20:('3','#'), 0x21:('4','$'),
    0x22:('5','%'), 0x23:('6','^'), 0x24:('7','&'), 0x25:('8','*'), 0x26:('9','('),
    0x27:('0',')'), 0x28:('\n','\n'), 0x2a:('\b','\b'), 0x2c:(' ',' '),
    0x2d:('-','_'), 0x2f:('[','{'), 0x30:(']','}'), 0x33:(';',':'), 0x36:(',','<'), 0x37:('.','>')
}

data = open('ruido-consola.pcap', 'rb').read()
off, prev_keys, buf = 24, set(), []
while off + 16 <= len(data):
    incl_len = struct.unpack('<I', data[off+8:off+12])[0]
    pkt = data[off+16 : off+16+incl_len]
    off += 16 + incl_len
    _, typ, xfer, ep, dev = struct.unpack('<QBBBB', pkt[:12])
    payload = pkt[64:]
    if typ == ord('C') and xfer == 1 and ep == 0x81 and dev == 7 and len(payload) == 8:
        shift = bool(payload[0] & 0x22)
        keys = set(k for k in payload[2:] if k != 0)
        for k in payload[2:]:
            if k != 0 and k not in prev_keys and k in HID:
                ch = HID[k][1 if shift else 0]
                if ch == '\b':
                    if buf: buf.pop()
                else:
                    buf.append(ch)
        prev_keys = keys

print(''.join(buf))
```

**Salida obtenida:**

```text
Nayibe, la promo de las seis ya quedo lista.
El ruido sigue en el canal 3. ojo: no suba ese canal.
La clave del transmisor, para salir al aire:
VDP{lote8_n01_1wu9kvwu86fkwk}
Cuando la copie, borre esta nota.
```

---

## Impacto

- **Toma de control del transmisor de la emisora:** cualquiera que descargó `ruido-consola.pcap` del foro público obtuvo la clave real del transmisor (`VDP{lote8_n01_1wu9kvwu86fkwk}`), permitiendo emitir programación no autorizada al aire.
- **Exposición de toda la actividad escrita durante la captura:** cualquier contraseña, mensaje o comando tecleado durante ese minuto quedó registrado en claro en la captura USB.

---

## Remediación sugerida

### Acciones inmediatas y corrección de la causa raíz

1. **Cambiar de inmediato la clave del transmisor** (invalidar `VDP{lote8_n01_1wu9kvwu86fkwk}`) y retirar `ruido-consola.pcap` del foro público.
2. **Aislar la captura al dispositivo específico y no operar el equipo durante el diagnóstico:**
   - Al capturar tráfico USB con `usbmon` / Wireshark para soporte de un periférico, filtrar estrictamente por el bus/dirección del dispositivo objetivo (en este caso, la consola `dev 5`) o desconectar/no utilizar teclado ni otros dispositivos sensibles durante la prueba.
   - Mejor aún: realizar la prueba en un equipo dedicado sin sesiones abiertas ni trabajo en paralelo.

### Controles adicionales de defensa en profundidad

3. **Inspeccionar toda captura antes de publicarla:** verificar en Wireshark que el archivo exportado contenga únicamente los paquetes del dispositivo de interés (`File → Export Specified Packets`).
4. **No compartir ni escribir contraseñas en notas de texto plano:** utilizar un gestor de contraseñas y rotar credenciales periódicamente o ante cualquier incidente.

---

## Referencias

- **CWE-200:** *Exposure of Sensitive Information to an Unauthorized Actor*
- **CWE-532:** *Insertion of Sensitive Information into Log File*
