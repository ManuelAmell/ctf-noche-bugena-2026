# Reporte de Vulnerabilidad — Carné al día: Gimnasio Borojó

- **Reto:** Carné al día: Gimnasio Borojó (`/vdp/challenges/101`, `CÓDIGO · RETO 104`)
- **Categoría:** Código (Análisis de código fuente / lógica de fechas)
- **Versión auditada:** `borojo-torniquete` `2.1.0`

## Resumen

El software de control de acceso del **Gimnasio Borojó** (`borojo-torniquete` v2.1.0) evalúa la vigencia de los carnés mediante una **comparación lexicográfica de cadenas** en formato `DD/MM/AAAA`, en lugar de comparar objetos `datetime.date`.

En el archivo `borojo/carnes.py`, método `Carne.vigente` (líneas 20–22):

```python
def vigente(self, momento: datetime) -> bool:
    """El carné sirve hasta el día en que vence, inclusive."""
    return self.vence >= impresa(momento)
```

Como `fechas.impresa(momento)` (`borojo/fechas.py`, líneas 7–9) devuelve la fecha como texto `"DD/MM/AAAA"` (por ejemplo, `"24/12/2026"`), Python compara los caracteres de izquierda a derecha empezando por el día (`DD`), ignorando primero el mes (`MM`) y el año (`AAAA`). Para el **24 de diciembre de 2026** (`"24/12/2026"`):

- **Deja pasar a carnés vencidos** cuyo día del mes sea `>= 24` (`25`–`31`), aunque correspondan a meses anteriores:
  - **G-1006 (Wilson Cravo)**, vence `30/09/2026` (vencido hace casi 3 meses): `"30/09/2026" >= "24/12/2026"` evalúa `True` → **ABRE sin deber**.
  - **G-1007 (Amparo Sinú)**, vence `31/01/2026` (vencido hace casi 11 meses): `"31/01/2026" >= "24/12/2026"` evalúa `True` → **ABRE sin deber**.
- **Deja afuera a afiliados vigentes** que pagaron por adelantado hasta 2027, porque su día del mes es `< 24`:
  - **G-1002 (Fabio Tumaco)**, vence `10/01/2027`: `"10/01/2027" >= "24/12/2026"` evalúa `False` → **NO ABRE** (*Carné vencido*).
  - **G-1008 (Iván Guapi)**, vence `05/02/2027`: `"05/02/2027" >= "24/12/2026"` evalúa `False` → **NO ABRE** (*Carné vencido*).

## Pasos para reproducir

### 1. Inspección del código afectado

- `borojo/fechas.py`:
  - `FORMATO = "%d/%m/%Y"` (línea 4).
  - `impresa(momento: datetime) -> str` (líneas 7–9): retorna `momento.strftime(FORMATO)`.
- `borojo/carnes.py`:
  - `Carne.vigente(self, momento: datetime) -> bool` (líneas 20–22): ejecuta `return self.vence >= impresa(momento)` comparando dos cadenas `DD/MM/AAAA`.
- `borojo/torniquete.py`:
  - `Torniquete.pasar(self, numero: str, momento: datetime) -> str` (línea 26): llama a `if not carne.vigente(momento): raise NoPasa("Carné vencido: renuévelo en la administración")`.

### 2. Ejecución de pruebas existentes y verificación de los 9 carnés el `2026-12-24`

Comandos ejecutados desde `borojo-torniquete/` en un directorio temporal:

```sh
cd borojo-torniquete
python3 -m unittest -v
T="$(mktemp -d)"
python3 -m borojo iniciar --lab "$T/lab"
python3 -m borojo carnes  --lab "$T/lab"
for c in G-1001 G-1002 G-1003 G-1004 G-1005 G-1006 G-1007 G-1008 G-1009; do
  echo "=== $c ==="
  python3 -m borojo pasar --lab "$T/lab" --carne "$c" --momento 2026-12-24T07:00 || true
done
rm -rf "$T"
```

Salida observada:

```text
test_el_ultimo_dia_todavia_sirve (tests.test_torniquete.Puerta.test_el_ultimo_dia_todavia_sirve) ... ok
test_fechas_mal_escritas (tests.test_torniquete.Puerta.test_fechas_mal_escritas) ... ok
test_la_muestra_carga (tests.test_torniquete.Puerta.test_la_muestra_carga) ... ok
test_no_se_presta_en_la_puerta (tests.test_torniquete.Puerta.test_no_se_presta_en_la_puerta) ... ok
test_suspendido_y_desconocido_no_pasan (tests.test_torniquete.Puerta.test_suspendido_y_desconocido_no_pasan) ... ok
test_vencido_ayer_no_pasa (tests.test_torniquete.Puerta.test_vencido_ayer_no_pasa) ... ok
test_vigente_pasa (tests.test_torniquete.Puerta.test_vigente_pasa) ... ok

----------------------------------------------------------------------
Ran 7 tests in 0.009s

OK
Listo: /tmp/oacp-1000/d8077c61/run-HdzFrH/tmp.CUfC5b5dfF/lab
G-1001  vence 28/12/2026  activo      Nelly Guáimaro
G-1002  vence 10/01/2027  activo      Fabio Tumaco
G-1003  vence 24/12/2026  activo      Inés Chitagá
G-1004  vence 23/12/2026  activo      Raúl Morrosquillo
G-1005  vence 15/11/2026  activo      Gloria Timbiquí
G-1006  vence 30/09/2026  activo      Wilson Cravo
G-1007  vence 31/01/2026  activo      Amparo Sinú
G-1008  vence 05/02/2027  activo      Iván Guapi
G-1009  vence 31/12/2026  suspendido  Lucía Anchicayá
=== G-1001 ===
ABRE · G-1001 · Nelly Guáimaro
=== G-1002 ===
NO ABRE · G-1002 · Carné vencido: renuévelo en la administración
=== G-1003 ===
ABRE · G-1003 · Inés Chitagá
=== G-1004 ===
NO ABRE · G-1004 · Carné vencido: renuévelo en la administración
=== G-1005 ===
NO ABRE · G-1005 · Carné vencido: renuévelo en la administración
=== G-1006 ===
ABRE · G-1006 · Wilson Cravo
=== G-1007 ===
ABRE · G-1007 · Amparo Sinú
=== G-1008 ===
NO ABRE · G-1008 · Carné vencido: renuévelo en la administración
=== G-1009 ===
NO ABRE · G-1009 · Carné suspendido: pase por la administración
```

## Impacto

- **Fallo de control de acceso físico (Falsos Positivos):** personas con membresía vencida (ej. `G-1006` vencido el `30/09/2026` y `G-1007` vencido el `31/01/2026`) ingresan libremente al gimnasio sin pagar siempre que el día de vencimiento sea mayor o igual al día actual.
- **Denegación de servicio a clientes legítimos (Falsos Negativos):** afiliados al día que pagaron por adelantado (ej. `G-1002` hasta `10/01/2027` y `G-1008` hasta `05/02/2027`) quedan bloqueados en la puerta cuando el día del mes actual supera al día de su fecha de vencimiento.
- **Cobertura engañosa de pruebas:** las 7 pruebas unitarias existentes pasan porque probablemente solo prueban fechas dentro del mismo mes y año, donde la comparación lexicográfica coincide por accidente con el orden cronológico.

## Remediación sugerida

1. **Comparar fechas reales (`datetime.date`), no cadenas `DD/MM/AAAA`:**
   - En `borojo/fechas.py`, añadir una función `a_fecha(texto: str) -> date` que parsee `datetime.strptime(texto, FORMATO).date()`.
   - En `borojo/carnes.py` (`Carne.vigente`, línea 22), reemplazar la comparación de texto por comparación cronológica:
     ```python
     from .fechas import a_fecha
     ...
     def vigente(self, momento: datetime) -> bool:
         """El carné sirve hasta el día en que vence, inclusive."""
         return a_fecha(self.vence) >= momento.date()
     ```
2. **Pruebas para comprobar el arreglo (`tests/test_torniquete.py`):**
   - Añadir un caso de prueba que evalúe el `2026-12-24T07:00` sobre carnés de distintos meses y años:
     - Debe **abrir** para `G-1001` (`28/12/2026`), `G-1003` (`24/12/2026`, día límite inclusive), `G-1002` (`10/01/2027`) y `G-1008` (`05/02/2027`).
     - Debe **lanzar `NoPasa`** para `G-1004` (`23/12/2026`), `G-1005` (`15/11/2026`), `G-1006` (`30/09/2026`), `G-1007` (`31/01/2026`) y `G-1009` (suspendido).
   - Ejecutar `python3 -m unittest -v` y verificar que todas las pruebas pasen.

## Referencias

- CWE-840: *Business Logic Errors*.
- CWE-697: *Incorrect Comparison*.
