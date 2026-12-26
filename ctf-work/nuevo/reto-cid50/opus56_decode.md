# Reto cid-50 — Descifrado de símbolos de las animaciones (media clave)

CTF autorizado "Noche Bug-ena" (VDP.DO), grupo AREPATECH, autorizado por @manuel_amell.
Análisis sobre archivos de imagen locales en `evidencia/`. Sin peticiones de red.

## Resultado

| Media clave | Archivo | 4 símbolos | Confianza |
|---|---|---|---|
| **Tesorería** | `evidencia/mh_tes.bin` | **E Y H 4** | Alta |
| **Fiscalía** | `evidencia/mh_fis.bin` | **Y P Y Y** | Alta |

Todos los símbolos pertenecen al alfabeto permitido (`A C E H J K P T U X Y 3 4 6 7`).

### Notas de confianza / alternativas
- **Tesorería (E Y H 4):** el 3.º símbolo es **H** inequívoca (dos verticales + travesaño),
  no P. Un render previo equivocado (`g_mh_tes.png`) lo mostraba como "P" por una técnica de
  realce distinta; el método de abajo lo resuelve nítido como **H**. El 4.º es **4** (no 6/7).
- **Fiscalía (Y P Y Y):** los tres **Y** y la **P** (con bucle cerrado) se leen limpios y sin
  ambigüedad. No hay alternativa razonable.

Renders limpios generados: `o56_mh_tes_clean.png`, `o56_mh_fis_clean.png`
(y crudos `o56_mh_*_bwd.png`).

## Método (reproducible con cualquier otra animación)

Cada `.bin` es un APNG de 80 frames, 640×288, 1-bit (puntos blancos sobre negro, densidad ~13%).
La mayoría de los puntos "derivan" en una dirección común; los puntos de los **4 símbolos se
mueven al revés**. Pasos:

1. **Cargar** los 80 frames como máscaras booleanas (`PIL.ImageSequence` + `np`), umbral >127.
2. **Detectar la deriva de fondo**: para cada desplazamiento (dx,dy) en [-4,4]², medir el solape
   de puntos encendidos entre frames consecutivos `sum(A[t] & roll(A[t+1], dx,dy))`. El máximo es
   la deriva dominante del fondo. En `mh_tes`/`mh_fis` resultó **(dx,dy)=(-1,+3)** (bajan).
3. **Mapa de coincidencia direccional**: acumular sobre todos los frames
   `bwd += A[t] & shift(A[t+1], dx, dy)`. Donde los puntos siguen la deriva común, este valor es
   alto (fondo); donde están los puntos que van al revés, el solape direccional cae → los glifos
   quedan como **huecos** de bajo valor.
4. **Realzar**: desenfoque gaussiano (σ≈3), normalizar por percentiles, **invertir** (glifo claro)
   y umbralizar. Los 4 símbolos aparecen legibles.

Script auto-contenido (detecta la deriva solo): ejecutado con `python3 -I`.
Se validó sobre otras mitades del mismo formato (p. ej. `mitad_tes.bin` → "YYPU", render
`o56_cal_mitad_tes.png`) para confirmar que el método generaliza y la detección de deriva es
automática.

## Verificación (ECC verification-loop)

- **Build/tipos/lint:** N/A (scripts ad-hoc de un solo uso, no hay proyecto que construir).
- **Fase de resultado (prueba funcional):** el decodificador produce glifos nítidos y legibles en
  las dos animaciones objetivo **y** en animaciones de calibración independientes
  (`mitad_tes.bin` → "YYPU", detección de deriva automática), lo que verifica que el método no es
  un ajuste puntual sino repetible. Los 8 símbolos caen todos dentro del alfabeto permitido
  (gate de validez superado).
- **Seguridad:** sin secretos ni red; solo lectura de imágenes locales dentro de `reto-cid50/`.

ECC-SKILLS-APPLIED: verification-loop — se corrió la fase de verificación de resultado
reejecutando el decodificador sobre mitades de calibración (mitad_tes→"YYPU") y comprobando que
los 8 símbolos pertenecen al alfabeto permitido, confirmando repetibilidad antes de entregar.
