# Tipos, alineación y endianness

**Nivel:** básico · **Duración:** 3 h · **Prerrequisitos:** 01/05

```text
int        44 33 22 11
-1         ff ff ff ff
float 1.5  00 00 c0 3f
texto      41 42 00
```

Cuatro volcados de memoria del mismo programa. El entero `0x11223344` aparece al revés; el `-1` ocupa cuatro bytes de unos; el `1.5` no se parece a nada legible; y el texto termina en un cero que no se ve. Esta página explica por qué cada uno está así, y por qué `sizeof(struct A)` devuelve 8 cuando sus campos suman 5.

## Qué vas a saber hacer

- Mapear tipos de C a tamaños y rangos.
- Calcular el relleno de una estructura y comprobarlo con `offsetof`.
- Leer un volcado de memoria e identificar little-endian.
- Explicar el complemento a dos y el formato IEEE 754 sin calculadora.
- Reconocer una cadena por su terminador nulo.

## El artefacto

`labs/calc/tipos.c` declara dos estructuras con los mismos campos en distinto orden, un entero negativo, un `float` y una cadena, y vuelca sus bytes.

```bash
cd labs/calc
gcc -O0 -g -no-pie -fno-pie -Wall tipos.c -o tipos
./tipos
```

Salida:

```text
sizeof A=8 B=8 offset i en A=4
int        44 33 22 11
-1         ff ff ff ff
float 1.5  00 00 c0 3f
texto      41 42 00
```

El fuente está en [assets/codigo/tipos.c](../assets/codigo/tipos.c).

## Paso 1 — Tamaños y rangos

```bash
gdb -q -batch ./tipos -ex "p sizeof(long)" -ex "p sizeof(int)" -ex "p sizeof(void*)"
```

**Antes de ejecutarlo.** ¿Cuántos bytes crees que ocupa un `long` en Linux de 64 bits? ¿Y en Windows?

**Qué deberías ver.**

```text
$1 = 8
$2 = 4
$3 = 8
```

`sizeof` no es una función: lo resuelve el compilador. Si el mismo fuente se compila con `mingw` para Windows, `sizeof(long)` devuelve 4, porque el modelo de datos de Windows es LLP64 (los `long` se quedan en 32 bits) y el de Linux es LP64.

Los tamaños en x86-64 Linux son:

| Tipo | Bytes | Rango sin signo | Rango con signo |
|---|---|---|---|
| `char` | 1 | 0 … 255 | −128 … 127 |
| `short` | 2 | 0 … 65.535 | −32.768 … 32.767 |
| `int` | 4 | 0 … 4.294.967.295 | −2.147.483.648 … 2.147.483.647 |
| `long` (Linux) | 8 | 0 … 2⁶⁴−1 | −2⁶³ … 2⁶³−1 |
| `long` (Windows) | 4 | igual que `int` | igual que `int` |
| `float` | 4 | — | IEEE 754 |
| `double` | 8 | — | IEEE 754 |
| puntero | 8 | — | — |

La fila del `long` es la trampa clásica: en Windows es de 32 bits aunque el proceso sea de 64. Un binario de Windows que usa `long` para direcciones pierde la mitad alta.

Hay dos detalles más que conviene tener presentes. El primero es que `char` puede ser con signo o sin signo según la plataforma; si un programa compara un `char` con 200, el resultado cambia. El segundo es la **promoción de enteros**: en una operación, los tipos menores de `int` se convierten a `int` antes de operar, y eso explica instrucciones `movsx`/`movzx` que parecen innecesarias.

Cuando un valor se sale del rango, el comportamiento no es un error: es **desbordamiento**. Un `int` que pasa de `2³¹−1` se convierte en negativo, y un `unsigned` que pasa de su máximo vuelve a cero. Los compiladores modernos aprovechan que el desbordamiento con signo es comportamiento indefinido en C para optimizar, y de ahí vienen fallos difíciles de reproducir.

> **Procedencia.** Tamaños y correspondencia con C adaptados de Ed Jorgensen, *x86-64 Assembly Language Programming with Ubuntu*, §2.2 (CC BY-NC-SA 4.0). Traducción y cambios: curso de Reverse Engineering, 2026. https://commons.libretexts.org/book/eng-19854

<details class="checkpoint">
<summary>Checkpoint: ¿Por qué `size_t` es de 8 bytes en un binario de 64 bits y no de 4?</summary>

Porque representa un tamaño de memoria y debe cubrir el espacio de direcciones de 64 bits.

</details>

## Paso 2 — Alineación: dos estructuras, el mismo tamaño

```bash
./tipos | head -1
```

**Antes de ejecutarlo.** `struct A { char c; int i; }` suma 5 bytes. ¿Cuánto devuelve `sizeof`?

**Qué deberías ver.**

```text
sizeof A=8 B=8 offset i en A=4
```

Ocho, no cinco. El `int` debe empezar en una dirección múltiplo de 4, así que el compilador inserta **3 bytes de relleno** después del `char`. `offsetof(struct A, i)` lo confirma: 4, no 1.

`struct B` invierte el orden (`int` primero, `char` después) y también ocupa 8: los 4 bytes del `int`, el `char` y 3 de relleno al final para que el array de estructuras mantenga la alineación.

Reordenar campos de mayor a menor tamaño suele ahorrar memoria; en una struct con cientos de miles de elementos, la diferencia es real.

<details class="checkpoint">
<summary>Checkpoint: ¿Cuánto ocuparía `struct { char a; char b; int c; }` y por qué?</summary>

Ocho: dos &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;char&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt; (2 bytes), 2 de relleno para alinear el &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;int&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;, y 4 del &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;int&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;.

</details>

## Paso 3 — El relleno se ve en memoria

```bash
gdb -q -batch ./tipos -ex "b main" -ex run -ex "x/8bx &a"
```

**Antes de ejecutarlo.** Los tres bytes de relleno, ¿valen cero?

**Qué deberías ver.**

```text
0x7ffe4e799928: 0x41  0xf6  0x79  0x86  0x44  0x33  0x22  0x11
```

`0x41` es la `'A'`; luego tres bytes con **basura** (`f6 79 86`), que es el relleno sin inicializar; después los cuatro del `int`.

Ese detalle tiene consecuencias prácticas: comparar estructuras con `memcmp` es incorrecto, porque compara también el relleno. Y un volcado de memoria que parece contener datos aleatorios puede ser simplemente padding.

<details class="checkpoint">
<summary>Checkpoint: ¿Por qué no se puede usar `memcmp` para comparar dos structs inicializadas campo a campo?</summary>

Porque el relleno puede contener cualquier valor, y &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;memcmp&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt; lo compara también.

</details>

## Paso 4 — Endianness: el entero va al revés

```bash
./tipos | sed -n '2p'
```

**Antes de ejecutarlo.** `0x11223344` en hexadecimal. Si la memoria empieza por el byte menos significativo, ¿qué cuatro bytes esperas?

**Qué deberías ver.**

```text
int        44 33 22 11
```

Ese es **little-endian**: el byte de menor peso (`0x44`) va primero. x86-64, ARM en modo normal y RISC-V lo usan por defecto. En **big-endian** (MIPS, PowerPC, algunos protocolos de red) el orden sería `11 22 33 44`.

Consecuencias: al leer un volcado hay que invertir los bytes mentalmente, y al interpretar un protocolo de red hay que convertir (`ntohl`, `htons`). Un error de endianness convierte `0x11223344` en `0x44332211`, y el programa sigue funcionando con valores absurdos.

La comprobación inversa también sirve: si un volcado de red muestra `00 00 00 01`, el valor es 1 en big-endian pero 16.777.216 en little-endian. Por eso las funciones `ntohl` y `htonl` existen y por eso los formatos de fichero declaran su endianness en la cabecera.

En reversing, el endianness afecta a cómo se leen las constantes de un listado: `mov eax,0x11223344` es un inmediato legible, pero en memoria aparecerá `44 33 22 11`. Y en un binario de otra arquitectura, el mismo volcado hay que leerlo al revés.

<details class="checkpoint">
<summary>Checkpoint: Un volcado muestra `01 00 00 00`. ¿Qué entero de 32 bits es en little-endian?</summary>

El entero 1.

</details>

## Paso 5 — Complemento a dos: −1 son cuatro bytes de unos

```bash
./tipos | sed -n '3p'
```

**Antes de ejecutarlo.** ¿Cómo se representa `-1` en 32 bits?

**Qué deberías ver.**

```text
-1         ff ff ff ff
```

El complemento a dos define el negativo como «invertir bits y sumar uno». Para `-1`: `00000001` → `11111110` → `11111111`. Por eso `-1` es todo unos y por eso la suma funciona sin circuitos especiales: `1 + (−1) = 0` descartando el acarreo.

El rango con signo de 32 bits va de `−2³¹` a `2³¹−1`; el de 64, de `−2⁶³` a `2⁶³−1`. El bit más alto es el de signo, pero el procesador no lo interpreta: lo hacen las instrucciones (`idiv` frente a `div`, `jg` frente a `ja`).

> **Procedencia.** Representación de enteros y complemento a dos adaptados de Ed Jorgensen, *x86-64 Assembly Language Programming with Ubuntu*, §3.1 (CC BY-NC-SA 4.0). https://commons.libretexts.org/book/eng-19854

<details class="checkpoint">
<summary>Checkpoint: ¿Qué valor tiene `0xFFFFFFFF` si se interpreta como `int`? ¿Y como `unsigned`?</summary>

Como &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;int&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;, −1; como &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;unsigned&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;, 4.294.967.295.

</details>

## Paso 6 — Coma flotante y texto

```bash
./tipos | sed -n '4,5p'
```

**Antes de ejecutarlo.** `1.5` es exacto en binario. ¿Qué bits esperas en IEEE 754 de 32 bits?

**Qué deberías ver.**

```text
float 1.5  00 00 c0 3f
texto      41 42 00
```

`0x3FC00000` es `1.5` en IEEE 754: signo 0, exponente 127 (sesgado) y mantisa `0.5`. Leído al revés en memoria, `00 00 c0 3f`.

El texto es más simple: `41` y `42` son `A` y `B` en ASCII, y `00` es el terminador. Ese cero es la razón de que `strlen` necesite recorrer la cadena: no hay longitud almacenada.

Los valores que no son potencias de dos no se representan exactamente; `0.1` en binario es una fracción infinita, igual que `1/3` en decimal. Comparar `float` con `==` es un error clásico.

> **Procedencia.** IEEE 754 y representación de caracteres adaptados de Ed Jorgensen, *x86-64 Assembly Language Programming with Ubuntu*, §3.3 y §3.4 (CC BY-NC-SA 4.0). https://commons.libretexts.org/book/eng-19854

<details class="checkpoint">
<summary>Checkpoint: ¿Por qué `0.1 + 0.2` no da exactamente `0.3` en `float`?</summary>

Porque ninguno de los dos se representa de forma exacta en binario y la suma acumula el error de redondeo.

</details>

## Lo que acabas de aprender

Un tipo no es una etiqueta: es un tamaño, un rango y una alineación. El compilador inserta relleno para que cada campo empiece donde el procesador lo espera, y ese relleno no se inicializa. Los enteros van en little-endian en x86-64, los negativos en complemento a dos y los `float` en IEEE 754.

Leer un volcado sin saber esto es adivinar. Con esto, `44 33 22 11` es un número, `ff ff ff ff` es menos uno y `41 42 00` es una cadena. Y `sizeof` deja de ser un número mágico: es la suma de los campos más el relleno que impone la alineación.

## Ejercicios

1. Declara `struct { char a; short b; int c; }` y predice `sizeof` y los `offsetof` antes de compilar.
2. Escribe un programa que imprima los bytes de `double 0.1` y explica por qué no es exacto.
3. Convierte a mano `0x3F800000` y comprueba con el programa si es `1.0`.

## Para profundizar

- Jorgensen, *x86-64 Assembly Language Programming with Ubuntu*, capítulo 3: https://commons.libretexts.org/book/eng-19854
- IEEE 754-2019, y el conversor de `float` de cualquier calculadora científica.
- Página de [PLT, GOT e IAT](05-elf.md) para ver cómo se cargan estos datos en un ejecutable.

## Fuentes

- Ed Jorgensen, *x86-64 Assembly Language Programming with Ubuntu*, §2.2, §3.1, §3.3 y §3.4, CC BY-NC-SA 4.0.
- Salidas capturadas con GCC 14.2.0 y GDB 16.3 sobre `labs/calc/tipos.c`.
