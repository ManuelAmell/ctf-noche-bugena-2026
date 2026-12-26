# Análisis de lógica — Reto cid 62 · Cripto · «Primos de familia: Registro Bambuco» (50 pts)

> Rol: analista de lógica/cripto (solo lectura sobre archivos locales). No se mutó estado del CTF ni
> se envió nada a la plataforma. Reto 100 % offline: **no requiere máquina**.
> Alcance autorizado: solo los archivos locales del reto en
> `/home/amell/.ctf-vdp/reto_nuevos/cid62/` y su copia extraída.

## 1. Estado inicial: entidades y datos relevantes

- **Organización:** Registro Bambuco, 12 veredas, cada una con un equipo del **mismo modelo RB-200 v1.4**.
- **Modelo de generación de llaves:** en el **primer arranque** cada equipo genera su par RSA-2048,
  guarda la privada y publica la pública.
- **Archivos del reto** (extraídos en
  `ctf-work/nuevo/reto-cid62/jugador/k03-registro-bambuco/`):
  - `llaves/equipo-01.pem … equipo-12.pem`: las 12 llaves **públicas** (n, e). Todas e=65537, n de 2048 bits.
  - `inventario.csv`: vereda, modelo, versión, `primer_arranque`, ruta de la llave de cada equipo.
  - `mensaje-equipo-09.bin`: 256 bytes = el texto cifrado para el equipo 09 (buzón de lectura pública).
  - `LEEME.md`: dice la orden exacta de cifrado (ver §2).
- **Objetivo:** con solo lo público, leer el mensaje para el equipo 09. La marca está dentro del mensaje.
- **Dato clave del inventario (la pista de negocio):**

  | equipo | vereda | primer_arranque |
  |---|---|---|
  | 04 | Los Arrayanes | **2026-11-04 10:30:02** |
  | 09 | La Ceibita | **2026-11-04 10:30:02** |

  Los equipos **04 y 09 arrancaron por primera vez en el mismo instante exacto**. Mismo modelo +
  mismo firmware + mismo segundo de arranque ⇒ el PRNG se sembró igual en ambos y reutilizaron uno de
  los dos primos RSA. Es el patrón clásico de **mala entropía en primer arranque** (Heninger «Mining
  your Ps and Qs»).

## 2. Contrato exacto de la operación (cifrado)

No hay API web; la «operación» es el cifrado RSA que hizo la central. `LEEME.md` lo fija:

```
openssl pkeyutl -encrypt -pubin -inkey llaves/equipo-09.pem \
  -pkeyopt rsa_padding_mode:oaep -in mensaje.txt -out mensaje-equipo-09.bin
```

- **Esquema:** RSA-OAEP. El `rsa_padding_mode:oaep` de OpenSSL **sin más opciones usa SHA-1** tanto en
  el hash como en MGF1, y `label` vacío. Por eso el descifrado debe usar `OAEP(MGF1(SHA1), SHA1, label=None)`.
- **Lo que el esquema «confía»:** la seguridad descansa en que `n09` no sea factorizable. El fallo no
  está en OAEP (correcto) sino en la **generación de las llaves** (primo compartido).
- **Material público disponible:** para cada equipo, `(n, e)`. Nada más hace falta.

## 3. Vector de ataque (confirmado)

**Vector único y confirmado: factorización por MCD (GCD) de módulos con primo compartido (batch-GCD).**

Si dos módulos RSA comparten un primo `p`, entonces `gcd(n_i, n_j) = p ≠ 1`, y basta una división para
obtener el otro primo de cada uno. Con `p` y `q` se reconstruye la clave privada.

Verificación ejecutada (solo lectura, `verificar.py`, batch-GCD de los 12 módulos):

```
gcd(n04, n09) = primo común de 1024 bits  (0xfe24d3bab6c8c379e9...)
p*q == n09: True       # p = gcd, q = n09 // p
```

- **Único par vulnerable:** solo `(04, 09)` comparten factor; los otros 10 módulos no comparten nada.
- **Equipos expuestos:** **04 y 09** (cualquiera de las dos privadas se recupera; en este reto interesa la 09).
- Coincide exactamente con la pista del inventario (mismo `primer_arranque`).

## 4. Plan de explotación paso a paso (para el ejecutor)

Todo es **local, offline, segundos de cómputo**. No se toca la plataforma ni ninguna máquina.
El ejecutor ya dispone de `resolver.py` y de mi `verificar.py` (ambos corren y dan la flag).

1. **Cargar** las 12 públicas con `cryptography` (o `openssl pkey -pubin -text` + parseo), quedarse con
   `(n, e)` de cada una.
2. **Batch-GCD:** calcular `gcd(n_i, n_j)` sobre todos los pares. Resultado: `gcd(n04, n09) = p` (1024 bits).
   (Alternativa equivalente: `gcd(n09, n04)` directo, ya sugerido por el inventario.)
3. **Factorizar n09:** `p = gcd`, `q = n09 // p`. Comprobar `p*q == n09`.
4. **Reconstruir privada:** `d = pow(e, -1, (p-1)*(q-1))`; construir `RSAPrivateNumbers` (dmp1, dmq1, iqmp).
5. **Descifrar** `mensaje-equipo-09.bin` con `OAEP(MGF1(SHA1), SHA1, label=None)`.
6. **Leer la marca** en el texto claro.

**Resultado (flag):**

```
VDP{lote8_k03_ruimytjb0ez9cy}
```

Mensaje completo recuperado:

```
Registro Bambuco. Para el equipo 09, vereda La Ceibita.
Código para abrir el libro de nacimientos:
VDP{lote8_k03_ruimytjb0ez9cy}
```

### Contingencias
- **Padding:** si el descifrado OAEP-SHA1 fallara, probar OAEP-SHA256 y luego PKCS#1 v1.5; pero LEEME
  fija el default de OpenSSL (SHA-1), que es el que funciona.
- No hay máquina, alarma ni límite de intentos: el reto es puramente de archivos.
- Reproducibilidad: `python3 -I verificar.py` imprime GCD, factorización y mensaje.

## 5. Impacto y remediación (para el reporte final)

- **Impacto:** cualquiera con las llaves públicas (que el registro publica) puede factorizar y
  **descifrar todo el tráfico cifrado hacia los equipos 04 y 09** y firmar/suplantar en su nombre. En
  un parque de equipos del mismo modelo, el riesgo escala a cualquier par que comparta semilla.
- **Causa raíz:** PRNG sin suficiente entropía en el primer arranque (semilla derivada del reloj/estado
  inicial idéntico), que produce primos repetidos entre equipos iguales.
- **Remediación:** sembrar el RNG con entropía de hardware real (TRNG/jitter) antes de generar llaves;
  no generar llaves en el primer arranque hasta acumular entropía; usar bibliotecas RSA que exijan
  CSPRNG sembrado; auditar el parque con batch-GCD y **re-generar y revocar** las llaves de todo equipo
  con factor compartido (04 y 09 como mínimo); rotar el mensaje/código del libro del equipo 09.

---
ECC-SKILLS-APPLIED: security-review,systematic-debugging,verification-loop — security-review: identificada la causa raíz (entropía débil en generación de llaves) y remediación (entropía HW + revocar/re-generar llaves 04 y 09); systematic-debugging: hipótesis dirigida por evidencia del inventario (mismo primer_arranque 04/09) confirmada antes de «arreglar» con batch-GCD de los 12 módulos; verification-loop: `verificar.py` corrido reproduce gcd(n04,n09)=p, p*q==n09 True y descifra OAEP-SHA1 hasta la flag VDP{lote8_k03_ruimytjb0ez9cy}.
