# Recuperación de cupón de descuento por ofuscación reversible en JavaScript del cliente (`vitrina.html`) — Vitrina Maraca

**Flag / Cupón de inauguración:** `VDP{lote8_v03_d13thqfzaldxlh}`

## Resumen

La página `vitrina.html` de Vitrina Maraca valida el cupón único de 40 % de descuento íntegramente en el navegador del cliente sin conexión al servidor. Para ocultarlo, la tienda aplicó dos capas de ofuscación reversible en JavaScript (`Function(atob(v.reverse().join("")))()` seguido de `arr[i] - 143 - i % 13`), reconstruyendo en memoria la cadena exacta `cupon` antes de compararla con `===` contra la entrada del usuario.

Cualquier visitante puede abrir `vitrina.html` (o su código fuente) y decodificar ambas capas en segundos con las herramientas de desarrollo del navegador o Node.js, recuperando el cupón único compartido `VDP{lote8_v03_d13thqfzaldxlh}`.

---

## Pasos para reproducir

### 1. Contraste explícito: comportamiento normal en la página vs. inspección del script

- **Comportamiento normal:** al ingresar un cupón cualquiera (por ejemplo `PRUEBA123`) en `#cupon` y pulsar *Aplicar*, la página muestra `Ese cupón no es de esta inauguración.`
- **Análisis del `<script>` en `vitrina.html` (líneas 40–107):**
  La página define el arreglo `v` de cadenas Base64 y ejecuta:
  ```javascript
  Function(atob(v.reverse().join("")))();
  ```

### 2. Desofuscar las dos capas sin ejecutar código arbitrario

Ejecutando en Node.js sobre `vitrina.html` (extrayendo `v` y decodificando `Base64` + el desplazamiento `m[i] - 143 - i % 13`):

```bash
node -e '
const fs = require("fs");
const html = fs.readFileSync("vitrina.html", "utf8");
const v = eval(html.match(/var v = (\[[\s\S]*?\]);/)[1]);
const stage1 = Buffer.from(v.reverse().join(""), "base64").toString("utf8");
const m = eval(stage1.match(/var m = (\[[\s\S]*?\]);/)[1]);
let stage2 = "";
for (let i = 0; i < m.length; i++) stage2 += String.fromCharCode(m[i] - 143 - (i % 13));
console.log(stage2);
'
```

**Código JavaScript reconstruido (`stage2`):**

```javascript
var letras = [
  [2, 479], [13, 554], [11, 319], [6, 659], [16, 334], [26, 619], [24, 579], [4, 619], [25, 679],
  [22, 564], [5, 634], [0, 509], [3, 694], [21, 689], [12, 334], [28, 704], [7, 584], [27, 599],
  [20, 589], [1, 419], [15, 324], [14, 579], [9, 554], [18, 599], [10, 669], [17, 659], [23, 619],
  [19, 644], [8, 359]
];
var cupon = [];
for (var i = 0; i < letras.length; i++) {
  cupon[letras[i][0]] = String.fromCharCode((letras[i][1] - 79) / 5);
}
cupon = cupon.join("");
```

### 3. Reconstruir el cupón y verificar en `vitrina.html`

Calculando `cupon[pos] = String.fromCharCode((val - 79) / 5)` para los 29 pares:

```text
VDP{lote8_v03_d13thqfzaldxlh}
```

Al ingresar `VDP{lote8_v03_d13thqfzaldxlh}` en `#cupon` en `vitrina.html`, la página responde: `Cupón aplicado: 40 % en toda la tienda.`

---

## Impacto

- **Uso masivo no autorizado del cupón del 40 %:** cualquier usuario puede extraer el cupón del HTML público sin haber sido invitado, explicando que más de 300 personas lo hayan usado en dos días pese a haberse repartido solo a 100 invitados.
- **Reutilización ilimitada:** al tratarse de un código único estático validado en cliente, no existe límite de redenciones ni control por invitado.

---

## Remediación sugerida

### Corrección de la causa raíz

1. **Mover la validación del cupón al servidor:**
   - El HTML/JavaScript del cliente nunca debe contener el cupón ni la lógica para reconstruirlo. El navegador debe enviar el código ingresado mediante `POST` a un endpoint del servidor, que lo valide contra una base de datos.
2. **Emitir códigos únicos de un solo uso por invitado:**
   - Generar 100 códigos aleatorios distintos (uno por invitado) con estado `usado` / `disponible` en el servidor y fecha de vencimiento, marcando cada código como canjeado en la primera compra.

### Controles adicionales de defensa en profundidad

3. **Desactivar el cupón actual (`VDP{lote8_v03_d13thqfzaldxlh}`)** y limitar la tasa de intentos por IP/sesión en el endpoint de validación del servidor para evitar adivinación en línea.

---

## Referencias

- **CWE-602:** *Client-Side Enforcement of Server-Side Security*
- **CWE-656:** *Reliance on Security Through Obscurity*
- **CWE-798:** *Use of Hard-coded Credentials*
