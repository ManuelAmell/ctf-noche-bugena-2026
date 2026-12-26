# Cacao bajo llave: Hacienda Chicalá

**Resumen**

El control de acceso que restringe `/bodega` y `/bodega/*` exclusivamente a la mayordoma valida la ruta de forma sensible a mayúsculas y minúsculas (p. ej. comparando contra `/bodega` en minúsculas), mientras que el enrutador de la aplicación resuelve las rutas de forma insensible a mayúsculas (*case-insensitive*, cambio introducido para aceptar `/Visitas` como dice el recado de `/turnos`). Debido a esta discrepancia, la cuenta de guía de visitas (`Nidia`, `guia@haciendachicala.test`) recibe `403` al pedir `/bodega` o `/bodega/reserva`, pero obtiene `200 OK` al solicitar **`/Bodega`** y **`/Bodega/reserva`**, exponiendo el lote «Reserva 2026» y su precinto: **`VDP{lote8_w21_sv2b9ia0oy1eog}`**.

**Pasos para reproducir**

Base: `https://c2e563134da1.vpd.do`, cuenta `guia@haciendachicala.test` / `seis-dias-de-fermento`.

1. Iniciar sesión en `POST /ingresar` con `correo=guia@haciendachicala.test`, `clave=seis-dias-de-fermento` y `_csrf` → redirige a `GET /turnos`.
2. Verificar en `GET /turnos` («Tablero de recados») el aviso de Rubén (18 de diciembre): «La imprenta puso la dirección a su manera en los 500 volantes… Ya arreglé el sitio: abre como la escriban», y en `GET /` el enlace del volante apuntando a `/Visitas`.
3. Comprobar que el acceso normal a la bodega está bloqueado para esta cuenta:
   - `GET /bodega` → `403 Acceso no permitido` («Aquí solo entra la mayordoma. Su cuenta es de guía de visitas.»).
   - `GET /bodega/reserva` → `403 Acceso no permitido`.
4. Solicitar las mismas rutas cambiando la capitalización de la `B`:
   - `GET /Bodega` → `200 OK`, muestra la tabla de lotes de la bodega, incluido `Reserva 2026` (`12` sacos, `Subasta del 14 de enero`).
   - `GET /Bodega/reserva` → `200 OK`, muestra la hoja completa de `Reserva 2026` (`744 kilos`, `$ 58.000.000`) y el campo `Precinto`: **`VDP{lote8_w21_sv2b9ia0oy1eog}`**.

**Impacto**

- **Evasión total de control de acceso a la bodega**: cualquier usuario autenticado de menor privilegio (`guía de visitas`) puede consultar el inventario privado y obtener el precinto del lote de reserva valorado en `$ 58.000.000` (12 sacos / 744 kilos), permitiendo reclamarlo sin autorización de la mayordoma.
- **Abuso trivial y repetible**: basta con alterar la capitalización de cualquier letra en `/bodega` (como `/Bodega` o `/BODEGA`).

**Remediación sugerida**

- **Causa principal (autorización en los controladores y normalización previa)**: aplicar la verificación de rol (`mayordoma`) directamente dentro de cada controlador/manejador de `/bodega` y `/bodega/reserva` (en vez de depender de un middleware basado en prefijos de URL), o normalizar siempre la ruta (`path.lower()`) antes de evaluar cualquier regla de autorización.
- **Refuerzo adicional**: si solo se necesitaba compatibilidad para `/Visitas` por el volante impreso, configurar una redirección explícita `/Visitas` → `/visitas` en lugar de habilitar enrutamiento *case-insensitive* global en todo el sitio.

**Referencias**

- OWASP Top 10 (2021) – A01:2021 Broken Access Control.
- CWE-178: Improper Handling of Case Sensitivity.
- CWE-863: Incorrect Authorization.
