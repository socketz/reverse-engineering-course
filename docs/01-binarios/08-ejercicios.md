# Ejercicios del módulo 01: cinco cálculos resueltos

**Nivel:** básico · **Duración:** 2 h · **Prerrequisitos:** 01/01 a 01/07

```text
$ readelf -p .rodata ./calc | head -3
String dump of section '.rodata':
  [     4]  uso: %s <n>\n
  [    11]  %d %ld\n
```

Una cadena en el offset 4 de `.rodata`. Si `.rodata` empieza en `0x402000`, la cadena está en `0x402004`, y en el listado de `main` tiene que aparecer esa dirección. Este es el tipo de cálculo que se pide en los ejercicios del módulo: no adivinar, calcular y comprobar con el listado, porque un número que parece razonable puede estar mal por un tamaño de elemento o un bit de bandera.

## Qué vas a saber hacer

- Convertir un offset de sección en una dirección virtual.
- Calcular la dirección de un elemento de un array a partir de su base.
- Deducir el tamaño de un chunk a partir de lo pedido a `malloc`.
- Decidir a qué región pertenece una dirección mirando el mapa.
- Pasar de una RVA de PE a una dirección virtual.

## Paso 1 — De offset de sección a dirección

```bash
readelf -SW ./calc | grep "\.rodata"
readelf -p .rodata ./calc | head -4
```

**Antes de ejecutarlo.** La cadena está en el offset 4 de `.rodata`. ¿Qué dirección tiene?

**Qué deberías ver.**

```text
  [15] .rodata   PROGBITS  0000000000402000 002000 000019 00  A  0  0  4
String dump of section '.rodata':
  [     4]  uso: %s <n>\n
  [    11]  %d %ld\n
```

`.rodata` empieza en `0x402000`; la cadena, en `0x402000 + 4 = 0x402004`. Se comprueba en el listado:

```bash
objdump -d -M intel ./calc | grep -m1 "402004"
```

**Qué deberías ver.**

```text
  401194: be 04 20 40 00   mov    esi,0x402004
```

`main` carga esa dirección como argumento de `fprintf`. La cuenta cuadra.

El mismo método sirve para cualquier referencia a datos: se toma la dirección que aparece en el listado, se le resta la base de la sección y el resultado es el offset que se ve en el volcado. Si la resta no da un offset razonable, la dirección no pertenece a esa sección y la hipótesis es incorrecta.

<details class="checkpoint">
<summary>Checkpoint: ¿En qué dirección está la segunda cadena, la del formato de `printf`?</summary>

<code>0x402011</code>: <code>.rodata</code> + 0x11.

</details>

## Paso 2 — La dirección de un elemento de array

```bash
gdb -q -batch ./insn -ex start -ex "p &arr[3]" -ex "p arr[3]"
```

**Antes de ejecutarlo.** `arr` es un array de `int` y su base es `0x404060`. ¿Qué dirección tiene el cuarto elemento?

**Qué deberías ver.**

```text
$1 = (int *) 0x40406c <arr+12>
$2 = 40
```

`0x404060 + 3*4 = 0x40406c`. El desplazamiento `+12` que imprime `gdb` es el mismo cálculo en decimal. Y el valor, 40, es el que el programa imprime como tercer número.

El cálculo es siempre `base + índice * sizeof(tipo)`, y ese producto es el que aparece como escala en el modo de direccionamiento. Cambiar el tipo cambia la escala: con `long` sería `*8` y con `char` sería `*1`. Por eso el compilador genera un `lea` con escala distinta según el tipo, y por eso un error de tipo en el análisis desplaza todas las direcciones.

<details class="checkpoint">
<summary>Checkpoint: ¿Cuál sería la dirección de `arr[7]` y cuántos bytes ocupa el array completo?</summary>

<code>0x40407c</code>; el array ocupa 32 bytes (8 <code>int</code>).

</details>

## Paso 3 — El tamaño de un chunk

```bash
gdb -q -batch ./heap -ex "b 9" -ex run -ex "x/2gx a-16"
```

**Antes de ejecutarlo.** Se pidieron 16 bytes. ¿Qué valor esperas en el campo `size`?

**Qué deberías ver.**

```text
0x1c784290: 0x0000000000000000  0x0000000000000021
```

`0x21` = 32 (bloque) + 1 (bit `PREV_INUSE`). Para 100 bytes el cálculo es el mismo pero redondeado a 16: 100 → 112 (0x70), más el bit → `0x71`.

La fórmula general, que glibc documenta en los comentarios de `malloc.c`, es: se suma 8 al tamaño pedido (la cabecera del siguiente bloque se cuenta aparte en glibc), se redondea a 16 y se le suma 1 si el bloque anterior está en uso. Para 16 bytes: 16 + 8 = 24, redondeado a 16 → 32, más 1 → `0x21`. Para 100: 108 → 112, más 1 → `0x71`.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué `size` tendría un `malloc(1)`?</summary>

<code>0x21</code>, igual que 16 bytes: el mínimo de un chunk es 32 bytes de bloque.

</details>

## Paso 4 — A qué región pertenece una dirección

```bash
./maps | grep -E "\[stack\]|\[heap\]"
```

**Antes de ejecutarlo.** La dirección de una variable local es `0x7ffc...`. ¿En qué región cae?

**Qué deberías ver.**

```text
0ee98000-0eeb9000 rw-p 00000000 00:00 0  [heap]
7ffce99a6000-7ffce99c7000 rw-p 00000000 00:00 0  [stack]
```

`0x7ffc...` está dentro de `[stack]`; `0x0ee9...` dentro de `[heap]`. La comparación se hace por rangos, no por prefijos: una dirección está en la región si es mayor o igual que el inicio y menor que el fin.

Ese detalle importa porque dos regiones pueden compartir prefijo y no ser la misma. Un script que compare cadenas se equivoca; uno que compare enteros no. Y cuando una dirección no cae en ninguna región, el proceso la tiene mapeada de forma anónima o el puntero está corrupto.

<details class="checkpoint">
<summary>Checkpoint: ¿En qué región cae una dirección `0x401234`?</summary>

En &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;.text&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;, la región &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;r-xp&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt; que empieza en &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;0x401000&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;.

</details>

## Paso 5 — De RVA a dirección virtual en un PE

```bash
objdump -p calc.exe | grep -E "ImageBase|AddressOfEntryPoint"
```

**Antes de ejecutarlo.** La RVA del punto de entrada es `0x13f0` y la base `0x140000000`. ¿Qué dirección resulta?

**Qué deberías ver.**

```text
AddressOfEntryPoint     00000000000013f0
ImageBase               0000000140000000
```

La dirección es `0x1400013f0`. La misma operación sirve para la IAT: la entrada de `SetUnhandledExceptionFilter` está en la RVA `0xd208`, es decir, en `0x14000d208`, que es lo que muestra el comentario del `call *0xbfd3(%rip)`.

La suma se hace en 64 bits y sin desbordamiento porque la base es alta. Si un PE se carga en otra base por ASLR, todas las direcciones cambian a la vez y las RVA del fichero siguen siendo las mismas: por eso las herramientas muestran RVA y el cargador suma la base.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué dirección tiene la primera entrada de la IAT de `KERNEL32.dll`, en la RVA `0xd1d0`?</summary>

<code>0x14000d1d0</code>.

</details>

## Errores frecuentes al corregir

Tres despistes aparecen siempre que se corrigen estos ejercicios. El primero es confundir el offset de fichero con la dirección virtual: en un ELF con `-no-pie` coinciden a partir de `0x400000`, pero en un PE no, porque `FileAlignment` y `SectionAlignment` son distintos. El segundo es olvidar el tamaño del elemento al calcular un array: `arr+12` no es «tres» sino «tres `int`».

El tercero es leer el `size` de un chunk sin quitar el bit `PREV_INUSE`. Un `0x21` no significa 33 bytes, sino 32 más la bandera. Si se compara con el tamaño pedido, hay que restar 1 y luego restar la cabecera.

Ninguno de los tres se detecta mirando el resultado: el número sale y parece razonable, y solo al compararlo con el listado o con el volcado de la sección aparece la discrepancia. Se detectan comprobando la cuenta con el listado, que es lo que se pide en cada paso.

## Ejercicios propuestos

1. Calcula el offset exacto desde `buf` hasta la dirección de retorno en `stack.c` y compruébalo con `gdb`.
2. ¿Cuánto ocupa `.bss` en el fichero y cuánto en memoria? Compruébalo con `readelf -S`.
3. ¿Cuál es el punto de entrada de `calc` en Linux y a qué función de la libc llama?
4. Explica en dos frases la diferencia entre GOT e IAT y en qué se parecen.
5. Escribe `0x12345678` tal y como aparecería en memoria en little-endian.

## Cómo se estudia este módulo

El módulo 01 no se aprueba leyendo: se aprueba calculando. La rutina que funciona es siempre la misma. Primero se identifica la sección o la región implicada; después se toma la base; después se suma el offset o el índice por el tamaño; y por último se comprueba con el listado o con `gdb`.

Si la comprobación no coincide, el error casi siempre está en uno de esos cuatro pasos, no en la teoría. Por eso conviene escribir la cuenta en papel antes de mirar la herramienta: si el resultado no aparece, se sabe qué paso revisar.

Los cinco ejercicios resueltos cubren las cuatro conversiones que aparecen en el resto del curso: offset de sección a dirección, índice de array a dirección, tamaño pedido a tamaño de chunk y RVA a dirección virtual. Con esas cuatro, se puede leer cualquier dirección que aparezca en un listado y decidir si es código, dato, montón o pila.

Hay una quinta conversión que conviene practicar aunque no esté en los cinco ejercicios: la inversa. Dada una dirección, encontrar a qué variable corresponde. Se hace restando la base de la sección y buscando el offset en `nm` o en el volcado de símbolos. Es la operación que se usa cuando un listado muestra `mov eax, [rip+0x2eac]` y hay que decidir qué variable global está tocando.

Para eso sirve `nm -n`, que ordena los símbolos por dirección. Si la dirección cae entre dos símbolos, el acceso está en medio de una estructura o de un array, y el offset dentro de ella es la diferencia con el símbolo anterior. Ese cálculo es el día a día del análisis estático y se apoya en lo mismo que los cinco ejercicios: bases, tamaños y offsets.

Por último, conviene acostumbrarse a comprobar con dos herramientas distintas. Un cálculo hecho con `readelf` se confirma con `gdb`; uno hecho con `gdb`, con el listado de `objdump`. Cuando las dos coinciden, la probabilidad de error baja mucho; cuando no, el fallo está en la hipótesis sobre la base o el tamaño.

## Soluciones

1. 24 bytes: 16 del buffer y 8 del `rbp` guardado; se comprueba con `p/x $rbp - &buf`. Si el compilador añade un canario, el offset cambia porque el canario se coloca entre el buffer y el `rbp`.
2. En el fichero, 0 bytes (`NOBITS`); en memoria, el tamaño que declara la sección (0x10 en `calc`). Esa asimetría explica por qué un array grande sin inicializar no engorda el ejecutable pero sí el proceso.
3. `0x401060`, que corresponde a `_start`; llama a `__libc_start_main`. El `main` no es el punto de entrada: lo llama la libc después de inicializar el entorno.
4. La GOT es la tabla de direcciones resueltas en ELF y la IAT la de PE; ambas guardan punteros a funciones importadas y las rellena el cargador. Se diferencian en que ELF puede resolver de forma perezosa con la PLT y PE resuelve todo al cargar.
5. `78 56 34 12`. El byte menos significativo va primero; si se leyera al revés sería big-endian y el valor impreso cambiaría por completo.

## Para profundizar

- [Mapa de memoria](01-memoria.md), [tipos](02-tipos-y-endianness.md), [PLT/GOT](05-elf.md) y [PE](06-pe.md).
- `man 5 elf`, `man 5 proc`.

## Fuentes

- Salidas capturadas con GCC 14.2.0, binutils 2.44 y GDB 16.3 sobre `labs/calc`.
