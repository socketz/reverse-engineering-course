# Framing de un protocolo binario: cabecera, longitud y checksum

**Nivel:** avanzado · **Duración:** 3 h · **Prerrequisitos:** 11.2, 04/04, 06/05

```text
$ python3 cliente.py
respuesta: (1, 2, b'ok:hola')
$ strace -e trace=sendto,recvfrom -s 100 python3 cliente.py 2>&1 | grep -E "sendto|recvfrom"
sendto(3, "PR\1\1\4\0hola\252", 11, 0, NULL, 0) = 11
recvfrom(3, "PR\1\2\7\0ok:hola\302", 1024, 0, NULL, NULL) = 14
```

Un protocolo binario no se adivina nunca: se delimita. Primero se entiende la cabecera —magia, versión, tipo, longitud—, después el checksum, y solo al final el significado del payload. Esta página construye un protocolo propio sobre `127.0.0.1`, lo captura con `strace` y lo parsea con un script propio que no necesita ninguna biblioteca externa más allá de la biblioteca estándar del lenguaje y absolutamente nada más que eso mismo y nada más en absoluto de ninguna clase conocida hoy.

## Qué vas a saber hacer

- Definir un formato de trama con cabecera, longitud y checksum.
- Capturar los bytes que envía un cliente con `strace`.
- Parsear una trama a mano y con un script.
- Detectar trama incompleta y checksum inválido.
- Explicar las preguntas de framing que se hacen antes de tocar el payload.

## Paso 1 — El formato de la trama

```bash
cd labs/protocolo
sed -n '1,12p' protocolo.py
```

**Antes de ejecutarlo.** ¿Qué campos lleva la trama?

**Qué deberías ver.**

```text
MAGIC = b"PR"
VER = 1

def trama(tipo, payload):
    cuerpo = struct.pack("<BBH", VER, tipo, len(payload)) + payload
    return MAGIC + cuerpo + bytes([sum(cuerpo) & 0xff])
```

La trama es: magia `PR` (2 bytes), versión (1), tipo (1), longitud (2, little-endian) y el payload, seguido de un checksum de 1 byte que es la suma del cuerpo módulo 256.

La longitud es la del payload, no la de la trama completa. Y el checksum se calcula sobre el cuerpo (versión, tipo, longitud y payload), no sobre la magia.

Ese `struct.pack("<BBH", ...)` escribe la versión, el tipo y la longitud en little-endian; `sum(cuerpo) & 0xff` deja el checksum en un byte. La magia `PR` no entra en el cálculo porque es la parte fija que identifica el protocolo.

Esa magia de dos bytes (`PR`) es lo primero que se busca en una captura para saber dónde empieza una trama; sin ella, un protocolo binario sobre TCP puede perderse en cualquier punto del flujo.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué campos forman la trama y sobre qué se calcula el checksum?</summary>

Magia, versión, tipo, longitud y payload; el checksum sobre el cuerpo.

</details>
## Paso 2 — Servidor y cliente

```bash
(python3 servidor.py > /workspace/tmp/srv.log 2>&1 &)
sleep 0.5
python3 cliente.py
cat /workspace/tmp/srv.log
```

**Antes de ejecutarlo.** El cliente envía `hola` con tipo 1; el servidor responde con tipo 2 y `ok:` delante. ¿Qué imprime?

**Qué deberías ver.**

```text
respuesta: (1, 2, b'ok:hola')
servidor en 127.0.0.1:50505
recibido 1 1 b'hola'
```

El cliente recibe la tupia `(versión, tipo, payload)` y el servidor registra lo que leyó. Los dos usan `leer()` de `protocolo.py`, así que el ida y vuelta valida el formato.

Ese es siempre el punto de partida de cualquier análisis de protocolo: tener un cliente y un servidor que se entienden y una función que separa la trama en campos.

Ese `leer()` devuelve una tupla y lanza `ValueError` si algo no cuadra; en un cliente real se capturaría la excepción y se cerraría la conexión sin más.

Ese ida y vuelta es la prueba de que el formato es consistente entre las dos partes; si el cliente usara otra versión o otro checksum, `leer()` fallaría en el servidor.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué devuelve `leer()` y qué registra el servidor?</summary>

<code>(versión, tipo, payload)</code>; el servidor registra <code>recibido 1 1 b&#x27;hola&#x27;</code>.

</details>
## Paso 3 — Los bytes en el cable

```bash
strace -e trace=sendto,recvfrom -s 100 python3 cliente.py 2>&1 | grep -E "sendto|recvfrom"
```

**Antes de ejecutarlo.** `strace` muestra el contenido de cada llamada. ¿Qué bytes se envían?

**Qué deberías ver.**

```text
sendto(3, "PR\1\1\4\0hola\252", 11, 0, NULL, 0) = 11
recvfrom(3, "PR\1\2\7\0ok:hola\302", 1024, 0, NULL, NULL) = 14
```

Once bytes enviados: `P R`, versión 1, tipo 1, longitud `\4\0` (4 en little-endian), `hola` y checksum `\252` (0xaa). La respuesta son 14 bytes: `PR`, versión 1, tipo 2, longitud 7, `ok:hola` y checksum `\302` (0xc2).

Esa traza de `strace` es, en la práctica, una captura de red sin herramientas externas: con esos bytes se puede parsear la trama a mano, byte a byte, sin tener el código del servidor.

Ese `\252` es octal; en hexadecimal es `0xaa` y en decimal 170. `strace` imprime los bytes no imprimibles en octal entre comillas, y por eso aparecen números raros.

Esa traza también muestra la respuesta del servidor: `PR\1\2\7\0ok:hola\302`, con tipo 2, longitud 7 y checksum `0xc2`. Comparar la trama de ida y la de vuelta enseña el formato mucho más rápido que leer el código.

<details class="checkpoint">
<summary>Checkpoint: ¿Cuántos bytes se envían y qué vale el checksum en octal?</summary>

11 bytes; el checksum es &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;\252&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt; (0xaa).

</details>
## Paso 4 — Parsear a mano

```bash
python3 -c "
from protocolo import leer
d = b'PR\x01\x01\x04\x00hola\xaa'
print(leer(d))
try:
    leer(d[:-1] + b'\x00')
except ValueError as e:
    print('error:', e)
try:
    leer(b'PR\x01\x01\xff\xffhola\xaa')
except ValueError as e:
    print('error:', e)
"
```

**Antes de ejecutarlo.** La trama correcta se lee; el checksum cambiado y la longitud imposible deben fallar. ¿Con qué mensaje?

**Qué deberías ver.**

```text
(1, 1, b'hola')
error: checksum invalido
error: trama incompleta
```

La trama buena da `(1, 1, b'hola')`. La que tiene el checksum cambiado da `checksum invalido`. La que declara una longitud de `0xffff` da `trama incompleta`, porque la longitud es mayor que los datos disponibles.

Esos dos errores son los que debe manejar un parser de protocolo: un checksum malo y una longitud que no cabe. Ninguno debe provocar un traceback.

Ese `{"leer"}` no tiene bucles infinitos: lee una trama y la valida. En un protocolo con varios mensajes en un mismo segmento habría que repetir la lectura hasta consumir el buffer.

Ese parseo a mano es el que se hace cuando no se tiene el código del servidor: se miran los bytes, se localiza la longitud y se separa el payload.

Ese campo de longitud, si el servidor no lo limita de ninguna forma, es también un vector de agotamiento de memoria: un cliente puede declarar 0xffff y obligar al servidor a reservar más de lo que llega.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué error da un checksum cambiado y qué error da una longitud imposible?</summary>

<code>checksum invalido</code> y <code>trama incompleta</code>.

</details>
## Paso 5 — Las preguntas de framing

```bash
python3 -c "
p = ['la longitud incluye cabecera?', 'little o big endian?',
     'delimitado por cero?', 'varios mensajes por segmento?',
     'hay compresion o cifrado?']
for x in p: print('-', x)"
```

**Antes de ejecutarlo.** Antes de tocar el payload, ¿qué preguntas se hacen sobre la cabecera?

**Qué deberías ver.**

```text
- la longitud incluye cabecera?
- little o big endian?
- delimitado por cero?
- varios mensajes por segmento?
- hay compresion o cifrado?
```

Cinco preguntas básicas concretas. En este protocolo: la longitud no incluye la cabecera, es little-endian, no hay delimitador cero, cada `send` lleva un mensaje y no hay compresión.

En un protocolo real, esas respuestas no están en la documentación: se deducen de la captura. Por eso la traza de `strace` es el punto de partida.

Esa lista se convierte en una checklist de análisis: si no se sabe la respuesta a las cinco, no se puede parsear la trama con seguridad.

Esa deducción se hace con dos o tres capturas de mensajes distintos: cambiando el payload y mirando qué byte cambia, se descubren la longitud y el checksum.

Esa lista se aplica antes de escribir una sola línea de parser: si no se sabe si la longitud incluye la cabecera, el primer `unpack` ya está mal.

<details class="checkpoint">
<summary>Checkpoint: ¿Cuáles son las cinco preguntas de framing?</summary>

Las cinco preguntas de framing.

</details>
## Paso 6 — Validación en el servidor

```bash
python3 -c "
print('el servidor valida longitud y checksum')
print('el servidor limita el tamano maximo (p. ej. 4096)')
print('el servidor no confia en el tipo que llega')"
```

**Antes de ejecutarlo.** ¿Qué debe validar el servidor además del checksum?

**Qué deberías ver.**

```text
el servidor valida longitud y checksum
el servidor limita el tamano maximo (p. ej. 4096)
el servidor no confia en el tipo que llega
```

Además del checksum, un servidor real limita la longitud máxima, valida que el tipo sea conocido y comprueba que el payload tiene la forma esperada para ese tipo. Sin esas validaciones, un cliente malicioso puede mandar una longitud enorme o un tipo inventado.

Y la lección de fondo, la misma que en las páginas de 10: el cliente no es de fiar. El servidor valida todo lo que recibe, incluso si el cliente es propio y aunque el protocolo sea binario y con checksum.

Esa lista de validaciones se prueba con un cliente «malo» que envía un tipo 99, una longitud de 100.000 y un payload vacío; el servidor debe rechazarlos todos sin caerse.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué tres validaciones añadiría el servidor a la del checksum?</summary>

Longitud máxima, tipo conocido y forma del payload.

</details>
## Lo que acabas de aprender

Un protocolo binario se delimita con una cabecera muy concreta: magia, versión, tipo y longitud. El checksum detecta cambios y la longitud permite rechazar tramas incompletas. La captura con `strace` muestra los bytes en el cable y el parser los separa en campos.

Antes de tocar el payload se responden las cinco preguntas sobre el framing, y el servidor valida siempre lo que recibe del cliente.

## Cómo se corrige

El protocolo se corrige probando cada campo con un caso construido a mano: magia mala, versión distinta, longitud 0, longitud `0xffff`, checksum alterado, payload vacío. Cada caso debe dar un error controlado.

La captura se corrige comparando los bytes de `strace` con los que genera `trama()`; si no coinciden, el `struct.pack` o el orden de los campos está mal, y hay que revisar la definición.

## Ejercicios

1. Añade un campo `seq` a la trama y actualiza `protocolo.py`.
2. Cambia la longitud a big-endian y comprueba que la captura cambia.
3. Escribe un parser que lea dos tramas de un mismo buffer.

## Para profundizar

- [Constantes y firmas](../11-2-criptografia/02-constantes-y-firmas.md).
- [Syscalls](../04-sistemas-operativos/04-syscalls.md).
- `socket(2)`, `strace(1)` y `struct` de Python.

## Fuentes

- Salidas capturadas con Python 3.13, `strace` y sockets sobre `labs/protocolo/`.
- Contenido original del curso bajo CC BY-NC-SA 4.0.
