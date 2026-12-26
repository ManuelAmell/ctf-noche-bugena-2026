# Portería de Señales — Enumeración de red y servicio encubierto en el puerto atípico 48719/tcp (SSH «HablaConmigo»)

## 01 Resumen

En la copia asignada del reto (dirección `10.77.0.2`, única en alcance) hay 36 buzones en el rango alto `12012–12047/tcp` que aparecen abiertos en el escaneo pero se comportan como `tcpwrapped` (aceptan la conexión y la cierran sin exponer un servicio utilizable): son señuelos. El buzón real está en un puerto **poco habitual fuera de ese rango, `48719/tcp`**, y se distingue porque `nmap -sV` obtiene un banner SSH personalizado: `SSH-2.0-OpenSSH_NocheBugena.VDPxBirdtur.HablaConmigo`. Al conversar con él por `nc` —el propio banner pide «Habla conmigo: escribe HOLA y pulsa Enter»— y enviar `HOLA`, el servicio confirma el hilo y entrega la marca: **`VDP{53n4l_s4lud0_4l70}`**.

## 02 Pasos para reproducir

1. **Entrar al terminal de la máquina** (terminal web ttyd de la copia). La cabecera asigna la dirección objetivo y aclara el alcance:

```
  Portería de Señales · Noche Bug-ena (Birdtur y VDP.DO)

  Tu dirección asignada: 10.77.0.2
  Solo esa dirección está en el alcance del reto.
  El puerto 7681 es esta terminal: no es parte del reto.
  Tienes nmap y nc. Para empezar de cero, apaga la máquina y préndela otra vez.
```

2. **Enumeración de puertos TCP** (barrido completo con ritmo alto, sin intentar fuerza bruta ni carga):

```
$ nmap -p- --min-rate 5000 -T4 10.77.0.2
...
12012/tcp open  vipera
12013/tcp open  vipera-ssl
12014/tcp open  unknown
...
12047/tcp open  unknown
48719/tcp open  unknown
Nmap done: 1 IP address (1 host up) scanned in 4.97 seconds
```

Hallazgo: un bloque de 36 puertos en `12012–12047/tcp` más un puerto aislado `48719/tcp` fuera del bloque.

3. **Detección de servicios / banners** para distinguir el buzón real de los señuelos:

```
$ nmap -sV -p 12012-12047,48719 10.77.0.2
PORT      STATE SERVICE    VERSION
12012/tcp open  tcpwrapped
...
12047/tcp open  tcpwrapped
48719/tcp open  ssh        OpenSSH NocheBugena.VDPxBirdtur.HablaConmigo (protocol 2.0)
```

Hallazgo: `12012–12047` son `tcpwrapped` (señuelos que cierran sin responder). El único servicio con identidad real es `48719/tcp`, con un banner OpenSSH modificado que no es el estándar: incluye el reto `NocheBugena.VDPxBirdtur.HablaConmigo` («Habla conmigo»). La diferencia de puerto (fuera del rango sembrado de señuelos) y la cadena del banner son las dos señales de que es el buzón verdadero.

4. **Conversación con el servicio** (protocolo de diálogo en texto, sin credenciales):

```
$ printf 'HOLA\n' | timeout 4 nc 10.77.0.2 48719
SSH-2.0-OpenSSH_NocheBugena.VDPxBirdtur.HablaConmigo
Noche Bug-ena VDP x Birdtur (Habla conmigo)
Habla conmigo: escribe HOLA y pulsa Enter.
Porteria de Senales confirma el hilo:
VDP{53n4l_s4lud0_4l70}
```

Nota de verificación: el servicio pide literalmente `HOLA` (mayúsculas). Un intento previo con texto distinto (`hola desde porteria`) solo devolvió el prompt y no emitió la marca; al enviar exactamente `HOLA` + Enter respondió con la confirmación y la marca.

## 03 Impacto

- **Servicio oculto / no inventariado:** el buzón real está en un puerto alto atípico (`48719/tcp`) fuera del rango de puertos «normales» de la copia (`12012–12047/tcp`), y su banner personalizado revela el protocolo de diálogo. La seguridad de la Portería se apoyaba en la oscuridad (puertos señuelo) y no en control de acceso.
- **Canal de confirmación en claro y sin autenticación:** cualquier host que alcance el segmento puede enumerar el rango de puertos con `nmap`, detectar el servicio por banner y conversar con él para recibir/confirmar la marca del hilo (`VDP{53n4l_s4lud0_4l70}`). No hay autenticación, TLS ni autorización por origen.
- **Falsa superficie de ataque:** los 36 puertos `tcpwrapped` generan ruido/inventario engañoso y no mitigan la enumeración de servicios; el servicio real queda expuesto en la misma dirección.
- **Alcance:** solo afecta al segmento del reto en `10.77.0.2`; no se atacó infraestructura del evento ni otros equipos; la enumeración y el diálogo son los previstos por el reto.

## 04 Remediación sugerida

1. **Filtrar el servicio a su origen legítimo:** cerrar `48719/tcp` en el segmento de usuarios y permitir solo la fuente autorizada (firewall/security group por IP/origen). No depender de puertos altos o señuelos para ocultarlo.
2. **Autenticación y cifrado en el canal de confirmación:** exigir autenticación (clave/credencial o mTLS) y TLS para el diálogo de la Portería; eliminar el intercambio de la marca en texto claro y sin sesión.
3. **Retirar los señuelos `12012–12047` si no aportan:** un inventario limpio y monitorizado de servicios activos (incluidos puertos altos) es más eficaz que camuflar el servicio real.
4. **Criterio de verificación:** tras la remediación, `nmap -p- 10.77.0.2` desde un host no autorizado no debe mostrar `48719/tcp` abierto ni responder el banner `NocheBugena...HablaConmigo`; desde el origen permitido el servicio debe exigir autenticación y no emitir la marca ante un simple `HOLA`. Añadir alerta de inventario/escaneo para puertos altos nuevos.

## 05 Referencias

- Reto `ch25` — Reto 24 «Portería de Señales», `https://ctf.vdp.do/vdp/challenges/25`.
- Enumeración y detección de servicios con `nmap` (`nmap -p-`, `nmap -sV`) y conversación con `nc`.
- MITRE ATT&CK T1046 (Network Service Discovery) y T1021 (Remote Services).
- OWASP ASVS v4.0 — V1.14 (Configuración de red) / V4.1 (Control de acceso a nivel de función); CWE-284 (Improper Access Control), CWE-319 (Cleartext Transmission of Sensitive Information).
