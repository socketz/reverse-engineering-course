# Constantes y firmas: reconocer algoritmos por sus bytes

**Nivel:** avanzado · **Duración:** 3 h · **Prerrequisitos:** 11.2/01, 01/04

```text
$ python3 firmas.py /usr/lib/x86_64-linux-gnu/libcrypto.so.3
AES S-box      0x47b800 0x47b900 0x47ba00
AES Rcon       -
SHA-256 K[0]   0x4187eb 0x41a59e 0x4ab8e0
SHA-1 IV       0x4ab8a0
MD5 IV         0x4ab8a0
$ python3 firmas.py ../packers/packer
AES S-box      -
AES Rcon       -
SHA-256 K[0]   -
SHA-1 IV       -
MD5 IV         -
```

Un algoritmo criptográfico deja huellas muy reconocibles: la S-box de AES, las constantes de SHA-256, el IV de MD5 y las cabeceras de compresión. Por eso se pueden buscar con un script de veinte líneas antes de leer una sola instrucción del binario. Buscarlas en un binario es más rápido que leer el código. Esta página escribe `firmas.py`, lo ejecuta sobre `libcrypto` y sobre el `packer` del módulo 11.1, y explica qué hacer cuando la constante no aparece.

## Qué vas a saber hacer

- Buscar constantes criptográficas en un binario.
- Explicar por qué una misma constante puede ser de dos algoritmos.
- Interpretar la ausencia de firmas en un binario empaquetado.
- Reconocer cabeceras de compresión.
- Pasar de la constante a la estructura cuando la constante no está.

## Paso 1 — La tabla de firmas

```bash
sed -n '1,12p' firmas.py
```

**Antes de ejecutarlo.** ¿Qué constantes busca el script?

**Qué deberías ver.**

```text
FIRMAS = [
    ("AES S-box",      bytes.fromhex("637c777bf26b6fc5")),
    ("AES Rcon",       bytes.fromhex("01020408102040801b36")),
    ("SHA-256 K[0]",   bytes.fromhex("6a09e667")[::-1]),
    ("SHA-1 IV",       bytes.fromhex("67452301")[::-1]),
    ("MD5 IV",         bytes.fromhex("67452301")[::-1]),
]
```

Cinco patrones: los primeros bytes de la S-box de AES, la tabla `Rcon`, y las constantes iniciales de SHA-256, SHA-1 y MD5. Las tres últimas se buscan en orden invertido (`[::-1]`) porque en memoria se guardan como palabras de 32 bits en little-endian.

Esa tabla es una lista de sospechas, no de certezas: encontrar una constante dice «aquí hay algo de este algoritmo», no «el binario usa este algoritmo».

Ese `bytes.fromhex(...)[::-1]` invierte los bytes de la constante; sin invertir, la búsqueda fallaría porque en memoria la palabra `0x6a09e667` se guarda como `67 e6 09 6a`.

Esa tabla se puede ampliar con más firmas: la tabla de CRC32 (256 enteros de 4 bytes), las constantes de SHA-512, las de Blowfish. Cuantas más firmas, más algoritmos reconocidos.

Esas firmas se sacan de la especificación de cada algoritmo: los primeros bytes de la S-box, los IV, las constantes de ronda. No hace falta memorizarlas; se copian de la documentación y se ponen en la tabla.

<details class="checkpoint">
<summary>Checkpoint: ¿Por qué las constantes de SHA se buscan en orden invertido?</summary>

Porque se guardan como palabras de 32 bits en little-endian.

</details>
## Paso 2 — Buscar en `libcrypto`

```bash
python3 firmas.py /usr/lib/x86_64-linux-gnu/libcrypto.so.3
```

**Antes de ejecutarlo.** `libcrypto` implementa AES, SHA y MD5. ¿Qué firmas aparecen?

**Qué deberías ver.**

```text
AES S-box      0x47b800 0x47b900 0x47ba00
AES Rcon       -
SHA-256 K[0]   0x4187eb 0x41a59e 0x4ab8e0
SHA-1 IV       0x4ab8a0
MD5 IV         0x4ab8a0
```

La S-box aparece tres veces (varias implementaciones de AES), SHA-256 tres veces y SHA-1/MD5 en `0x4ab8a0`. `Rcon` no aparece con ese patrón: la tabla puede estar generada o en otro formato.

Ese resultado es el esperado en una biblioteca criptográfica: muchas copias de cada constante, porque hay varias implementaciones optimizadas.

Ese `while` con `find` busca hasta tres apariciones por firma; en un binario grande habría que limitar más o usar `grep -abo`. El script imprime la lista o un guion si no encuentra nada.

Ese resultado se puede contrastar con `grep -abo` sobre el binario: `grep -abo $'\x63\x7c\x77\x7b' libcrypto.so.3` da los mismos offsets. Tener dos formas de medir lo mismo es la manera de estar seguro.

<details class="checkpoint">
<summary>Checkpoint: ¿Cuántas veces aparece la S-box de AES y en qué offsets?</summary>

Tres veces: &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;0x47b800&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;, &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;0x47b900&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;, &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;0x47ba00&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;.

</details>
## Paso 3 — La ambigüedad de `67452301`

```bash
python3 -c "
d = open('/usr/lib/x86_64-linux-gnu/libcrypto.so.3','rb').read()
print('SHA-1 y MD5 comparten IV inicial:', hex(d.find(bytes.fromhex('67452301')[::-1])))"
```

**Antes de ejecutarlo.** SHA-1 y MD5 empiezan su IV con `67452301`. ¿Cómo se distingue uno de otro?

**Qué deberías ver.**

```text
SHA-1 y MD5 comparten IV inicial: 0x4ab8a0
```

La misma dirección para los dos: la constante sola no distingue. Hay que mirar la estructura: SHA-1 tiene 80 rondas y un digest de 20 bytes; MD5 tiene 64 operaciones y un digest de 16.

Esa es la lección: la constante es el primer indicio, la estructura es la prueba. Un `grep` de `67452301` en un binario dice «hash», no «MD5».

Ese `0x4ab8a0` es la misma dirección para los dos porque la tabla de firmas tiene el mismo patrón; el script no puede distinguirlos y por eso los muestra por separado con el mismo offset.

Ese `0x4ab8a0` es el mismo para los dos porque el patrón es el mismo; para distinguirlos habría que buscar la tabla de constantes de cada ronda, que sí es distinta, o mirar el tamaño del digest en el código.

<details class="checkpoint">
<summary>Checkpoint: ¿Por qué `67452301` no basta para distinguir SHA-1 de MD5?</summary>

Porque comparten el IV inicial; hay que mirar rondas y tamaño del digest.

</details>
## Paso 4 — Buscar en el `packer`

```bash
python3 firmas.py ../packers/packer
```

**Antes de ejecutarlo.** `packer` lleva un payload cifrado con XOR. ¿Aparece alguna firma?

**Qué deberías ver.**

```text
AES S-box      -
AES Rcon       -
SHA-256 K[0]   -
SHA-1 IV       -
MD5 IV         -
```

Ninguna. El `packer` no usa criptografía de verdad (solo XOR) y su payload está cifrado, así que las constantes del payload tampoco se ven.

Ese resultado tiene dos lecturas: o el binario no usa esos algoritmos, o están escondidos. En un binario empaquetado, la ausencia de firmas es una señal de que hay que desempaquetar antes de buscar.

Ese resultado es también la demostración de que un binario empaquetado no se analiza por firmas: el payload está cifrado y el stub no contiene criptografía. Primero se desempaqueta, después se busca.

Ese resultado se puede comprobar con `strings` y con `entropia.py`: el `packer` no tiene cadenas de algoritmos ni secciones de alta entropía, porque su cifrado es un XOR simple.

<details class="checkpoint">
<summary>Checkpoint: ¿Por qué no aparece ninguna firma en `packer`?</summary>

Porque no usa criptografía y el payload está cifrado.

</details>
## Paso 5 — Cabeceras de compresión

```bash
python3 -c "
import zlib
d = zlib.compress(open('secreto.txt','rb').read())
open('secreto.zlib','wb').write(d)
print(d[:2].hex(), len(d))"
python3 -c "print(hex(open('secreto.zlib','rb').read().find(bytes.fromhex('789c'))))"
```

**Antes de ejecutarlo.** `zlib.compress` empieza por `78 9c`. ¿Dónde aparece?

**Qué deberías ver.**

```text
789c 29
0x0
```

`78 9c` en el offset 0 y 29 bytes de salida. Esa cabecera de dos bytes es la firma de un stream zlib por defecto; `78 da` indica mejor compresión y `78 01` ninguna.

Reconocer una cabecera de compresión es útil en un binario: un blob que empieza por `78 9c` se descomprime con `zlib.decompress` y se lee.

Ese `78 9c` es el primer byte de cabecera (método de compresión y flags) más el segundo (comprobación); los dos juntos son la firma del stream. Un blob con esos bytes se descomprime con `zlib.decompress`.

Ese `len(d)` de 29 bytes es el tamaño del stream comprimido; la cabecera sola no dice cuánto ocupa, hay que leer hasta el final del stream o intentar descomprimir.

Esa cabecera se busca también al revés en un binario: un blob que no es texto pero cuyos dos primeros bytes son `78 9c` es candidato a descomprimirse.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué indica la cabecera `78 9c`?</summary>

Que es un stream zlib con compresión por defecto.

</details>
## Paso 6 — Cuando la constante no está

```bash
python3 -c "
print('sin constante: buscar estructura')
print('array de 256 bytes -> S-box, tabla CRC o RC4')
print('bucle de 64/80 rondas -> hash')
print('dos arrays de 256 -> RC4 (KSA + PRGA)')"
```

**Antes de ejecutarlo.** Un binario ofuscado puede generar las constantes en tiempo de ejecución. ¿Qué se mira entonces?

**Qué deberías ver.**

```text
sin constante: buscar estructura
array de 256 bytes -> S-box, tabla CRC o RC4
bucle de 64/80 rondas -> hash
dos arrays de 256 -> RC4 (KSA + PRGA)
```

Cuando la constante no está, se mira la estructura: un array de 256 bytes sugiere S-box, tabla CRC o RC4; un bucle de 64 u 80 rondas con rotaciones sugiere un hash; dos arrays de 256 con un intercambio sugieren RC4.

Ese análisis es más lento que un `grep`, pero es el que funciona cuando el binario está ofuscado o empaquetado.

Esa estructura se busca con herramientas de reconocimiento de funciones (FLIRT, YARA) o a mano con `objdump`; en un binario ofuscado, la estructura puede estar también camuflada.

Ese análisis estructural se hace con `objdump` o con un descompilador; en un binario grande, primero se localizan las funciones que más se parecen a un algoritmo por su tamaño y sus bucles.

Ese array de 256 bytes es la forma más común: lo tienen AES, RC4 y las tablas CRC de 32 bits cada una de ellas.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué estructura sugiere un array de 256 bytes?</summary>

S-box, tabla CRC o RC4.

</details>
## Lo que acabas de aprender

Reconocer criptografía en un binario es, en la mayoría de los casos, buscar constantes: S-box de AES, IV de SHA y MD5, cabeceras zlib. La constante es un indicio; la estructura es la prueba. Y hay que buscar siempre en los dos órdenes de bytes, porque una palabra de 32 bits se guarda al revés. Y en un binario empaquetado, la ausencia de constantes obliga a desempaquetar antes de buscar cualquier cosa.

## Cómo se corrige

La búsqueda se corrige comprobando cada firma con `grep -abo` sobre el binario: si `firmas.py` no encuentra lo que `grep` sí, el problema es el orden de bytes o el patrón.

La ambigüedad se corrige con estructura: contar rondas, mirar el tamaño del digest o buscar la tabla de inicialización completa. Y el ejercicio de CRC32 se corrige comparando la tabla generada con la que publica la especificación del algoritmo.

## Ejercicios

1. Añade a `firmas.py` la tabla CRC32 y pruébala con un binario que la contenga.
2. Busca `78 da` en un fichero comprimido con `zlib.compress(..., 9)`.
3. Busca la S-box en `libcrypto` con `grep -abo` y compara con `firmas.py`.

## Para profundizar

- [Codificación, cifrado y hash](01-codificacion-cifrado-hash.md) y [Claves embebidas y modos](03-claves-embebidas-y-modos.md).
- Documentación de AES, SHA-2 y zlib.

## Fuentes

- Salidas capturadas con Python 3.13 y OpenSSL 3.5.7 sobre `labs/cripto/`.
- Contenido original del curso bajo CC BY-NC-SA 4.0.
