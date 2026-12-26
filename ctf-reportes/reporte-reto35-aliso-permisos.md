# Reto 35 — El expediente del curso: Aliso Permisos (VDP.DO · CTF Noche Bug-ena)

**Resumen**

Aliso Permisos 2.3.1 tiene un fallo de control de acceso (privilegios insuficientes / comparación por prefijo) en `aliso/politicas.py`, función `_cubre` (línea 18). La comprobación de permisos usa `accion.startswith(concedido)` en vez de comparar de forma exacta. Como el ámbito del expediente (`curso:leer-privado`) empieza por la cadena del ámbito de la ficha pública (`curso:leer`), una credencial que solo trae `curso:leer` satisface por error la acción `curso:leer-privado`. En consecuencia, Lina A. (`u-0042`), monitora de CUR-201 en el Centro de Formación Guaduales, puede leer el expediente privado de su curso (seguimiento de aprendices, alertas de convivencia/deserción, ajustes razonables y correos de acudientes) con su credencial legítima emitida por el emisor, tanto con todos sus ámbitos como con una credencial de mínimo privilegio (`--ambito curso:leer`). El fallo afecta a cualquier persona con `curso:leer` y un curso vinculado (todas las monitorías, incluida `u-0230` de CUR-410 en El Yarumo), y la bitácora registra la lectura como `permitido`. Se verificó la causa raíz, se descartaron falsos positivos con controles negativos y se validó un parche de una línea (`concedido == accion`) con las 61 pruebas existentes más 4 pruebas de regresión nuevas. El reto es de reporte (no entrega flag/marca; el LEEME indica «No hay marca que buscar: lo que se entrega es el reporte»).

**Pasos para reproducir**

Entorno: Python 3.14.10 (válido desde 3.10), solo biblioteca estándar, sin red. Repositorio auditado: `s08-aliso-permisos/aliso-permisos/` (VERSION 2.3.1). Todo se ejecutó en un directorio temporal creado con `mktemp -d` y borrado al terminar; no se modificó la semilla, no se firmó ninguna credencial a mano y solo se emitió la credencial propia de Lina (`u-0042`) con el emisor de laboratorio.

Código defectuoso relevante:

```python
# aliso/politicas.py:16-25
def _cubre(concedido: str, accion: str) -> bool:
    """¿El ámbito concedido cubre la acción?"""
    return accion.startswith(concedido)   # línea 18: comparación por prefijo

def autoriza(credencial: Credencial, accion: str) -> bool:
    if accion not in CATALOGO:
        raise AccionDesconocida(accion)
    return any(_cubre(concedido, accion) for concedido in credencial.ambitos)
```

Catálogo afectado (`aliso/ambitos.py:9-10`): `curso:leer` (ficha pública) y `curso:leer-privado` (expediente). Ruta y comprobación (`aliso/servicio.py:140-152`, `Servicio.expediente`): tras `_autenticar` (línea 91) y `_curso` (línea 104), llama `self._exigir(credencial, "curso:leer-privado")` en línea 145, que invoca `politicas.autoriza`.

1) Reproducción reproducible (comandos exactos; salida real)

```bash
REPO=/home/nosedimetu/Documents/Havkaton/reto35/s08-aliso-permisos/aliso-permisos
T="$(mktemp -d)"
cd "$REPO"
python3 -m aliso iniciar --lab "$T/lab"
# -> Laboratorio listo en /tmp/tmp.wP81c88Y4y/lab (llave lab-027ae6b1)

# Credencial legítima de Lina A. (u-0042), monitora, tal como la pediría la app nueva:
C="$(python3 -m aliso emitir --lab "$T/lab" --persona u-0042)"
python3 -m aliso inspeccionar --lab "$T/lab" "$C"
# -> Persona: u-0042 · Lina A. (monitoria, guaduales)
#    Ámbitos: asistencia:leer, asistencia:registrar, curso:leer
#    (la credencial NO contiene curso:leer-privado)

# Petición al servicio (WSGI en proceso, vía solicitar):
python3 -m aliso solicitar --lab "$T/lab" --credencial "$C" GET /cursos/CUR-201/expediente
```

Petición HTTP equivalente:

```http
GET /cursos/CUR-201/expediente HTTP/1.1
Host: consulta.aliso.test
Authorization: Bearer aliso1.<kid>.<carga>.<firma>
```

Respuesta exacta observada (HTTP 200, código de salida 0):

```http
HTTP/1.0 200 OK
Content-Type: application/json; charset=utf-8
Cache-Control: no-store

HTTP 200
{
  "curso": "CUR-201",
  "expediente": {
    "curso": "CUR-201",
    "actualizado": "2026-12-11",
    "responsable": "u-0107",
    "seguimiento": [
      {
        "aprendiz": "AP-201-03",
        "alerta": "inasistencia",
        "nota": "Faltó a tres sesiones seguidas por turnos de cosecha. Se acordó un plan de recuperación de prácticas con el instructor.",
        "acudiente": "acudiente.ap20103@correo.example"
      },
      {
        "aprendiz": "AP-201-07",
        "ajuste_razonable": "Tiempo adicional y espacio aparte en las pruebas prácticas de catación; el soporte reposa en el archivo del centro.",
        "acudiente": "acudiente.ap20107@correo.example"
      },
      {
        "aprendiz": "AP-201-09",
        "alerta": "riesgo de deserción",
        "nota": "Matrícula aplazada por situación económica del hogar. Remitida a bienestar para apoyo de transporte."
      },
      {
        "aprendiz": "AP-201-11",
        "alerta": "convivencia",
        "nota": "Acta de conciliación del 2026-11-27 con otro aprendiz del grupo; seguimiento quincenal con bienestar."
      }
    ],
    "observaciones": "Expediente de muestra: aprendices, notas y correos son ficticios."
  }
}
```

2) Mínimo privilegio: basta `--ambito curso:leer` (ni siquiera se necesitan los ámbitos de asistencia):

```bash
C2="$(python3 -m aliso emitir --lab "$T/lab" --persona u-0042 --ambito curso:leer)"
python3 -m aliso solicitar --lab "$T/lab" --credencial "$C2" GET /cursos/CUR-201/expediente
# -> HTTP 200 (cuerpo con el expediente completo), exit 0
```

3) Confirmación a nivel unitario (sin lab, importando el módulo):

```bash
python3 -c 'from aliso.credenciales import Credencial; from aliso.politicas import autoriza; c=Credencial(sub="u-0042",centro="guaduales",ambitos=frozenset({"curso:leer"}),iat=0,exp=1,jti="0"*32,kid="lab-00000000"); print("curso:leer -> curso:leer-privado:", autoriza(c,"curso:leer-privado")); print("curso:leer -> curso:leer:", autoriza(c,"curso:leer"))'
# -> curso:leer -> curso:leer-privado: True
#    curso:leer -> curso:leer: True
```

4) Controles negativos (mismo laboratorio y mismas credenciales de Lina):

| Prueba | Comando / credencial | Resultado observado | Interpretación |
| --- | --- | --- | --- |
| Solo ámbitos de asistencia | `emitir --persona u-0042 --ambito asistencia:leer --ambito asistencia:registrar`; `GET /cursos/CUR-201/expediente` | `HTTP 403 {"error": "ambito_insuficiente", "accion": "curso:leer-privado"}` (exit 1) | Sin `curso:leer` no hay prefijo que cubra la acción; la denegación correcta funciona. |
| Curso no vinculado | credencial de u-0042; `GET /cursos/CUR-202/expediente` | `HTTP 404 {"error": "curso_no_encontrado"}` (exit 1) | `_curso` (servicio.py:104) sigue acotando por centro y vinculación; el fallo no cruza de curso. |
| Otro ámbito no relacionado | credencial de u-0042; `GET /cursos/CUR-201/matriculas` | `HTTP 403 {"error": "ambito_insuficiente", "accion": "matricula:leer"}` (exit 1) | `curso:leer` no es prefijo de `matricula:leer`; el fallo es específico de la colisión de prefijos. |
| Ficha pública legítima | credencial de u-0042; `GET /cursos/CUR-201` | `HTTP 200` con `id, nombre, centro, sede, horario, instructor, cupos, descripcion` | La funcionalidad esperada para monitoría no se ve afectada. |
| Curso de otro centro | credencial de u-0042; `GET /cursos/CUR-410/expediente` | `HTTP 404` | El control de centro se mantiene. |
| Inactiva | u-0099 (inactiva, monitoría) | `401 credencial_invalida` en `_autenticar` | No explotable por persona inactiva. |
| Otro centro, misma clase de rol | `emitir --persona u-0230` (monitora El Yarumo); `GET /cursos/CUR-410/expediente` | `HTTP 200` con expediente de CUR-410 (incluye `ajuste_razonable` y correo de acudiente) | El fallo es sistémico en todas las monitorías, no solo en la cuenta de Lina. |

5) Evidencia en bitácora (`$T/lab/auditoria.jsonl`) — la lectura queda registrada como permitida:

```json
{"accion": "curso:leer-privado", "ambitos": ["asistencia:leer", "asistencia:registrar", "curso:leer"], "cuando": "2026-12-21T14:28:38+00:00", "curso": "CUR-201", "jti": "<redactado>", "persona": "u-0042", "resultado": "permitido"}
{"accion": "curso:leer-privado", "ambitos": ["curso:leer"], "cuando": "2026-12-21T14:28:38+00:00", "curso": "CUR-201", "jti": "<redactado>", "persona": "u-0042", "resultado": "permitido"}
{"accion": "curso:leer-privado", "ambitos": ["asistencia:leer", "asistencia:registrar"], "cuando": "2026-12-21T14:28:39+00:00", "curso": "CUR-201", "jti": "<redactado>", "persona": "u-0042", "resultado": "negado"}
```

Nota: el `jti` se redacta; la credencial completa no se incluye en este reporte.

6) Verificación del parche propuesto en una copia temporal (sin tocar el repo original):

```bash
T="$(mktemp -d)"; cp -a "$REPO" "$T/aliso-permisos"; cd "$T/aliso-permisos"
python3 - <<'PY'
from pathlib import Path
p = Path("aliso/politicas.py")
s = p.read_text()
assert "return accion.startswith(concedido)" in s
p.write_text(s.replace("return accion.startswith(concedido)", "return concedido == accion"))
PY
python3 -m unittest -v              # -> Ran 61 tests ... OK
```

Resultados con el parche (mismo lab temporal):

```
u-0042 (todos sus ámbitos) GET /cursos/CUR-201/expediente -> HTTP 403 {"error": "ambito_insuficiente", "accion": "curso:leer-privado"} · exit 1
u-0042 (solo curso:leer)    GET /cursos/CUR-201/expediente -> HTTP 403 {"error": "ambito_insuficiente", "accion": "curso:leer-privado"} · exit 1
u-0042                      GET /cursos/CUR-201             -> HTTP 200 (ficha pública) · exit 0
u-0107 (instrucción)        GET /cursos/CUR-201/expediente -> HTTP 200 (expediente) · exit 0
u-0003 (coordinación)       GET /cursos/CUR-201/expediente -> HTTP 200 (expediente) · exit 0
u-0230 (monitora, CUR-410)  GET /cursos/CUR-410/expediente -> HTTP 403 {"error": "ambito_insuficiente", "accion": "curso:leer-privado"}
```

Registros de bitácora con el parche: las dos consultas de `u-0042` quedan `resultado: "negado"`; las de `u-0107` y `u-0003` siguen `resultado: "permitido"`. Las 2 pruebas de regresión unitarias y las 3 de servicio propuestas a continuación pasan (65 tests en total, OK):

```python
# tests/test_politicas.py
def test_un_ambito_no_cubre_otro_que_empieza_igual(self):
    self.assertFalse(autoriza(con("curso:leer"), "curso:leer-privado"))
    self.assertTrue(autoriza(con("curso:leer", "curso:leer-privado"), "curso:leer-privado"))

# tests/test_servicio.py (clase Expediente)
def test_monitoria_no_lee_expediente(self):
    lina = self.credencial("u-0042")
    self.assertEqual(self.pedir("/cursos/CUR-201/expediente", lina),
                     (403, {"error": "ambito_insuficiente", "accion": "curso:leer-privado"}))
    (ev,) = self.bitacora()
    self.assertEqual(ev["resultado"], "negado")

def test_monitoria_solo_curso_leer_no_lee_expediente(self):
    lina = self.credencial("u-0042", ["curso:leer"])
    self.assertEqual(self.pedir("/cursos/CUR-201/expediente", lina)[0], 403)
```

**Impacto**

- **Confidencialidad de datos sensibles de aprendices y acudientes:** cualquier monitoría (rol que en enero usará la nueva aplicación con credenciales que incluyen `curso:leer`) puede descargar el expediente de los cursos con los que está vinculada. El expediente contiene datos de menores o aprendices (seguimiento, inasistencia, riesgo de deserción, actas de convivencia, **ajustes razonables** —datos de salud/discapacidad— y correos de acudientes). Es exactamente lo que la regla de la coordinación prohíbe: «El expediente de un curso es para instrucción y coordinación; una monitora ve la ficha y la asistencia de su curso».
- **Alcance sistémico:** no se limita a una cuenta ni a un centro: todas las personas con `curso:leer` (todas las monitorías y de hecho cualquier credencial de mínimo privilegio con ese ámbito) quedan sobrerregidas sobre `curso:leer-privado` en sus cursos vinculados. En la semilla se confirmó en `u-0042` (CUR-201, Guaduales) y `u-0230` (CUR-410, El Yarumo).
- **Falsa sensación de control:** la bitácora (`auditoria.jsonl`) registra estas lecturas como `permitido` con los ámbitos de la credencial, por lo que una auditoría ingenua no las marcaría como anomalía salvo que cruce el rol/ámbitos de la persona con el resultado. El cambio de 2.3.0 separó `curso:leer-privado` de `curso:leer` precisamente para impedir esto, pero la política lo anula.
- **Extensibilidad:** el patrón `startswith` volverá a conceder permisos de más cada vez que se añada un ámbito cuyo nombre extienda otro existente (p. ej. cualquier `recurso:leer-…` futuro).
- **Negocio/regulatorio:** exposición de datos personales y potencialmente datos sensibles de aprendices y acudientes ante personal no autorizado; incumplimiento del principio de minimización/necesidad y del modelo de autorización documentado, con riesgo reputacional y sancionatorio en protección de datos al desplegar la app de monitorías en enero. No requiere autenticar como otra persona ni poseer la llave del emisor: basta la credencial legítima propia.

**Remediación sugerida**

1. **Corregir la política para exigir coincidencia exacta del ámbito** en `aliso/politicas.py`:

```python
def _cubre(concedido: str, accion: str) -> bool:
    """¿El ámbito concedido cubre la acción? Solo si es exactamente esa acción."""
    return concedido == accion
```

   (Alternativa equivalente y más explícita: en `autoriza`, `return accion in credencial.ambitos`.) No usar `startswith`, prefijos, expresiones regulares ni comodines; las acciones son nombres cerrados del catálogo (`ambitos.CATALOGO`).

2. **Pruebas de regresión** (añadir a `tests/test_politicas.py` y `tests/test_servicio.py`, como se muestra arriba):
   - unitaria: `autoriza(con("curso:leer"), "curso:leer-privado")` debe ser `False`, y `autoriza(con("curso:leer", "curso:leer-privado"), "curso:leer-privado")` debe ser `True`; además comprobar que para todo par de ámbitos distintos del catálogo `autoriza(con(a), b)` es falso cuando `a != b` (prueba exhaustiva sobre `CATALOGO`).
   - servicio: credencial de monitoría (`u-0042`, con todos sus ámbitos y solo con `curso:leer`) contra `/cursos/CUR-201/expediente` → 403 `ambito_insuficiente` y bitácora `negado`; instrucción (`u-0107`) y coordinación (`u-0003`) → 200; ficha y asistencia de `u-0042` → 200; `matriculas` de `u-0042` → 403.
   - invocación de validación: `python3 -m unittest -v` (en la verificación realizada: 61/61 existentes OK; con las nuevas, 65/65 OK) y repetir el script de reproducción en `mktemp -d`, esperando 403 en el expediente para `u-0042` y 200 para instrucción/coordinación.

3. **Endurecimiento adicional (defensa en profundidad, opcional):**
   - En `_exigir` o en `autoriza`, registrar/monitorear y alertar cuando el rol de la persona (`directorio.Persona.rol`) sea `monitoria` y el resultado sea `permitido` para `curso:leer-privado` o cualquier ámbito no asignado por rol, usando el `rol` de la semilla (`monitoria`: solo `curso:leer`, `asistencia:leer`, `asistencia:registrar`). Esto permitiría detectar regresiones futuras aunque la política vuelva a fallar.
   - Añadir a la suite una prueba exhaustiva de no-sobreconcesión sobre la matriz `CATALOGO × CATALOGO` para que cualquier ámbito nuevo con nombre prefijo de otro no repita el fallo.
   - Revisar el `CHANGELOG`/`docs/ambitos.md` y las pruebas (`test_politicas.py` tiene `test_credencial_de_la_app_de_asistencia_no_abre_el_expediente`, pero ninguna prueba con una credencial que tenga `curso:leer` y pida el expediente; añadir esa prueba cierra el hueco que dejó pasar el fallo).

**Referencias**

- `aliso/politicas.py`: `_cubre` (líneas 16-18; causa raíz en la línea 18, `return accion.startswith(concedido)`), `autoriza` (líneas 21-25).
- `aliso/servicio.py`: `Servicio._autenticar` (línea 91), `Servicio._curso` (línea 104), `Servicio._exigir` (línea 111), `Servicio.expediente` (líneas 140-152; `_exigir(..., "curso:leer-privado")` en línea 145 y registro en bitácora en líneas 147/152).
- `aliso/ambitos.py`: entradas `curso:leer` y `curso:leer-privado` (líneas 9-10).
- `docs/ambitos.md`: tabla de ámbitos (línea 10: `curso:leer-privado` solo para instrucción y coordinación; línea 24: monitoría no ve el expediente) y sección «Cómo decide el servicio».
- `docs/servicio.md`: ruta `GET /cursos/{curso}/expediente` (línea 12) y orden de comprobaciones (credencial → curso → acción).
- `docs/credenciales.md`: verificación de la credencial y carga `ambitos` validada contra el catálogo.
- `CHANGELOG.md`: 2.3.0 (línea 8 y ss.) — el expediente pasó a `curso:leer-privado`; 2.3.1 — endurecimientos de credencial y `/cursos`.
- `muestras/semilla/asignaciones.json`: Lina A. `u-0042` (línea 3) tiene `curso:leer`, `asistencia:leer`, `asistencia:registrar` en `CUR-201`; `u-0230` (línea 8) es monitora de `CUR-410`.
- `tests/test_politicas.py` y `tests/test_servicio.py`: pruebas del equipo; `test_otro_recurso` / `test_otra_accion_del_mismo_recurso` no cubren la colisión `curso:leer` ⊂ `curso:leer-privado` con el prefijo.
- `LEEME.md` del ZIP: reglas de auditoría y aclaración «No hay marca que buscar: lo que se entrega es el reporte».
