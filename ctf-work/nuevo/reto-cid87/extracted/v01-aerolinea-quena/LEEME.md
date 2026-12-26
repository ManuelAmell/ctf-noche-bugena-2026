# Aerolínea Quena

La Aerolínea Quena tiene en su aeropuerto una sala reservada para la tripulación. En la puerta hay una tableta: se escribe el pase
de abordar de la tripulación y la puerta se abre. El pase es uno solo para todos. Como en esa parte del edificio se cae la red, la
tableta revisa el pase sin conexión.

Al comienzo el pase estaba escrito en la página y un practicante lo leyó. La aerolínea lo cambió y pasó la revisión a WebAssembly,
un formato compilado que también corre en el navegador. Ahora está tranquila: «Eso ya no es una página que se pueda leer. Son
puros números».

En la tableta, cualquiera puede abrir el menú del navegador y guardar la página.

**Objetivo.** Averigüen si alguien que guarde la página puede saber el pase. El pase es la marca del reto.

## Qué hay en la carpeta

| Archivo | Qué es |
|---|---|
| `lector.html` | La página de la tableta, completa. Se abre con doble clic, sin servidor ni conexión |
| `lector.wasm` | El lector que lleva dentro la página, en un archivo aparte por si les queda más cómodo |

Basta con un navegador actual: sus herramientas de desarrollo (F12) muestran el lector en la pestaña de fuentes, dentro de `wasm`.
También sirve `wasm2wat`, del paquete WABT, con el archivo suelto. Para las cuentas, Python o la consola del navegador.

## Reglas

- Todo se resuelve con estos archivos, sin conexión. No hay que probar pases al azar: si algo lleva horas, no es por ahí.
- **Los archivos son inofensivos.** Los hicimos para este reto: leen lo que se escribe en la casilla, lo comparan y muestran una
  respuesta. No se conectan (la página se lo prohíbe al navegador), no guardan nada y no abren ninguna puerta.
- La aerolínea y los datos son inventados.

## Qué entregar

Un reporte con Resumen, Pasos para reproducir, Impacto y Remediación sugerida, con la marca. Expliquen cómo revisa el lector el
pase, cómo llegaron a él y qué debería cambiar la aerolínea: la marca sola no suma.

Versión del reto: 1.0.0
