# Notaría Siriri

La Notaría Siriri guarda sus documentos en **sobres digitales**: el sistema cifra cada texto y lo archiva. La llave es una
sola para toda la notaría, vive en la caja fuerte y nunca ha salido de ahí.

El 18 de diciembre se cerraron dos sobres: el del aviso de fin de año y el de un testamento que nadie puede leer hasta que
se abra ante testigos. Una copia de los dos quedó en una memoria USB que se perdió en el correo. La notaría está
tranquila: «sin la llave, son puros números».

**Objetivo.** Averigüen si quien encontró la memoria puede leer el testamento sin tener la llave. La marca del reto está
en ese texto.

## Qué hay en la carpeta

| Archivo | Qué es |
|---|---|
| `sobre-1-aviso.txt` | El sobre del aviso de fin de año, tal como estaba en la memoria |
| `sobre-2-testamento.txt` | El sobre del testamento, tal como estaba en la memoria |
| `aviso-cartelera.txt` | El aviso que la notaría publicó en su cartelera y en su página. Es el mismo archivo, byte por byte, que se guardó en el sobre 1 |

Cada sobre es un texto con una cabecera y el contenido cifrado, escrito en hexadecimal (dos cifras por byte). Los saltos de
línea y los espacios del hexadecimal no cuentan. Los documentos originales están en UTF-8.

## Reglas

- Todo se resuelve con estos archivos, sin conexión. No hay que adivinar ni probar llaves.
- Los datos, las personas y los dominios son inventados.

## Qué entregar

Un reporte con Resumen, Pasos para reproducir, Impacto y Remediación sugerida, con la marca. Expliquen qué hizo mal el
sistema de la notaría y cómo se arregla: la marca sola no suma.

Versión del reto: 1.0.0
