# Reporte de Vulnerabilidad — La placa de la entrada: Avisos Chontaduro

- **Reto:** La placa de la entrada: Avisos Chontaduro (`/vdp/challenges/104`, `REVERSING · RETO 106`)
- **Categoría:** Reversing / Manufactura CNC (G-code)
- **Flag (código grabado en la placa):** `VDP{lote9_v05_ruz5a6k3h7syny}`

## Resumen

El archivo publicado por **Avisos Chontaduro** (`placa-entrada.nc`) es un programa estándar de **G-code** en texto plano con las trayectorias absolutas en milímetros (`G21`, `G90`, coordenadas `X`, `Y` y profundidad de corte `Z-0.800` / `Z-1.500`) enviadas a la fresadora CNC para grabar la placa del Conjunto Las Garzas. Lejos de ser "puros números que no dicen nada", cualquier persona que descargue el archivo puede graficar los segmentos donde la herramienta está abajo (`Z < 0`) y reconstruir visualmente, con total claridad, el texto grabado en dos renglones: **`VDP{lote9_v05_ruz5a6k3h7syny}`**.

## Pasos para reproducir

### 1. Inspeccionar la cabecera y estructura de `placa-entrada.nc`

El archivo `placa-entrada.nc` (790 líneas en texto plano) inicia configurando unidades en milímetros (`G21`), coordenadas absolutas (`G90`) y plano XY (`G17`), alternando desplazamientos rápidos con la fresa levantada (`G0 Z5.000`) y trazos de grabado con la fresa abajo (`G1 Z-0.800` / `G1 X... Y...`).

### 2. Reconstruir la trayectoria de corte en Python

El siguiente script en Python 3 (solo biblioteca estándar) extrae todos los segmentos lineales con `Z < 0` y los renderiza en un archivo SVG (`placa.svg`):

```python
import re

lines = open("placa-entrada.nc", encoding="utf-8").read().splitlines()
x, y, z = 0.0, 0.0, 5.0
segs = []
for line in lines:
    line = line.split(";")[0].split("(")[0].strip()
    if not line:
        continue
    mx = re.search(r"X([-+]?\d*\.?\d+)", line)
    my = re.search(r"Y([-+]?\d*\.?\d+)", line)
    mz = re.search(r"Z([-+]?\d*\.?\d+)", line)
    nx = float(mx.group(1)) if mx else x
    ny = float(my.group(1)) if my else y
    nz = float(mz.group(1)) if mz else z
    if nz < 0 and (nx != x or ny != y):
        segs.append((x, y, nx, ny))
    x, y, z = nx, ny, nz

xs = [p for s in segs for p in (s[0], s[2])]
ys = [p for s in segs for p in (s[1], s[3])]
minx, maxx = min(xs), max(xs)
miny, maxy = min(ys), max(ys)
scale, pad = 10, 30
w = (maxx - minx) * scale + 2 * pad
h = (maxy - miny) * scale + 2 * pad

svg = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" style="background:#fff">']
for x1, y1, x2, y2 in segs:
    px1, py1 = pad + (x1 - minx) * scale, h - (pad + (y1 - miny) * scale)
    px2, py2 = pad + (x2 - minx) * scale, h - (pad + (y2 - miny) * scale)
    svg.append(f'<line x1="{px1:.2f}" y1="{py1:.2f}" x2="{px2:.2f}" y2="{py2:.2f}" stroke="#000" stroke-width="2.5" stroke-linecap="round"/>')
svg.append("</svg>")
open("placa.svg", "w", encoding="utf-8").write("\n".join(svg))
```

### 3. Lectura del resultado

Al abrir `placa.svg` (632 segmentos de corte), se observa el contorno rectangular de la placa con cuatro orificios en las esquinas y el texto grabado en dos renglones:

- Renglón 1: `VDP{lote9_v05_`
- Renglón 2: `ruz5a6k3h7syny}`

Código completo (sin espacios): **`VDP{lote9_v05_ruz5a6k3h7syny}`**.

## Impacto

- **Compromiso de control de acceso físico:** la publicación de `placa-entrada.nc` en el sitio web del taller expuso públicamente el código real de acceso del portón del Conjunto Las Garzas, permitiendo que cualquier visitante anónimo en internet lo reconstruyera en segundos y abriera el portón sin autorización.
- **Falsa sensación de seguridad (*Security by Obscurity*):** asumir que un formato técnico como G-code ("puros números para la fresadora") no es legible para un atacante llevó a divulgar secretos de clientes en archivos de muestra.

## Remediación sugerida

1. **Retirar de inmediato el archivo publicado** y notificar al Conjunto Las Garzas para que **rote el código del portón** de forma urgente.
2. **Usar datos sintéticos en muestras públicas:** cuando el taller necesite publicar archivos `.nc` de prueba para otros talleres, generar piezas genéricas (por ejemplo, `MUESTRA-CNC` o figuras geométricas) que jamás provengan de pedidos reales de clientes.
3. **Política de manejo de trabajos de clientes:** clasificar los archivos de diseño (`.svg`, `.dxf`, `.nc`, `.gcode`) con el mismo nivel de confidencialidad que el contenido impreso/grabado; almacenarlos en repositorios internos con control de acceso y definir un periodo de retención o eliminación segura tras la entrega.

## Referencias

- CWE-200: *Exposure of Sensitive Information to an Unauthorized Actor*.
- CWE-656: *Reliance on Security Through Obscurity*.
