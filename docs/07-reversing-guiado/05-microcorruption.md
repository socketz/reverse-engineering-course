# Microcorruption: un CTF de 16 bits en el navegador

**Nivel:** principiante · **Duración:** 3 h · **Prerrequisitos:** 07/04, 01/02

```text
$ python3 micro16.py
0x4400 -> 0044
5e 4a -> 0x4a5e
0x2400 -> 0024
pila -> ['0x4a5e'] 0x23fe
```

Microcorruption es un reto de ingeniería inversa de Square (antes Matasano) que se juega en el navegador: un candado electrónico con un procesador de 16 bits, un desensamblador, registros y memoria. No hay binario que descargar: el «programa» es el firmware del candado que se ve en la interfaz. Esta página prepara lo que hace falta para jugarlo —little-endian de 16 bits, pila, registros, cómo se construye un payload— y da el orden de los niveles. El juego en sí no se puede ejecutar desde este contenedor; las cuentas y el progreso se llevan en `microcorruption.com`.

## Qué vas a saber hacer

- Escribir y leer palabras de 16 bits en little-endian.
- Simular una pila de 16 bits y entender qué hace `ret`.
- Explicar qué son `r4`–`r15`, `sp` y `sr` en el procesador del juego.
- Construir un payload de palabras de 16 bits con `struct.pack`.
- Seguir el orden de niveles y qué se aprende en cada uno.

## El artefacto

`labs/micro/micro16.py` es una calculadora mínima de palabras de 16 bits y de pila.

```bash
cd labs/micro
python3 micro16.py
```

Salida:

```text
0x4400 -> 0044
5e 4a -> 0x4a5e
0x2400 -> 0024
pila -> ['0x4a5e'] 0x23fe
```

El fuente está en [assets/codigo/micro16.py](../assets/codigo/micro16.py).

## Paso 1 — Palabras de 16 bits en little-endian

```bash
python3 micro16.py | head -3
```

**Antes de ejecutarlo.** El procesador del juego es de 16 bits. ¿Cómo se guarda `0x4400` en memoria?

**Qué deberías ver.**

```text
0x4400 -> 0044
5e 4a -> 0x4a5e
0x2400 -> 0024
```

Al revés de como se escribe: el byte bajo primero. `0x4400` se guarda como `00 44`, y `0x2400` como `00 24`. Leer dos bytes `5e 4a` da `0x4a5e`. Es el mismo little-endian de 01/02, aplicado a palabras de dos bytes.

Eso es la primera fuente de errores en el juego: se escribe una dirección como `0x4a5e` y hay que teclear `5e4a` en el campo de entrada. La calculadora lo hace con `struct.pack("<H", x)` y `struct.unpack("<H", ...)`.

<details class="checkpoint">
<summary>Checkpoint: ¿Cómo se guardan en memoria los bytes de la dirección `0x4400`?</summary>

<code>00 44</code>: el byte bajo primero.

</details>
## Paso 2 — La pila y `ret`

```bash
python3 -c "import micro16; r, sp = micro16.pila([0x4400, 0x4a5e]); print([hex(x) for x in r], hex(sp))"
```

**Antes de ejecutarlo.** `pila()` apunta `sp` a `0x2400`, empuja dos palabras y hace un `ret` (saca una). ¿Qué queda en `sp` y qué devuelve el `ret`?

**Qué deberías ver.**

```text
['0x4a5e'] 0x23fe
```

Cada `push` resta 2 a `sp` y escribe una palabra; el `ret` lee la palabra en `[sp]` y suma 2. Tras dos `push`, `sp` vale `0x23fc`; tras el `ret`, `0x23fe` y el valor leído es `0x4a5e`, la última palabra empujada.

Ese es el mecanismo de 07/04 en 16 bits: si un búfer en la pila se desborda, lo que se escribe por encima de él acaba en la dirección de retorno, y el `ret` salta ahí. En el juego, el objetivo de muchos niveles es exactamente ese: sobrescribir el retorno con la dirección de una función que abre el candado.

La simulación no usa la pila real del proceso: mantiene una lista de Python y un contador `sp`, porque lo que le interesa es la regla, no la dirección concreta. En el juego, la pila está en una zona fija de la memoria y el desbordamiento se ve en el panel de memoria: las letras `41` aparecen justo antes de la dirección de retorno.

<details class="checkpoint">
<summary>Checkpoint: ¿Cuánto vale `sp` después de dos `push` y un `ret`, partiendo de `0x2400`?</summary>

<code>0x23fe</code>.

</details>
## Paso 3 — Registros y flags del procesador

```bash
python3 -c "a=(0xffff+1)&0xffff; print(hex(a), 'Z=', int(a==0), 'C=', int(0xffff+1>0xffff))"
```

**Antes de ejecutarlo.** El juego muestra `r4`–`r15`, `sp`, `pc` y `sr`. ¿Qué representa `sr`?

**Qué deberías ver.**

```text
0x0 Z= 1 C= 1
```

`sr` es el registro de estado: los flags de la última operación. El cálculo muestra el caso de `0xffff + 1`: el resultado en 16 bits es `0`, se pone `Z` (zero) y `C` (carry) porque hubo acarreo. En el desensamblador del juego, las instrucciones `cmp` y `test` actualizan esos flags y los saltos condicionales (`jne`, `jeq`, `jge`) los consultan, igual que en x86-64.

Los registros `r0`–`r3` son especiales en el procesador del juego (`pc`, `sp`, `sr` y un registro de constantes); los de propósito general visibles son `r4`–`r15`. Cuando el juego muestra `r4 = 0x1234`, es una palabra de 16 bits, no un registro de 64 como en x86-64.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué flag se pone cuando el resultado de una operación es cero?</summary>

El flag &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;Z&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;.

</details>
## Paso 4 — Construir un payload de palabras

```bash
python3 -c "
import struct
w = lambda x: struct.pack('<H', x & 0xffff)
p = w(0x4141)*8 + w(0x4400)
print('payload:', p.hex())
print('bytes:', len(p))
"
```

**Antes de ejecutarlo.** Un búfer de 16 bytes y una dirección de retorno de 2 bytes. ¿Cuántos bytes hay que enviar y en qué orden?

**Qué deberías ver.**

```text
payload: 414141414141414141414141414141410044
bytes: 18
```

Dieciséis bytes de relleno (`0x41` repetido) y dos de la dirección `0x4400`, que en little-endian es `0044`. El total, 18 bytes. El campo de entrada del juego acepta una cadena hexadecimal: ese `payload` se pega tal cual.

La misma idea que en 07/04, con dos diferencias: las direcciones son de 16 bits y el relleno se escribe como palabras (`w(0x4141)` produce dos bytes `41 41`), no como bytes sueltos. Si el relleno tuviera un número impar de bytes, la dirección quedaría desalineada y el `ret` leería una palabra que mezcla relleno y dirección.

<details class="checkpoint">
<summary>Checkpoint: ¿Por qué el payload de 18 bytes lleva la dirección como `0044` y no como `4400`?</summary>

Porque en little-endian el byte bajo va primero: &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;0x4400&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt; se escribe &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;00 44&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;.

</details>
## Paso 5 — Cómo se juega cada nivel

```bash
python3 micro16.py | tail -1
```

**Antes de ejecutarlo.** El juego da un desensamblador, un panel de memoria y un campo de entrada. ¿Cuál es el orden de trabajo?

**Qué deberías ver.**

```text
pila -> ['0x4a5e'] 0x23fe
```

El orden es el mismo de 06/01, adaptado a la interfaz: primero se lee el desensamblador y se busca la función que valida (la que compara con una constante o llama a `unlock`); después se mira dónde está el búfer y a qué distancia está el retorno; después se construye el payload con la calculadora; y por último se prueba y se mira el panel de memoria si no sale.

Los primeros niveles del juego son `ret2win` en 16 bits: un `ret` que se sobrescribe con la dirección de `unlock`. Los siguientes añaden comparación de contraseña, un `strcpy` que se desborda, un `printf` con formato, y más adelante ASLR y canarios. Cada uno introduce una técnica que ya está en este curso: el desbordamiento en 01/03, el canario en 04/08, la GOT en 01/05.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué se busca primero en el desensamblador del juego?</summary>

La función que valida o la que abre el candado.

</details>
## Paso 6 — Límites de este laboratorio

```bash
python3 -c "print('microcorruption.com se juega en el navegador; no hay binario local')"
```

**Antes de ejecutarlo.** ¿Qué se puede verificar aquí y qué no?

**Qué deberías ver.**

```text
microcorruption.com se juega en el navegador; no hay binario local
```

Lo verificable en este contenedor es la aritmética de 16 bits, la pila y la construcción de payloads: eso es lo que hace `micro16.py` y lo que se ha comprobado en los pasos anteriores. Lo que no se puede verificar aquí es el juego en sí: el firmware de cada nivel, los registros y la memoria solo existen dentro de la página web, y este entorno no tiene navegador con salida a `microcorruption.com`.

Por eso esta página no incluye capturas del juego ni soluciones de niveles concretos: serían datos no reproducibles. Lo que se lleva el lector es el método y las cuentas; el resto se aprende jugando, con la calculadora al lado.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué parte de este laboratorio se ha verificado con comandos y qué parte no?</summary>

Se ha verificado la aritmética de 16 bits, la pila y los payloads; el juego no.

</details>
## Qué se aprende en cada tramo

Los niveles del juego van en dificultad creciente y cada tramo introduce una idea. Los primeros (los «tutorial») enseñan a leer el desensamblador y a sobrescribir el retorno con la dirección de `unlock`: es el ret2win de 07/04 en 16 bits. Los siguientes añaden una contraseña que se compara y hay que encontrar dónde se guarda, lo que es el `strcmp` de 07/01 otra vez pero en memoria.

Después aparecen los desbordamientos de búfer en funciones que copian cadenas, y ahí se usa lo de 01/03: dónde está el retorno, cuánto relleno hace falta, qué dirección tiene `unlock`. Más adelante el juego introduce un `printf` mal usado, que es una vulnerabilidad distinta: en lugar de sobrescribir la pila, se leen y escriben direcciones de memoria con el formato de la cadena.

Los tramos finales del juego añaden lo que se ve en 04/08: aleatorización de direcciones, canarios y bloques ejecutables. Lo que se aprende ahí es a mirar el mapa de memoria y los registros para saber qué se puede hacer, que es exactamente lo que se hace con `checksec` y `/proc/<pid>/maps` en un binario real.

## Lo que acabas de aprender

Microcorruption es un CTF de 16 bits que se juega en el navegador. Lo que hay que saber para empezar es lo mismo de siempre en versión corta: little-endian de dos bytes, una pila que crece hacia abajo con `push`/`ret`, registros de 16 bits con flags en `sr` y un payload que se construye con `struct.pack("<H", ...)`.

Con esa calculadora y el método de 07/04, los primeros niveles son directos; los siguientes añaden las mismas técnicas que los módulos 01 a 04 explican en 64 bits.

## Ejercicios

1. Escribe una función que convierta una dirección de 16 bits a su representación en bytes y viceversa, y pruébala con `0x4400` y `0x4a5e`.
2. Simula una pila con tres `push` y dos `ret`; anota `sp` y los valores devueltos.
3. Construye un payload para un búfer de 32 bytes que salte a `0x4a5e` y compruébalo con `xxd` o `od`.

## Para profundizar

- Microcorruption (https://microcorruption.com/): niveles y documentación del procesador.
- [ret2win](04-rop-emporium.md) para la versión de 64 bits.
- [Tipos y endianness](../01-binarios/02-tipos-y-endianness.md).

## Fuentes

- Salidas capturadas con Python 3.13 sobre `labs/micro/micro16.py`.
- Microcorruption, Square: descripción pública del reto y de su procesador de 16 bits.
