# Laboratorios reales: versiones vulnerables con CVE

Los laboratorios del curso usan binarios propios. Estos usan software real, en versiones que ya tenían una vulnerabilidad pública, para entrenar el ciclo completo: identificar la versión, hacer reversing, reproducir el fallo, explotarlo en una VM y documentarlo con la defensa correspondiente.

## Reglas que no se negocian

1. **Solo en VM aislada**, sin red puente y con snapshot previo.
2. **Solo software deliberadamente vulnerable o versiones antiguas descargadas para el ejercicio.** Nunca un sistema en producción, ni propio ni ajeno.
3. **Nunca se explota un servicio expuesto a Internet.** El laboratorio es local: `127.0.0.1` o la red interna del hipervisor.
4. **Nada de exploits contra software actualizado.** Si la versión ya está parcheada, el ejercicio es analizar el parche, no atacar.
5. **Cada ataque se entrega con su detección y su mitigación.** Un laboratorio sin defensa es la mitad del trabajo.

Si el software no está disponible legalmente o su licencia no permite el uso, no entra. Los enlaces se comprueban antes de publicar y se marcan con `PENDIENTE DE VERIFICAR` cuando no se han podido probar.

## Criterios de selección

| Criterio | Por qué |
|---|---|
| CVE público y documentado | Permite contrastar el análisis con la fuente oficial |
| Versión descargable sin registro | El lector puede reproducirlo sin depender de terceros |
| Sin DRM ni activación | No se fuerza a saltarse protecciones |
| Complejidad creciente | De un desbordamiento clásico a un fallo de heap |
| Defensa conocida | Se puede cerrar el ciclo con el parche |

## Itinerario

| Lab | Plataforma | Qué entrena | Dificultad |
|---|---|---|---|
| [PwnKit](01-pwnkit.md) | Linux | Elevación local, análisis de un binario setuid, variables de entorno | Media |
| [Vulnserver](02-vulnserver.md) | Windows | Desbordamiento de pila por red, offset, salto, shellcode | Media-alta |
| [vsftpd 2.3.4](03-vsftpd.md) | Linux | Análisis de un binario con puerta trasera, tráfico de red | Media |
| 7-Zip CVE-2024-11477 | Windows | Heap en un parser de archivos (writeup de referencia: https://github.com/TheN00bBuilder/cve-2024-11477-writeup) | Alta |
| OWASP UnCrackable | Android | Reversing de APK y hooks con Frida | Media |

Los tres primeros están escritos y marcan su estado de verificación; los dos últimos se añaden cuando se puedan probar en el entorno del curso.

## Cómo se documenta cada laboratorio

Cada página sigue la misma estructura, tomada del modelo OSED:

1. **Identificación**: producto, versión exacta, CVE, fecha del parche.
2. **Obtención**: de dónde se descarga y cómo se comprueba la versión.
3. **Reversing**: qué binario se analiza, con qué herramienta y qué se busca.
4. **Reproducción**: el fallo, con la entrada mínima que lo provoca.
5. **Explotación**: solo en la VM, con las mitigaciones anotadas.
6. **Defensa**: parche, configuración o detección.
7. **Informe**: qué se ha aprendido y qué no se ha podido determinar.

## Qué no se publica

No se incluyen exploits armados contra servicios en vivo, ni cadenas listas para atacar instalaciones ajenas. Lo que se publica es el método, el análisis y la reproducción local. La diferencia entre un curso y un arma es exactamente esa.

## Verificación

Cada página indica al principio qué se ha ejecutado realmente y qué queda pendiente. Cuando el entorno del curso no permite instalar el software (una VM de Windows, por ejemplo), el paso se marca `PENDIENTE DE VERIFICAR` y se explica cómo comprobarlo en la máquina del lector.
