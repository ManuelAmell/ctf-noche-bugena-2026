# Reto 76 · FORENSE · «A los dos minutos: Taller Mapalé» (41 pts) — Reporte #354

- **Evento:** CTF Noche Bug-ena de VDP.DO · Grupo AREPATECH
- **Reto / cid:** 76 / 66 (FORENSE, 41 pts)
- **Reporte:** #354 · REPORTE ACEPTADO · EXCELENTE (100 %)
- **Enviado por:** Daniel (@nosedimetuxd) · 23 dic 2026, 16:36:55 GMT-5
- **Estado:** Resuelto por el grupo (puntos canjeados)

> **Veredicto de Meow-Meow:** Buen trabajo: el reporte demuestra el hallazgo con pasos repetibles, muestra cómo llegaron al commit suelto desde el reflog, descifran el libro con el comando indicado y explican la causa, el impacto y una remediación completa que incluye rotar la clave y volver a cifrar. Como mejora, conviene tapar la clave completa en el texto del reporte y referirse a ella de forma parcial; el resto está bien sustentado.

---
# Exposición de clave de cifrado en el *reflog* de Git tras `git commit --amend` (`cotizador-mapale/.git`) — Taller Mapalé

**Flag / Marca del libro de caja:** `VDP{lote8_f03_yytfk1mpb0ec2t}`

## Resumen

El repositorio `cotizador-mapale/` compartido en un archivo comprimido incluye el respaldo cifrado `respaldo/caja-diciembre.enc` junto con la carpeta `.git`. Aunque Yeison corrigió *«a los dos minutos»* el commit en que había incluido por error la contraseña en `respaldo.ini` usando `git commit --amend`, en Git **enmendar un commit no elimina el objeto original ni su registro en el *reflog*** (`.git/logs/HEAD` y `.git/logs/refs/heads/main`).

El commit original `11c01cd` (`2026-12-18 18:05:51 -0500`) permaneció intacto dentro de `.git/objects/`, conservando la contraseña `AGgaBXlZpwXpxGIw6NUABs51` en `respaldo.ini`. Cualquier persona que reciba el proyecto comprimido puede recuperar la clave desde el *reflog* y descifrar `respaldo/caja-diciembre.enc` con OpenSSL, accediendo al libro de caja completo de diciembre de 2026 y a la marca `VDP{lote8_f03_yytfk1mpb0ec2t}`.

---

## Pasos para reproducir

### 1. Contraste explícito: historial visible de `main` vs. *reflog* de Git

1. **Historial visible (`git log --oneline` y `respaldo.ini` actual):**
  ```bash
  git log --oneline
  ```

  ```text
  537b652 (HEAD -> main) Explica en el README cuándo cambian los precios
  0a0ae6b Agrega la guacharaca a la lista
  d18a68e Respaldo de la caja, cifrado
  cc75335 La hora de trabajo queda en 18.000
  bbe2377 Sube el precio de los cueros
  1b4acac Primer cotizador, con tres tambores
  ```

Tanto el archivo actual `respaldo.ini` como `git show d18a68e:respaldo.ini` muestran únicamente:
  ```ini
  [respaldo]
  archivo = respaldo/caja-diciembre.enc
  cada = viernes
  clave = pedírsela a Marelvis
  ```

Es decir, en la rama `main` visible la contraseña no aparece.
2. **Inspección del *reflog* (`git reflog --date=iso`):**
  ```bash
  git reflog --date=iso
  ```

  ```text
  537b652 (HEAD -> main) HEAD@{2026-12-21 07:55:10 -0500}: commit: Explica en el README cuándo cambian los precios
  0a0ae6b HEAD@{2026-12-19 10:22:37 -0500}: commit: Agrega la guacharaca a la lista
  d18a68e HEAD@{2026-12-18 18:08:14 -0500}: commit (amend): Respaldo de la caja, cifrado
  11c01cd HEAD@{2026-12-18 18:05:51 -0500}: commit: Respaldo de la caja, cifrado
  cc75335 HEAD@{2026-11-23 17:48:22 -0500}: commit: La hora de trabajo queda en 18.000
  ...
  ```

Se observa que el commit `11c01cd` fue enmendado por `d18a68e` dos minutos y 23 segundos después, pero `11c01cd` sigue referenciado en el *reflog*.

### 2. Recuperar la clave desde el commit `11c01cd`

```bash
git show 11c01cd:respaldo.ini
```

**Salida:**

```ini
[respaldo]
archivo = respaldo/caja-diciembre.enc
cada = viernes
clave = AGgaBXlZpwXpxGIw6NUABs51
```

### 3. Descifrar `respaldo/caja-diciembre.enc` con OpenSSL

Usando exactamente el comando documentado en `respaldo/README.md` y la clave recuperada:

```bash
openssl enc -d -aes-256-cbc -md sha256 -pbkdf2 -iter 200000 \
  -in respaldo/caja-diciembre.enc \
  -pass "pass:AGgaBXlZpwXpxGIw6NUABs51"
```

**Salida obtenida:**

```text
TALLER MAPALÉ
LIBRO DE CAJA, DICIEMBRE DE 2026. SOLO ADMINISTRACIÓN

Fecha        Concepto                                   Entra        Sale
01-12-2026   Saldo que viene de noviembre           4.310.000
03-12-2026   Dos alegres, grupo de la vereda        1.260.000
05-12-2026   Cueros de la curtiembre                              612.000
09-12-2026   Tambora para la escuela                  930.000
11-12-2026   Quincena de Yeison                                   840.000
11-12-2026   Quincena de Marelvis                                 910.000
15-12-2026   Préstamo de la prima de Marelvis       2.000.000
17-12-2026   Cuota atrasada del local                           1.150.000

Marca de este libro, para reconocer el original:
VDP{lote8_f03_yytfk1mpb0ec2t}
```

---

## Impacto

- **Exposición total de información financiera y personal reservada:** quien recibió la carpeta comprimida tiene acceso al libro de caja completo de diciembre de 2026, incluyendo saldos, ventas, pagos a proveedores, salarios de empleados (`Quincena de Yeison`, `Quincena de Marelvis`), préstamos personales (`Préstamo de la prima de Marelvis`) y deudas del taller (`Cuota atrasada del local`).
- **Compromiso permanente de la copia compartida:** aunque se borre el historial en el repositorio local después, la copia enviada al foro ya contiene el objeto `11c01cd` y el archivo cifrado `caja-diciembre.enc`.

---

## Remediación sugerida

### Acciones inmediatas y corrección de la causa raíz

1. **Considerar la clave y el respaldo como comprometidos y rotar la contraseña:**
  - Cambiar de inmediato la contraseña de cifrado por una nueva generada al azar, volver a cifrar el libro de caja (preferiblemente con un formato autenticado como `age` o AES-GCM en lugar de `openssl enc` sin MAC) y no almacenar jamás contraseñas dentro del repositorio.

2. **Separar los respaldos financieros del repositorio de código:**
  - Sacar `respaldo/caja-diciembre.enc` del proyecto `cotizador-mapale/` y almacenarlo en un sistema de respaldo dedicado fuera del repositorio Git.

3. **Purgar el historial y los objetos huérfanos en el repositorio local (si se conserva):**
  - Limpiar el historial si hubo secretos confirmados (`git filter-repo`), expirar el *reflog* y recolectar objetos inalcanzables:
    ```bash
    git reflog expire --expire=now --all
    git gc --prune=now --aggressive
    ```

### Controles adicionales de defensa en profundidad

1. **Nunca compartir `.git` al pedir ayuda externa:** al enviar código para depuración, exportar únicamente los archivos de código necesarios (`git archive`) o revisar que no incluya `.git/`, archivos `.ini` ni respaldos.
2. **Detección automática de secretos:** configurar hooks `pre-commit` con herramientas como `gitleaks` o `detect-secrets` para bloquear commits que contengan claves o archivos sensibles.

---

## Referencias

- **CWE-540:** *Inclusion of Sensitive Information in Source Code*
- **CWE-312:** *Cleartext Storage of Sensitive Information*
- **CWE-200:** *Exposure of Sensitive Information to an Unauthorized Actor*
