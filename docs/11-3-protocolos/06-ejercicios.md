# Ejercicios del módulo 11.3: cinco pruebas de protocolo

**Nivel:** avanzado · **Duración:** 2 h · **Prerrequisitos:** 11.3/01 a 11.3/04

```text
$ python3 -c "from protocolo import leer; print(leer(bytes.fromhex('505201010400686f6c61aa')))"
(1, 1, b'hola')
$ python3 -c "from protobuf import decodificar; print(decodificar(bytes.fromhex('0896011204686f6c611807')))"
[(1, 0, 150), (2, 2, b'hola'), (3, 0, 7)]
$ python3 -c "from flat import leer; print(leer(bytes.fromhex('0c0000000800080004000000080000002a000000')))"
{'tabla': 12, 'vtable': 4, 'vtable_size': 8, 'objeto_size': 8, 'campo0': 42}
```

Cerrar el módulo es pasar estas cinco pruebas, todas con datos del laboratorio: una trama `PR` desde su hex, un mensaje protobuf sin esquema, una tabla FlatBuffers, la corrección del netcode y un ataque que el servidor rechaza. Todas con salida real.

## Qué vas a saber hacer

- Parsear una trama a partir de un hex pegado en la página.
- Decodificar protobuf y leer un buffer FlatBuffers sin herramientas.
- Reproducir la corrección de netcode.
- Comprobar un rechazo del servidor y su motivo.

## Antes de empezar: cómo se lee un hex

Un hex pegado como `0896011204686f6c611807` se separa en pares: `08 96 01 12 04 68 6f 6c 61 18 07`. Cada par es un byte; los que corresponden a texto imprimible se reconocen a simple vista (`68 6f 6c 61` es `hola`). El resto se interpreta con la regla del formato que se esté mirando.

Esa costumbre de separar en pares antes de interpretar evita la mayoría de los errores de lectura: un hex sin espacios se copia mal y un byte perdido desplaza todo lo que sigue.

## Paso 1 — Una trama desde su hex

```bash
cd labs/protocolo
python3 -c "from protocolo import leer; print(leer(bytes.fromhex('505201010400686f6c61aa')))"
```

**Antes de ejecutarlo.** `50 52` es `PR`, `01` la versión, `01` el tipo, `04 00` la longitud y `68 6f 6c 61` es `hola`. ¿Qué devuelve?

**Qué deberías ver.**

```text
(1, 1, b'hola')
```

Tres campos: versión 1, tipo 1 y payload `hola`. El último byte `aa` es el checksum, la suma del cuerpo módulo 256, y se comprueba en el parser de la trama.

Esa prueba es la que se hace al recibir un volcado de red sin contexto: localizar la magia, leer la cabecera fija y cortar por la longitud, y después comprobar el checksum.

Esa prueba se hace a mano con papel si hace falta: se cuentan los bytes de la cabecera fija (6, sin contar magia) y se corta el payload. Luego se comprueba que el checksum coincide con la suma del cuerpo.

Si el checksum no cuadra, la trama está corrupta o mal copiada, y no merece la pena seguir parseando.

Ese `leer()` lanza `ValueError` si la magia no es `PR`, si la trama está incompleta o si el checksum no cuadra; en una prueba se captura la excepción y se comprueba el mensaje, no que el script se caiga. La magia se comprueba primero porque es lo que localiza el inicio de la trama en un flujo de bytes.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué campo de la trama dice cuántos bytes tiene el payload?</summary>

El campo de longitud (&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;04 00&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;, little-endian).

</details>
Ese separado por pares es la forma de leer cualquier binario; en protobuf, además, hay que ir mirando el bit alto de cada byte para saber si el varint sigue y cuándo termina: mientras el bit alto sea 1, hay más bytes detrás en la misma cadena de bytes.

## Paso 2 — protobuf sin esquema

```bash
python3 -c "from protobuf import decodificar; print(decodificar(bytes.fromhex('0896011204686f6c611807')))"
```

**Antes de ejecutarlo.** `08` es tag del campo 1 de tipo 0; `96 01` es un varint. ¿Cuánto vale?

**Qué deberías ver.**

```text
[(1, 0, 150), (2, 2, b'hola'), (3, 0, 7)]
```

Campo 1 = 150 (varint de dos bytes), campo 2 = `hola` (tipo 2, longitud 4) y campo 3 = 7. Sin `.proto`, se leen números y valores.

Esa lectura sin esquema es la que se hace con `protoc --decode_raw` o con cualquier visor de protobuf; la ventaja del parser propio es que se puede modificar para leer los campos que interesen y para integrarlo en un script.

Ese `96 01` se descompone a mano: `0x96` sin el bit alto es `0x16` (22) y `0x01` aporta `1 << 7` (128); 22 + 128 = 150. La regla es siempre siete bits por byte, de menos significativos a más.

Ese `12 04 68 6f 6c 61` del mensaje es el campo 2: tag `0x12`, longitud 4 y `hola` en ASCII. Leerlo a mano confirma que el decodificador no está inventando nada.

<details class="checkpoint">
<summary>Checkpoint: ¿Cuántos bytes ocupa el varint 150 y por qué no ocupa uno?</summary>

Dos bytes; 150 no cabe en los siete bits de un solo byte.

</details>
## Paso 3 — Leer una vtable

```bash
python3 -c "from flat import leer; print(leer(bytes.fromhex('0c0000000800080004000000080000002a000000')))"
```

**Antes de ejecutarlo.** El `uoffset` del byte 0 apunta a la tabla. ¿En qué offset está y cuánto vale el campo?

**Qué deberías ver.**

```text
{'tabla': 12, 'vtable': 4, 'vtable_size': 8, 'objeto_size': 8, 'campo0': 42}
```

La tabla está en el offset 12, la vtable en el offset 4, con tamaño 8 y objeto de 8 bytes; el campo 0 en `tabla + 4` vale 42 (`0x2a`), que en decimal es el número buscado.

Esa vtable se lee siempre antes que los campos: sin ella no se sabe qué desplazamientos son válidos ni cuáles están ausentes, y un desplazamiento de 0 significa campo ausente.

Ese `08 00 08 00 04 00 00 00` es la vtable: tamaño de vtable 8 (cuatro entradas de 16 bits), tamaño de objeto 8 y el campo 0 en +4; la segunda entrada de campo es 0, es decir, campo ausente.

<details class="checkpoint">
<summary>Checkpoint: ¿Cómo se calcula la posición de la vtable desde la tabla?</summary>

<code>vtable = tabla - soffset</code>, donde el <code>soffset</code> está en los cuatro primeros bytes de la tabla.

</details>
## Paso 4 — La corrección del netcode

```bash
python3 - <<'EOF'
from netcode import Servidor, Cliente
s, c = Servidor(limite=2), Cliente()
for t in range(1, 6):
    dx = 1 if t <= 3 else 0
    c.predecir(t, dx)
    s.recibir(t, dx)
    st, sx = s.avanzar()
    print(f"tick={t} pred={c.x} srv={sx}")
    c.reconciliar(st, sx)
EOF
```

**Antes de ejecutarlo.** El servidor frena en 2 y el cliente predice 3. ¿En qué tick salta la corrección que ya conoces?

**Qué deberías ver.**

```text
tick=1 pred=1 srv=0
tick=2 pred=2 srv=0
tick=3 pred=3 srv=1
tick=4 pred=3 srv=2
tick=5 pred=3 srv=2
  correccion tick=5: cliente=3 servidor=2 reaplicado=2
```

La corrección salta en el tick 5 y el cliente acaba en 2, igual que el servidor. Es la misma línea que en 11.3/03, con un tick menos porque el bucle se ha recortado.

Esa línea de corrección es la evidencia buscada: la predicción se separó de la verdad por el límite del servidor y no por un fallo de la red, que es lo que se quería demostrar en la práctica.

Ese bucle recortado es una versión de cinco ticks del de 11.3/03: basta ver que la predicción va dos ticks por delante y que el límite del servidor es lo que provoca la divergencia.

<details class="checkpoint">
<summary>Checkpoint: ¿Por qué la corrección salta en el tick 5 en este bucle?</summary>

Porque el servidor frena en el tick 5: la orden del tick 3 llega con latencia 2.

</details>
## Paso 5 — Un ataque rechazado

```bash
python3 -c "
from servidor_seguro import validar
r, err = validar(b'PR\x01\x63\x01\x00x\xdd', {'ventana': []})
print(err)"
```

**Antes de ejecutarlo.** La trama tiene tipo `0x63` (99). ¿Qué devuelve `validar()`?

**Qué deberías ver.**

```text
tipo desconocido
```

`validar()` devuelve `None` y el motivo. Con `validar()` importable se puede probar cada regla sin abrir un socket: es la forma de dejar una suite de casos en el repositorio.

Esa llamada directa es la base de una suite de pruebas: se importa `validar()` y se le pasan tramas una por una, sin abrir puertos ni esperar a que un servidor esté escuchando.

Ese `tipo desconocido` es el quinto caso de la lista de rechazos; con la misma llamada se pueden probar el payload de 100 bytes y la trama corta.

<details class="checkpoint">
<summary>Checkpoint: ¿Por qué es útil llamar a `validar()` directamente y no solo a través del socket?</summary>

Porque se prueba cada regla de forma aislada, sin depender de la red ni de un proceso.

</details>
## Cómo se corrige cada prueba

Cada prueba se compara con su salida literal: si el parseo de la trama no da `(1, 1, b'hola')`, el hex o el checksum están mal; si protobuf no da los tres campos, el tag o el varint no se han calculado con la regla correcta; si FlatBuffers no da 42, el `soffset` o el `uoffset` se han leído con el tamaño equivocado.

En netcode, la prueba se corrige mirando el tick exacto en que el servidor aplica la orden frenada; en el servidor seguro, el motivo debe coincidir y `validar()` no debe lanzar excepciones aunque la trama sea basura.

Esa costumbre sencilla —tener un caso y su salida esperada por escrito— es lo que convierte los ejercicios en una comprobación reproducible y no en una lectura pasiva del capítulo.

## Ejercicios propuestos

1. Cambia el checksum de la trama del paso 1 y observa el error de `leer()`.
2. Añade el campo 4 al protobuf del paso 2 con `adios` y decodifícalo.
3. Construye una tabla FlatBuffers con dos campos `int32` y léela.
4. Repite el paso 4 con `LATENCIA` a 4 y anota el tick de la corrección.
5. Prueba `validar()` con una trama de 65 bytes de payload y con una de 6 bytes.

## Soluciones

1. `checksum invalido`; el checksum es la suma del cuerpo módulo 256.
2. `campo(4, 2, varint(5) + b'adios')` añade `22 05 61 64 69 6f 73`.
3. Duplica la vtable con dos entradas y ajusta `objeto_size` a 12.
4. Al subir la latencia, la corrección se retrasa los mismos ticks que la latencia.
5. `payload demasiado grande` y `trama corta`.

## Lo que acabas de aprender

Las cinco pruebas cubren todo lo visto en estas páginas: trama, protobuf, FlatBuffers, netcode y validación. Todas ellas se resuelven con los mismos bytes y las mismas reglas que ya se explicaron, y ninguna necesita un servidor real escuchando.

Con esto se puede decir que 11.3 está completo: el protocolo propio tiene framing, mensaje, capas, netcode y defensa, y cada parte tiene su salida verificada.

## Para profundizar

- [Framing](01-framing.md), [protobuf y FlatBuffers](02-protobuf-flatbuffers.md), [capas y netcode](03-capas-y-netcode.md) y [validación](04-validacion-servidor.md).
- Documentación de protobuf y FlatBuffers.

## Fuentes

- Salidas capturadas con Python 3.13 sobre `labs/protocolo/`.
- Contenido original del curso bajo CC BY-NC-SA 4.0.
