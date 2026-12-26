# Reto 66 · REVERSING · «Modo maestro: Torno Bandola» (46 pts) — Reporte #299

- **Evento:** CTF Noche Bug-ena de VDP.DO · Grupo AREPATECH
- **Reto / cid:** 66 / 88 (REVERSING, 46 pts)
- **Reporte:** #299 · REPORTE ACEPTADO · EXCELENTE (100 %)
- **Enviado por:** Daniel (@nosedimetuxd) · 23 dic 2026, 07:20:02 GMT-5
- **Estado:** Resuelto por el grupo (puntos canjeados)

> **Veredicto de Meow-Meow:** Buen trabajo: identifican dónde se valida el código, reconstruyen la transformación y la invierten con un script que cualquiera puede repetir, y la remediación con licencias firmadas por equipo es concreta. Como mejora menor, podrían aclarar que el código se recupera directamente del bytecode aunque no esté el listado, y ajustar la referencia CWE-602 a una más precisa para validación en cliente.

---
# Bypass de licencia por secreto codificado y lógica reversible en bytecode Python (`torno.pyc`) — Torno Bandola

**Flag / Código de licencia:** `VDP{lote8_v02_equtrw18g86cnc}`

## Resumen

El programa de control distribuido en cada memoria USB de los tornos Torno Bandola TB-3 (`torno.pyc`, compilado en Python 3.13 y desensamblado en `torno-listado.txt`) implementa la validación de licencia del **modo maestro** íntegramente en el lado del cliente mediante una transformación aritmética reversible (`(ord(letra) + 3 * lugar) ^ previo`) comparada contra una tupla fija (`tabla`) y una semilla estática (`77`) dentro de la función `revisar(codigo)`.

Compilar el código fuente a `.pyc` no cifra ni protege la lógica: las constantes y las instrucciones de bytecode son completamente legibles con el módulo estándar `dis` de Python. Al invertir la operación de `revisar`, cualquier cliente con acceso a la memoria USB puede recuperar en milisegundos el código único y compartido para todos los equipos (`VDP{lote8_v02_equtrw18g86cnc}`), desbloqueando el modo maestro (`1800`, `2400` y `3200` RPM) sin adquirir la licencia.

---

## Pasos para reproducir

### 1. Inspeccionar el bytecode distribuido en la memoria USB

El archivo `torno.pyc` puede desensamblarse directamente con Python 3.13 usando:

```bash
python3.13 -c "import dis, marshal; dis.dis(marshal.loads(open('torno.pyc', 'rb').read()[16:]))"
```

En `torno-listado.txt` (que contiene exactamente dicha salida) se observa la configuración de velocidades (`VELOCIDADES`) y las funciones `revisar` y `main`:

- **Comportamiento normal (sin licencia válida):** cuando `revisar(codigo)` devuelve `False`, `main` asigna `modo = 'taller'` y habilita únicamente `(400, 800, 1200)` vueltas por minuto.
- **Comportamiento privilegiado (licencia válida):** cuando `revisar(codigo)` devuelve `True`, `main` asigna `modo = 'maestro'` y habilita `(400, 800, 1200, 1800, 2400, 3200)` vueltas por minuto.

### 2. Reconstruir la lógica de `revisar(codigo)` desde el desensamblado

En el desensamblado de `<code object revisar, file "torno.py", line 10>` se identifican las siguientes operaciones exactas:

1. Carga la constante `tabla` de 29 enteros:
  ```python
  tabla = (27, 92, 10, 142, 246, 136, 14, 116, 36, 94, 202, 155, 205, 75, 196, 90, 255, 88, 240, 64, 45, 90, 243, 142, 240, 94, 226, 86, 135)
  ```

2. Verifica que `len(codigo) == len(tabla)` (29 caracteres); en caso contrario retorna `False`.
3. Inicializa `previo = 77`.
4. Para cada `(lugar, letra)` en `enumerate(codigo)`:
  - Calcula `valor = (ord(letra) + 3 * lugar) ^ previo`.
  - Si `valor != tabla[lugar]`, retorna `False`.
  - Actualiza `previo = valor`.

5. Si todo el bucle coincide, retorna `True`.

### 3. Invertir la transformación para recuperar el código de licencia

Dado que `valor` debe coincidir exactamente con `tabla[lugar]` en cada posición y `XOR` (`^`) es su propia inversa, se cumple:

```text
tabla[lugar] = (ord(letra) + 3 * lugar) ^ previo
=> ord(letra) = (tabla[lugar] ^ previo) - 3 * lugar
=> previo_siguiente = tabla[lugar]
```

Ejecutando la inversión y la verificación en Python:

```python
tabla = (
    27, 92, 10, 142, 246, 136, 14, 116, 36, 94,
    202, 155, 205, 75, 196, 90, 255, 88, 240, 64,
    45, 90, 243, 142, 240, 94, 226, 86, 135
)

previo = 77
codigo = ""
for lugar, t in enumerate(tabla):
    codigo += chr((t ^ previo) - 3 * lugar)
    previo = t

print(codigo)  # VDP{lote8_v02_equtrw18g86cnc}
```

### 4. Verificar el código recuperado

Al evaluar `revisar("VDP{lote8_v02_equtrw18g86cnc}")`, la función devuelve `True`, activando el `Modo maestro` con las velocidades `400, 800, 1200, 1800, 2400, 3200`.

---

## Impacto

- **Evasión completa del esquema de licenciamiento:** cualquier usuario con acceso a la memoria USB incluida con el torno puede extraer el código maestro sin pagar la licencia y habilitar las velocidades superiores (`1800`, `2400` y `3200` RPM).
- **Alcance global y reutilización ilimitada:** debido a que el código es único e idéntico para todos los clientes, una vez extraído funciona en cualquier unidad TB-3 sin restricción por número de serie ni expiración, pudiendo compartirse públicamente.
- **Confianza errónea en la compilación `.pyc`:** la ausencia del código fuente original llevó a asumir erróneamente que el archivo compilado protegía el secreto (*security through obscurity*).

---

## Remediación sugerida

### Corrección de la causa raíz

1. **Eliminar el secreto compartido y la validación por ofuscación en cliente:**
  - No almacenar códigos maestros estáticos ni comparaciones reversibles (XOR/desplazamientos) dentro del software distribuido al cliente, ya que el bytecode Python (`.pyc`) es trivialmente inspeccionable.

2. **Implementar licencias firmadas asimétricamente por equipo:**
  - Generar licencias individuales vinculadas al **identificador único o número de serie del torno** y firmadas con una **clave privada** en el servidor de Torno Bandola (por ejemplo, usando Ed25519 o ECDSA).
  - El programa del torno solo debe contener la **clave pública** para verificar la autenticidad de la firma de la licencia, de modo que leer el `.pyc` no permita forjar licencias ni reutilizar una licencia en otros tornos.

3. **Separar la distribución de funciones si el entorno es totalmente desconectado:**
  - Si el hardware no valida firmas en firmware protegido, no incluir las funcionalidades licenciadas en las memorias USB básicas; entregar el módulo o firmware de modo maestro únicamente tras la compra, o validar la activación contra un servidor en línea.

### Controles adicionales de defensa en profundidad

1. **Gestión de código fuente e integridad:** mantener el código fuente bajo control de versiones (Git) y firmar criptográficamente los artefactos distribuidos en las memorias USB para evitar manipulaciones locales del propio archivo `.pyc`.

---

## Referencias

- **CWE-798:** *Use of Hard-coded Credentials*
- **CWE-602:** *Client-Side Enforcement of Server-Side Security*
- **CWE-656:** *Reliance on Security Through Obscurity*
