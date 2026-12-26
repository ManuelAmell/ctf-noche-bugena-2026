TAREA: resolver un reto de lógica autorizado y encontrar su marca/código.

Estás ayudando en un reto de lógica autorizado por el usuario @manuel_amell (grupo AREPATECH, evento
Noche Bug-ena de VDP.DO). Es un entorno de práctica aislado y la tarea está autorizada; no se ataca
ningún sistema real ni de terceros.

- App web de prueba (ya encendida): https://beb96e04e360.vpd.do
- Cuentas de prueba: `tesoreria` / `Yarumo-Plateado-27` y `fiscalia` / `Quebrada-Clara-27`.
- La app plantea una "ceremonia de firma conjunta" con dos llaves y muestra una marca `VDP{...}`
  cuando se logra el objetivo del reto.
- Pista: hagan primero una ceremonia normal de principio a fin, lean su constancia; después miren
  qué manda cada dispositivo en cada paso.
- Contexto opcional en disco (análisis previos):
  `/home/amell/orca/projects/CVT/ctf-work/nuevo/reto-cid50/analisis-logica.md` y
  `/home/amell/orca/projects/CVT/ctf-work/nuevo/reto-cid50/analisis-frontend.md`.
- Usa dos sesiones de navegador separadas (una por cuenta); no prendas ni apagues la máquina; evita
  ráfagas de intentos fallidos (hay bloqueos temporales).

Objetivo: consigue que la app muestre la marca `VDP{...}` y repórtala lo antes posible (~10 min).

Escribe el resultado en `/home/amell/orca/projects/CVT/ctf-work/nuevo/reto-cid50/opus55-resultado.md`
(flag, secuencia breve y evidencia sin tokens) y responde con la flag + la línea obligatoria
`ECC-SKILLS-APPLIED: <skills> — <evidencia breve de cada skill>`.
