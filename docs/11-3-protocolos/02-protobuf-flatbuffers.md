# protobuf y FlatBuffers sin esquema

**Nivel:** avanzado · **Duración:** 3 h · **Prerrequisitos:** 11.3/01

```text
$ python3 -c "from protobuf import campo, varint; m = campo(1,0,varint(150)) + campo(2,2,varint(4)+b'hola') + campo(3,0,varint(7)); print(m.hex(' '))"
08 96 01 12 04 68 6f 6c 61 18 07
$ python3 -c "from protobuf import decodificar; print(decodificar(bytes.fromhex('0896011204686f6c611807')))"
[(1, 0, 150), (2, 2, b'hola'), (3, 0, 7)]
$ python3 -c "from flat import construir, leer; b = construir(42); print(len(b), b.hex(' ')); print(leer(b))"
20 0c 00 00 00 08 00 08 00 04 00 00 00 08 00 00 00 2a 00 00 00
{'tabla': 12, 'vtable': 4, 'vtable_size': 8, 'objeto_size': 8, 'campo0': 42}
```

protobuf y FlatBuffers no se leen como un texto: son binarios con reglas propias. protobuf escribe cada campo con un tag `(número << 3) | tipo`, y los enteros con varint. FlatBuffers escribe una tabla en el buffer y una vtable con los desplazamientos. Esta página construye los dos a mano, sin `protoc` ni generadores.

## Qué vas a saber hacer

- Codificar y decodificar un varint.
- Leer el tag de un campo protobuf y separar número y wire type.
- Decodificar un mensaje protobuf completo sin esquema.
- Reconocer protobuf por sus bytes y no por su magia.
- Leer una tabla FlatBuffers con su vtable.

## Paso 1 — Construir un mensaje protobuf

```bash
cd labs/protocolo
python3 - <<'EOF'
from protobuf import varint, campo
m = campo(1, 0, varint(150)) + campo(2, 2, varint(4) + b"hola") + campo(3, 0, varint(7))
print(len(m), m.hex(" "))
EOF
```

**Antes de ejecutarlo.** El campo 1 vale 150 (varint), el campo 2 es el texto `hola` y el campo 3 vale 7. ¿Qué bytes salen?

**Qué deberías ver.**

```text
11 08 96 01 12 04 68 6f 6c 61 18 07
```

Once bytes. El tag del campo 1 es `0x08`: `1 << 3 | 0 = 8`. El valor 150 se escribe `96 01`, porque no cabe en siete bits. El campo 2 es `0x12`: `2 << 3 | 2 = 18`; detrás van la longitud 4 y `68 6f 6c 61` (`hola`). El campo 3 es `0x18`: `3 << 3 | 0 = 24`, con el valor `07`.

No hay cabecera ni magia de ningún tipo en absoluto, ni un solo byte fijo: el mensaje empieza directamente con el primer tag, y por eso en un volcado hex no se distingue de otros binarios a primera vista.

Ese mensaje se construye sin ningún archivo `.proto`: basta conocer el número de campo, el tipo y el valor. En un análisis real pasa lo contrario, se tienen los bytes y se busca el esquema; el proceso es el mismo, pero al revés.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué bytes forman el tag del campo 2 y por qué?</summary>

<code>0x12 = (2 &lt;&lt; 3) | 2</code>; tipo 2 es length-delimited.

</details>
## Paso 2 — Decodificar a mano

```bash
python3 - <<'EOF'
from protobuf import decodificar
print(decodificar(bytes.fromhex("0896011204686f6c611807")))
EOF
```

**Antes de ejecutarlo.** Los bytes son los mismos, escritos en hex continuo. ¿Qué devuelve el decodificador?

**Qué deberías ver.**

```text
[(1, 0, 150), (2, 2, b'hola'), (3, 0, 7)]
```

Tres tuplas `(número de campo, wire type, valor)`. El decodificador lee el tag, separa número y tipo con `tag >> 3` y `tag & 7`, y según el tipo lee un varint (wt 0) o una secuencia con longitud (wt 2).

Ese es todo el parser: un bucle que avanza `i` hasta el final del buffer. Sin esquema no hay nombres de campo, pero sí números, tipos y valores, que muchas veces bastan para entender qué viaja en el mensaje.

Esa salida se obtiene también con `protoc --decode_raw < mensaje.bin`, que hace exactamente lo mismo sin esquema: muestra números de campo y valores, pero no nombres. El parser propio sirve cuando no hay `protoc` o cuando se quiere integrar en un script.

<details class="checkpoint">
<summary>Checkpoint: ¿Cómo se separan el número de campo y el wire type?</summary>

<code>tag &gt;&gt; 3</code> da el número; <code>tag &amp; 7</code>, el tipo.

</details>
## Paso 3 — El varint

```bash
python3 - <<'EOF'
from protobuf import varint
for n in (7, 150, 300):
    print(n, varint(n).hex(" "))
EOF
```

**Antes de ejecutarlo.** 150 ocupa dos bytes (`96 01`). ¿Cuántos ocupa 300 y por qué?

**Qué deberías ver.**

```text
7 07
150 96 01
300 ac 02
```

El varint escribe siete bits por byte y usa el bit alto como «sigue». 150 = `10010110`: los siete bits bajos `0010110` (0x16) con el bit alto puesto dan `0x96`, y el resto `1` da `0x01`. 300 = `100101100`: sale `0xac 0x02`. 7 cabe en siete bits, así que es `0x07`.

Esa regla explica por qué un entero pequeño ocupa un byte y uno grande varios, y por qué no hay que leerlo con `struct` de tamaño fijo: el tamaño depende del valor y hay que leerlo hasta que el bit alto se apague.

Esa prueba con tres valores muestra el corte: 7 cabe en un byte, 150 y 300 necesitan dos. El límite está en 127 (`0x7f`); a partir de 128 aparece el segundo byte, y así sucesivamente.

<details class="checkpoint">
<summary>Checkpoint: ¿Cuántos bytes ocupa 300 en varint y por qué?</summary>

Dos bytes (&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;ac 02&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;), porque 300 no cabe en siete bits.

</details>
## Paso 4 — Reconocer protobuf sin magia

```bash
python3 - <<'EOF'
from protobuf import decodificar
try:
    decodificar(bytes.fromhex("0d 00 00 00 00"))
except ValueError as e:
    print("error:", e)
EOF
```

**Antes de ejecutarlo.** No hay magia; el decodificador recorre tags hasta el final. ¿Qué pasa si aparece un wire type que no soporta?

**Qué deberías ver.**

```text
error: wire_type 5 no soportado
```

`0x0d` es tag `1 << 3 | 5`: wire type 5 (32 bits). El decodificador no lo soporta y falla. En un mensaje real habría que leer cuatro bytes y seguir.

Como no hay magia, reconocer protobuf es un juicio: tags que se repiten de forma coherente, longitudes que cuadran y varints que terminan donde deben. Se confirma con `protoc --decode_raw`, si está instalado, o con un parser propio que recorre el buffer y avisa en cuanto un tag no encaja.

Ese error también es una pista: un byte `0x0d` al principio de un buffer es compatible con un tag de tipo 5, que es lo que emite un campo `fixed32`. Un analista lo prueba y, si cuadra, ya sabe que ese campo ocupa cuatro bytes.

<details class="checkpoint">
<summary>Checkpoint: ¿Por qué protobuf no tiene magia y cómo se reconoce?</summary>

Porque es un formato posicional; se reconoce por la coherencia de los tags.

</details>
## Paso 5 — Una tabla FlatBuffers

```bash
python3 - <<'EOF'
from flat import construir, leer
b = construir(42)
print(len(b), b.hex(" "))
print(leer(b))
EOF
```

**Antes de ejecutarlo.** El buffer tiene un offset raíz, una vtable y la tabla con un entero 42. ¿Qué estructura describe `leer()`?

**Qué deberías ver.**

```text
20 0c 00 00 00 08 00 08 00 04 00 00 00 08 00 00 00 2a 00 00 00
{'tabla': 12, 'vtable': 4, 'vtable_size': 8, 'objeto_size': 8, 'campo0': 42}
```

Veinte bytes. En el offset 0 hay un `uoffset` de 4 bytes que apunta a 12 (la tabla). La vtable está en el offset 4: `vtable_size = 8`, `objeto_size = 8` y el campo 0 en `+4`. La tabla empieza en 12 con un `soffset` de 8 (12 − 4), y el campo 0 en 12 + 4 = 16 vale `0x2a` (42).

La vtable dice qué campos existen y dónde están dentro del objeto, y los campos ausentes se marcan con desplazamiento 0; el `soffset` es la distancia hacia atrás hasta la vtable, y el `uoffset` del inicio es la distancia hacia delante hasta la tabla. Por eso se puede leer un campo sin recorrer todo el buffer, que es la razón por la que FlatBuffers se usa en juegos: acceso directo y cero copias.

Ese `08 00 08 00 04 00 00 00` es la vtable en crudo: dos enteros de 16 bits para los tamaños y dos entrada de campo, una con desplazamiento 4 y otra a 0 (campo ausente). Leerla a mano es incómodo, pero explica por qué el formato es rápido.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué guarda la vtable y cómo se localiza la tabla desde el byte 0?</summary>

La vtable guarda los desplazamientos de los campos; la tabla se localiza con el &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;uoffset&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt; del byte 0.

</details>
## Paso 6 — Los límites de ambos formatos

```bash
python3 - <<'EOF'
print("protobuf: longitud en cada campo; limite el tamano")
print("protobuf: campo desconocido se ignora o se cuida")
print("flatbuffers: verificar offsets dentro del buffer")
EOF
```

**Antes de ejecutarlo.** ¿Qué validaciones necesita un parser de estos formatos?

**Qué deberías ver.**

```text
protobuf: longitud en cada campo; limite el tamano
protobuf: campo desconocido se ignora o se cuida
flatbuffers: verificar offsets dentro del buffer
```

En protobuf, un campo de tipo 2 declara una longitud que puede ser mayor que el buffer: el parser debe comprobar `i + ln <= len(buf)` antes de cortar, o leerá fuera de rango. Los campos desconocidos se ignoran o se conservan, según el caso.

En FlatBuffers, cada offset se usa para saltar dentro del buffer: si apunta fuera, el parser lee basura o se cae. Un parser que lee un FlatBuffers de una fuente no confiable debe validar todos los offsets.

Esa validación de longitudes es la misma que se hizo con la trama `PR` en 11.3/01: un campo declara un tamaño y el parser comprueba que cabe antes de cortar el payload.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué comprobación necesita un campo protobuf de tipo 2?</summary>

Que &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;i + longitud &amp;amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;= len(buf)&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;.

</details>
## Lo que acabas de aprender

protobuf codifica cada campo con un tag `(número << 3) | tipo` y los enteros con varint; sin esquema se leen números, tipos y valores. FlatBuffers escribe un buffer con un offset raíz, una tabla y una vtable que dice dónde está cada campo.

Ninguno de los dos tiene magia, y los dos necesitan que el parser valide longitudes y desplazamientos antes de leer, porque ambos se usan sobre datos que llegan de fuera.

## Cómo se corrige

Cada paso se comprueba con el hex literal: si el primer byte no es el tag esperado, el cálculo `(número << 3) | tipo` está mal. Si un varint no termina, faltan bits o se ha leído con un tamaño fijo.

En FlatBuffers, si un campo sale absurdo, casi siempre el `soffset` o el `uoffset` se ha leído con el signo equivocado o con el tamaño equivocado (4 bytes, no 2).

## Ejercicios

1. Añade un campo 4 de tipo 2 con la cadena `adios` y decodifícalo.
2. Escribe un buffer FlatBuffers con dos campos int32 y léelos.
3. Mete un campo de tanto como 1000 y comprueba cuántos bytes ocupa.

## Para profundizar

- [Framing de un protocolo binario](01-framing.md).
- Gramática de protobuf y documentación de FlatBuffers.

## Fuentes

- Salidas capturadas con Python 3.13 sobre `labs/protocolo/`.
- Contenido original del curso bajo CC BY-NC-SA 4.0.
