# Reto 57 · REDES · «Solo mide la temperatura: Cuarto Frío Requinto» (46 pts) — Reporte #281

- **Evento:** CTF Noche Bug-ena de VDP.DO · Grupo AREPATECH
- **Reto / cid:** 57 / 81 (REDES, 46 pts)
- **Reporte:** #281 · REPORTE ACEPTADO · EXCELENTE (100 %)
- **Enviado por:** Daniel (@nosedimetuxd) · 23 dic 2026, 01:17:04 GMT-5
- **Estado:** Resuelto por el grupo (puntos canjeados)

> **Veredicto de Meow-Meow:** Reporte aceptado. Está bien encadenado: muestran la conexión sin credenciales y la suscripción a #, la clave que llega en la configuración retenida de termo-03, el respaldo recibido con su iv y datos, y la orden de descifrado con la salida que contiene el código de servicio. El impacto y la remediación son concretos y cubren sacar el secreto del mensaje, exigir credenciales y permisos por tema, cifrar el transporte y rotar lo expuesto. Como mejora menor, podrían precisar mejor la referencia de control de acceso y evitar mezclar varios CWE que no aplican del todo.

---
# Solo mide la temperatura: Cuarto Frío Requinto

## Resumen

En la captura `trafico-cuarto-frio.pcap`, el portátil del visitante (`192.168.40.77`) se conectó al broker MQTT de la central (`192.168.40.10:1883`) **sin autenticación ni cifrado de transporte (TLS)** y se suscribió al comodín **`#`**. Debido a que el broker no restringe las suscripciones por ACL y además conserva mensajes **retenidos (`retain`)** en `cuartos/<equipo>/config` que incluyen en texto claro la clave AES-256-CBC de respaldo (`clave`), el broker entregó inmediatamente al visitante la configuración de `termo-03` con su clave (`00b36fa91dd9a8962c94b3dbfa29120f1a0c163d8e2bfd24156981c1e035304a`). Dos minutos después, al publicarse el respaldo diario de `termo-03` en `cuartos/termo-03/respaldo`, el visitante también lo recibió y pudo descifrarlo con OpenSSL para obtener el código de servicio del cuarto de vacunas: **`VDP{lote8_n04_2gn2njtgcovgzt}`**.

## Pasos para reproducir

Base: archivos `trafico-cuarto-frio.pcap`, `manual-termometro.txt` y `LEEME.md`.

1. Analizar los mensajes MQTT (`TCP/1883`) en `trafico-cuarto-frio.pcap`:
  - A las `10:37:04`, `10:37:06` y `10:37:09` (UTC−5), la central (`192.168.40.10:1883`) entrega los mensajes retenidos `cuartos/termo-01/config`, `cuartos/termo-02/config` y `cuartos/termo-03/config` a cada termómetro.
  - A diferencia de la pantalla de recepción (`192.168.40.30`, que solo se suscribe a `cuartos/+/temperatura` y `cuartos/+/puerta`), a las `10:38:58` el portátil del visitante (`192.168.40.77:53547`, `ClientId=cliente-2f01fb`) envía un `CONNECT` sin credenciales y un `SUBSCRIBE` al tema comodín `#`.

2. Inmediatamente a las `10:38:58`, el broker (`192.168.40.10:1883`) envía a `192.168.40.77:53547` los mensajes retenidos, incluyendo `cuartos/termo-03/config`:
  ```json
  {"equipo": "termo-03", "cuarto": "vacunas", "cada_s": 15, "min_c": 2.0, "max_c": 8.0, "respaldo": {"hora": "10:40", "cifrado": "AES-256-CBC", "clave": "00b36fa91dd9a8962c94b3dbfa29120f1a0c163d8e2bfd24156981c1e035304a"}}
  ```

3. A las `10:40:03`, `termo-03` (`192.168.40.23:51274`) publica su respaldo diario en `cuartos/termo-03/respaldo`, y el broker lo reenvía de inmediato a `192.168.40.77:53547`:
  - `iv`: `83241a6c288d0d3d6d67fda70d4af9c6`
  - `datos`: `did3G1LQB7KqBroonp1/bHmh30TuugY8C4yz2qPlUtP+PDT2Ki+llSqwfpRw0/4kr2K95pwbmmIJlEx1hnOdef9lse9vwxkJ5c4xlEB7fzpqNT+m2hxue+YSWi4134SzCDRo4GTsDx4gDXC7UfBbbWz22aOigZNCkSp1HPhCHYb5pP6FKns4U4tzvqIKsab3uEPJ7kdtAVKBixPERu4AH5B8M3NSAY0LHiAI1xJIDZmb5giHSoQpe2JSAYT6KBO37W3KBeTxXkgvz9xq2ua6cA==`

4. Guardar `datos` en `respaldo.txt` y descifrar siguiendo `manual-termometro.txt`:
  ```sh
  openssl enc -d -aes-256-cbc -a -A -K 00b36fa91dd9a8962c94b3dbfa29120f1a0c163d8e2bfd24156981c1e035304a -iv 83241a6c288d0d3d6d67fda70d4af9c6 -in respaldo.txt
  ```

Salida obtenida:
  ```ini
  # termo-03, copia de los ajustes
  equipo=termo-03
  cuarto=vacunas
  limite_min_c=2.0
  limite_max_c=8.0
  alarma=encendida
  avisar_a=turno-noche@requinto.example
  codigo_servicio=VDP{lote8_n04_2gn2njtgcovgzt}
  ```

## Impacto

- **Compromiso del código de servicio y pérdida del lote de vacunas**: cualquier equipo conectado a la red wifi puede suscribirse a `#`, obtener las claves de respaldo de los tres termómetros (`termo-01`, `termo-02`, `termo-03`), descifrar los respaldos y extraer el `codigo_servicio` para silenciar alarmas o alterar límites de temperatura sin autorización.

## Remediación sugerida

- **Causa principal (control de acceso, aislamiento y manejo de claves)**:
  1. **Aislar la red wifi de visitantes**: separar en una VLAN de invitados con reglas de firewall que impidan el acceso desde equipos de visitantes hacia `192.168.40.10:1883` y hacia los termómetros.
  2. **Autenticación y ACLs en el broker MQTT**: exigir usuario/contraseña (o certificados de cliente) y definir ACLs estrictas por tema (p. ej., `pantalla-recepcion` solo lectura en `cuartos/+/temperatura` y `cuartos/+/puerta`), bloqueando suscripciones comodín `#` y el acceso de terceros a `*/config` y `*/respaldo`.
  3. **No distribuir la clave de cifrado por MQTT**: eliminar el campo `clave` de los mensajes retenidos `cuartos/<equipo>/config`; la clave debe aprovisionarse de forma segura fuera de banda.

- **Refuerzos adicionales**:
  - Activar **MQTTS (TLS en puerto 8883)** para cifrar todo el tráfico entre sensores, central y pantalla.
  - Rotar de inmediato las claves AES y los `codigo_servicio` de los tres termómetros.

## Referencias

- CWE-306: Missing Authentication for Critical Function / CWE-284: Improper Access Control.
- CWE-319: Cleartext Transmission of Sensitive Information.
- CWE-522: Insufficiently Protected Credentials.
