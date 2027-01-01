# Instrucciones de control: `cmp`, saltos, bucles y `switch`

**Nivel:** básico · **Duración:** 3 h · **Prerrequisitos:** 02/01 y 02/02

```text
00000000004011f9: 89 ff               mov    edi,edi
00000000004011fb: ff 24 fd 08 20 40 00 jmp    QWORD PTR [rdi*8+0x402008]
```

Un `switch` de ocho casos se ha convertido en un salto a una dirección que está **en una tabla**, indexada por el argumento. No hay ocho comparaciones: hay una multiplicación por 8, una suma y un `jmp` indirecto. Esta página explica cómo se llega hasta ahí y qué instrucciones hay detrás de un `if` o un `for`.

## Qué vas a saber hacer

- Leer un `if` compilado y saber qué bandera decide la rama.
- Reconstruir un bucle `for` a partir de su salto de salida.
- Distinguir un `switch` resuelto con comparaciones de uno resuelto con tabla.
- Explicar qué guarda `call` en la pila y qué recupera `ret`.
- Reconocer cuándo el compilador elimina la rama (`cmov`).

## El artefacto

`labs/calc/control.c` contiene cuatro funciones: `max`, `sumar_hasta`, `clasificar` (cuatro casos con valores constantes) y `dispatcher` (ocho casos que llaman a funciones distintas). Se compila dos veces:

```bash
cd labs/calc
gcc -O0 -g -no-pie -fno-pie -Wall control.c -o control
./control
```

Salida:

```text
7 10 30 47
```

Los valores son `max(3,7)`, `sumar_hasta(5)`, `clasificar(2)` y `dispatcher(5)`. El último depende de una variable `volatile`, puesta a propósito para que el compilador no pueda reducir las ocho funciones a constantes.

## Paso 1 — Un `if` son dos comparaciones y un salto

```bash
objdump -d -M intel ./control | sed -n '/<max>:/,/^$/p'
```

**Antes de ejecutarlo.** `max` compara `a > b`. ¿Cuántos saltos esperas: uno o dos?

**Qué deberías ver.**

```text
0000000000401126 <max>:
  401126: 55                  push   rbp
  401127: 48 89 e5            mov    rbp,rsp
  40112a: 89 7d fc            mov    DWORD PTR [rbp-0x4],edi
  40112d: 89 75 f8            mov    DWORD PTR [rbp-0x8],esi
  401130: 8b 45 fc            mov    eax,DWORD PTR [rbp-0x4]
  401133: 3b 45 f8            cmp    eax,DWORD PTR [rbp-0x8]
  401136: 7e 05               jle    40113d <max+0x17>
  401138: 8b 45 fc            mov    eax,DWORD PTR [rbp-0x4]
  40113b: eb 03               jmp    401140 <max+0x1a>
  40113d: 8b 45 f8            mov    eax,DWORD PTR [rbp-0x8]
  401140: 5d                  pop    rbp
  401141: c3                  ret
```

Hay dos saltos porque hay dos caminos, y el compilador ha invertido la condición: en lugar de «si `a > b`, salta al bloque del `return a`», hace «si **no** se cumple `a > b`, salta al `return b`». Esa inversión es la norma: el caso más probable o el más corto se queda en línea recta.

El `jle` es un salto **con signo**. Si los valores fueran `unsigned`, aparecería `jbe`.

<details class="checkpoint">
<summary>Checkpoint: ¿Por qué hay un `jmp` incondicional en `40113b` si el `if` ya tiene su salto?</summary>

Porque el bloque del &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;return a&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt; termina y debe saltar por encima del &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;return b&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;; sin él, ejecutaría los dos.

</details>

## Paso 2 — Qué bandera decide el salto

`cmp eax, [rbp-8]` resta y descarta. Las banderas que deja son las que lee `jle`. Se ven en `gdb`, antes y después de la instrucción:

```bash
gdb -q -batch ./control -ex "b *max+0x0d" -ex run \
  -ex "info registers eflags" -ex si -ex "info registers eflags" -ex "x/i \$pc"
```

**Antes de ejecutarlo.** `a=3`, `b=7`. ¿Qué banderas esperas después de la comparación: ZF, CF, SF?

**Qué deberías ver.**

```text
eflags         0x246               [ PF ZF IF ]
eflags         0x297               [ CF PF AF SF IF ]
=> 0x401136 <max+16>:   jle    0x40113d <max+23>
```

Antes de `cmp`, ZF estaba a 1 (residuo de la comparación anterior de `argc`). Después, ZF se apaga, CF y SF se encienden: la resta `3 - 7` da negativo y pide préstamo.

`jle` salta si `ZF=1` **o** `SF≠OF`. Aquí `SF=1` y `OF=0`, así que la condición se cumple y salta al `return b`. La instrucción no sabe nada de `a` ni de `b`: solo mira bits.

<details class="checkpoint">
<summary>Checkpoint: Si `a` y `b` fueran `unsigned`, ¿qué bandera cambiaría de significado y por qué `jle` dejaría de ser correcto?</summary>

CF deja de significar «préstamo» y pasa a ser el acarreo de una resta sin signo; &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;jle&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt; usa SF y OF, que no describen la comparación sin signo.

</details>

## Paso 3 — Un `for` es un salto al final

```bash
objdump -d -M intel ./control | sed -n '/<sumar_hasta>:/,/^$/p'
```

**Antes de ejecutarlo.** Un `for (i=0; i<n; i++)` tiene tres partes. ¿Dónde esperas la comparación: antes del cuerpo o después?

**Qué deberías ver.**

```text
0000000000401142 <sumar_hasta>:
  401142: 55                  push   rbp
  401143: 48 89 e5            mov    rbp,rsp
  401146: 89 7d ec            mov    DWORD PTR [rbp-0x14],edi
  401149: c7 45 fc 00 00 00 00   mov    DWORD PTR [rbp-0x4],0x0
  401150: c7 45 f8 00 00 00 00   mov    DWORD PTR [rbp-0x8],0x0
  401157: eb 0a               jmp    401163 <sumar_hasta+0x21>
  401159: 8b 45 f8            mov    eax,DWORD PTR [rbp-0x8]
  40115c: 01 45 fc            add    DWORD PTR [rbp-0x4],eax
  40115f: 83 45 f8 01         add    DWORD PTR [rbp-0x8],0x1
  401163: 8b 45 f8            mov    eax,DWORD PTR [rbp-0x8]
  401166: 3b 45 ec            cmp    eax,DWORD PTR [rbp-0x14]
  401169: 7c ee               jl     401159 <sumar_hasta+0x17>
  40116b: 8b 45 fc            mov    eax,DWORD PTR [rbp-0x4]
  40116e: 5d                  pop    rbp
  40116f: c3                  ret
```

La estructura es la de un `while`: primero salta a la condición, y solo entra al cuerpo si `i < n`. El incremento está **dentro** del cuerpo, antes del salto de vuelta, así que el cuerpo se ejecuta, se incrementa y se vuelve a comprobar.

Ese `jmp` de la primera línea parece redundante, pero no lo es: sin él, el cuerpo se ejecutaría al menos una vez, como un `do-while`. El compilador con `-O0` no reordena nada.

<details class="checkpoint">
<summary>Checkpoint: Si `n` vale 0, ¿cuántas veces se ejecuta el `add` de `40115c`?</summary>

Ninguna: el &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;jmp&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt; inicial lleva a la condición antes de entrar al cuerpo.

</details>

## Paso 4 — `switch` con valores constantes: cadena de comparaciones

```bash
objdump -d -M intel ./control | sed -n '/<clasificar>:/,/^$/p' | head -12
```

**Antes de ejecutarlo.** Cuatro casos y un `default`. ¿Esperas una tabla o cuatro `cmp`?

**Qué deberías ver.**

```text
0000000000401170 <clasificar>:
  401170: 55                  push   rbp
  401171: 48 89 e5            mov    rbp,rsp
  401174: 89 7d fc            mov    DWORD PTR [rbp-0x4],edi
  401177: 83 7d fc 03         cmp    DWORD PTR [rbp-0x4],0x3
  40117b: 74 35               je     4011b2 <clasificar+0x42>
  40117d: 83 7d fc 03         cmp    DWORD PTR [rbp-0x4],0x3
  401181: 7f 36               jg     4011b9 <clasificar+0x49>
  401183: 83 7d fc 02         cmp    DWORD PTR [rbp-0x4],0x2
  401187: 74 22               je     4011ab <clasificar+0x3b>
  401189: 83 7d fc 02         cmp    DWORD PTR [rbp-0x4],0x2
  40118d: 7f 2a               jg     4011b9 <clasificar+0x49>
```

Cada caso se comprueba dos veces: una con `je`, otra con `jg` para descartar los mayores. Es el patrón que genera `-O0` y el que hay que reconocer cuando se ve una función con veinte comparaciones seguidas.

<details class="checkpoint">
<summary>Checkpoint: ¿Por qué el compilador compara dos veces el mismo valor (`cmp ...,0x3` seguido de `je` y de `jg`)?</summary>

Porque &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;-O0&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt; genera la comprobación de igualdad y, sin optimizar, no reutiliza las banderas para la de orden.

</details>

## Paso 5 — `switch` con tabla de saltos

Con optimización y ocho casos que llaman a funciones distintas, el compilador cambia de estrategia:

```bash
gcc -O2 -fno-pie -no-pie -Wall control.c -o control_o2
objdump -d -M intel ./control_o2 | sed -n '/<dispatcher>:/,/^$/p' | head -8
```

**Antes de ejecutarlo.** Ocho casos consecutivos. ¿Qué estructura de datos permite llegar a cualquiera sin comparar?

**Qué deberías ver.**

```text
00000000004011f0 <dispatcher>:
  4011f0: 83 ff 07            cmp    edi,0x7
  4011f3: 0f 87 47 fe ff ff   ja     401040 <dispatcher.cold>
  4011f9: 89 ff               mov    edi,edi
  4011fb: ff 24 fd 08 20 40 00 jmp    QWORD PTR [rdi*8+0x402008]
```

El `cmp edi,7` con `ja` es el control de rango: si el índice se sale, salta al código frío que devuelve `-1`. Después, `jmp QWORD PTR [rdi*8+0x402008]` lee **una dirección de 8 bytes** de la tabla y salta ahí.

La tabla está en `.rodata`:

```bash
objdump -s -j .rodata ./control_o2 | head -5
```

**Qué deberías ver.**

```text
 402000 01000200 00000000 30124000 00000000  ........0.@.....
 402010 40124000 00000000 50124000 00000000  @.@.....P.@.....
```

`0x00401230`, `0x00401240`, `0x00401250`… son direcciones de código, no datos. Cada ocho bytes, una entrada. El `mov edi,edi` que las precede no hace nada útil salvo **cero-extender** el índice y que el cálculo de la dirección sea correcto.

<details class="checkpoint">
<summary>Checkpoint: ¿Por qué la tabla empieza en `0x402008` y no en `0x402000`?</summary>

Porque hay ocho bytes de relleno antes de la primera entrada; el índice 0 debe apuntar a la entrada 0, y la base real es &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;0x402008&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;.

</details>

## Paso 6 — `call` guarda la vuelta, `ret` la recupera

```bash
gdb -q -batch ./calc -ex "b suma" -ex "run 5" -ex bt
```

**Antes de ejecutarlo.** Dentro de `suma`, ¿cómo sabe el procesador a qué instrucción de `main` debe volver?

**Qué deberías ver.**

```text
#0  suma (a=5, b=3) at calc.c:4
#1  0x00000000004011e7 in main (argc=2, argv=0x7ffdca083748) at calc.c:13
```

`0x4011e7` es la instrucción **siguiente** al `call suma` en `main`. La ha puesto allí el propio `call`, que empuja la dirección de retorno antes de saltar; `ret` la saca de la pila y salta a ella. Por eso una pila corrupta permite cambiar el flujo: si se sobrescribe esa dirección, `ret` vuelve a donde diga el atacante.

<details class="checkpoint">
<summary>Checkpoint: Si `suma` hiciera `pop` de un valor sin `push` previo, ¿qué dirección usaría el `ret`?</summary>

La que hubiera en la cima en ese momento, que no sería la de vuelta: el programa saltaría a una dirección arbitraria.

</details>

## Lo que acabas de aprender

Un `if` es una comparación y un salto condicional, y la condición suele estar invertida para dejar el camino corto en línea recta. Un `for` es un salto al final que comprueba antes de entrar, con el incremento dentro del cuerpo.

Un `switch` puede resolverse con comparaciones encadenadas o con una tabla de direcciones en `.rodata` y un `jmp` indirecto. Y toda llamada guarda su vuelta en la pila: ahí está la conexión entre el control de flujo y la explotación del taller T0.

## Ejercicios

1. Escribe un `switch` de tres casos y compílalo con `-O0` y `-O2`. ¿En qué momento aparece la tabla?
2. Cambia `max` para que use `unsigned` y localiza el salto que cambia de `jle` a `jbe`.
3. Provoca un `switch` con casos no consecutivos (0, 10, 100) y explica por qué el compilador vuelve a la cadena de comparaciones.

## Para profundizar

- Intel SDM, volumen 2: `CMP`, `TEST`, `Jcc`, `CALL`, `RET`, `JMP`.
- Jorgensen, *x86-64 Assembly Language Programming with Ubuntu*, §7.7 y §8.3: https://commons.libretexts.org/book/eng-19854
- El taller T0 usa exactamente este mecanismo para desviar el `ret`.

## Las banderas, una por una

`cmp` y `test` no guardan el resultado: solo dejan las banderas. Las cuatro que se usan en los saltos condicionales son:

| Bandera | Nombre | Se activa cuando |
|---|---|---|
| ZF | cero | el resultado es 0 |
| CF | acarreo | hubo préstamo o desbordamiento sin signo |
| SF | signo | el bit más alto del resultado es 1 |
| OF | desbordamiento | el resultado con signo no cabe |

`jz`/`je` miran ZF; `js` mira SF; `jc`/`jb` miran CF; `jo` mira OF. Los saltos «mayor» y «menor» combinan dos banderas, y por eso `jg` no es lo mismo que `ja`: uno interpreta los números con signo y el otro sin signo.

Una instrucción que casi nunca se explica: `test a, b` hace un AND y descarta el resultado, igual que `cmp` hace una resta. Se usa para comprobar bits concretos sin alterar el operando.

> **Procedencia.** Adaptado de Ed Jorgensen, *x86-64 Assembly Language Programming with Ubuntu*, §7.6–7.7 (CC BY-NC-SA 4.0). Traducción y cambios: curso de Reverse Engineering, 2026. https://commons.libretexts.org/book/eng-19854
## Fuentes

- Ed Jorgensen, *x86-64 Assembly Language Programming with Ubuntu*, §7.7 (control) y §8.3 (ejemplos con bucles), CC BY-NC-SA 4.0.
- Salidas capturadas con GCC 14.2.0, binutils 2.44 y GDB 16.3 sobre `labs/calc/control.c`.
