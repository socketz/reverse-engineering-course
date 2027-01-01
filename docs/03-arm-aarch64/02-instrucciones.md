# ARM64: comparaciones, flags y selección sin saltos

**Nivel:** básico · **Duración:** 3 h · **Prerrequisitos:** 03/01, 02/03

```text
$ qemu-aarch64 ./arm_flags
es_mayor(5,3)=1 maximo(5,3)=5 absoluto(-7)=7
nzcv(5,3)=0x20000000 nzcv(3,5)=0x80000000 nzcv(5,5)=0x60000000
```

Tres comparaciones y tres valores de `nzcv`. En ARM64 no hay `pushfq`: los flags viven en `PSTATE` y se leen con `mrs`. Esta página decodifica esos valores, muestra cómo `cmp` no es más que una resta que descarta el resultado y explica por qué el compilador prefiere `csel` y `cneg` a los saltos.

## Qué vas a saber hacer

- Leer `cmp` y `cset` en un listado ARM64.
- Decodificar `nzcv` en N, Z, C y V.
- Explicar la relación entre `cmp` y `subs`.
- Reconocer `csel`, `cneg` y `cset` como alternativas a un salto.
- Comparar con `cmp`/`jcc`/`cmov` de x86-64.

## El artefacto

`labs/calc/arm_flags.c` tiene cuatro funciones cortas y una que lee `nzcv` con asm inline.

```bash
cd labs/calc
aarch64-linux-gnu-gcc -O0 -g -Wall arm_flags.c -o arm_flags -static
qemu-aarch64 ./arm_flags
aarch64-linux-gnu-gcc -O2 -g -Wall arm_flags.c -o arm_flags_o2 -static
```

Salida:

```text
es_mayor(5,3)=1 maximo(5,3)=5 absoluto(-7)=7
nzcv(5,3)=0x20000000 nzcv(3,5)=0x80000000 nzcv(5,5)=0x60000000
```

El fuente está en [assets/codigo/arm_flags.c](../assets/codigo/arm_flags.c).

## Paso 1 — `cmp` y `cset`

```bash
aarch64-linux-gnu-objdump -d arm_flags | sed -n '/<es_mayor>:/,/ret/p'
```

**Antes de ejecutarlo.** `es_mayor(a, b)` devuelve `a > b`. ¿Cómo se implementa sin un salto?

**Qué deberías ver.**

```text
0000000000400720 <es_mayor>:
  400720:	d10043ff 	sub	sp, sp, #0x10
  400724:	b9000fe0 	str	w0, [sp, #12]
  400728:	b9000be1 	str	w1, [sp, #8]
  40072c:	b9400fe1 	ldr	w1, [sp, #12]
  400730:	b9400be0 	ldr	w0, [sp, #8]
  400734:	6b00003f 	cmp	w1, w0
  400738:	1a9fd7e0 	cset	w0, gt
  40073c:	12001c00 	and	w0, w0, #0xff
  400740:	910043ff 	add	sp, sp, #0x10
  400744:	d65f03c0 	ret
```

`cmp w1, w0` resta `w0` de `w1` y actualiza los flags sin guardar el resultado. `cset w0, gt` escribe 1 en `w0` si se cumple «greater than» y 0 si no. `and #0xff` recorta a 8 bits porque el tipo de retorno es `int` y el compilador no confía en el valor de `cset` (que escribe 0 o 1 en todo el registro).

El orden importa: `cmp w1, w0` compara `w1` con `w0`, y `w1` es el primer argumento (`a`), `w0` el segundo (`b`). Un `cmp` con los operandos cambiados invierte el resultado de `gt`.

Existe también `csetm`, que escribe -1 en vez de 1 cuando se cumple la condición. Se usa cuando el resultado se va a combinar con una máscara: `-1` es todos los bits a uno, así que `and` con `csetm` selecciona o anula un valor sin ramificar. Ver `cset` o `csetm` en un listado dice si el booleano se va a usar como 0/1 o como máscara.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué devuelve `cset w0, gt` si `w1` es menor que `w0`?</summary>

0: la condición &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;gt&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt; no se cumple.

</details>

## Paso 2 — Decodificar `nzcv`

```bash
qemu-aarch64 ./arm_flags | tail -1
```

**Antes de ejecutarlo.** `nzcv(5,3)` devuelve el registro de flags tras `cmp w1, w0` con 5 y 3. ¿Qué bits esperas?

**Qué deberías ver.**

```text
nzcv(5,3)=0x20000000 nzcv(3,5)=0x80000000 nzcv(5,5)=0x60000000
```

Los cuatro bits altos son N (31), Z (30), C (29) y V (28):

- `5 - 3 = 2`: no negativo, no cero, sin desbordamiento, con acarreo (no hubo préstamo) → `0x20000000` = C.
- `3 - 5 = -2`: negativo → `0x80000000` = N.
- `5 - 5 = 0`: cero y con acarreo → `0x60000000` = Z + C.

En ARM la resta se hace como suma del complemento a dos, así que «sin préstamo» pone C a 1. Eso explica que `C` esté a 1 cuando el resultado es positivo o cero, al contrario de lo que muchos esperan de x86.

El bit V (desbordamiento) se pone cuando el resultado con signo no cabe en el tamaño del registro: `0x7fffffff + 1` da `0x80000000`, que como entero con signo es negativo. Ese bit es el que usan las condiciones `vs`/`vc` y el que distingue una comparación con signo de una sin signo cuando hay valores cercanos al límite. En el ejemplo no aparece porque 5 y 3 están lejos de los extremos.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué valor de `nzcv` deja `cmp` de dos números iguales?</summary>

<code>0x60000000</code>: Z y C a 1.

</details>

## Paso 3 — `cmp` es `subs` con destino `xzr`

```bash
aarch64-linux-gnu-objdump -d arm_flags_o2 | grep -m1 -E "\bsubs\b"
```

**Antes de ejecutarlo.** Si `cmp` no guarda el resultado, ¿qué instrucción es realmente?

**Qué deberías ver.**

```text
  400878:	f1000673 	subs	x19, x19, #0x1
```

`subs` resta y actualiza los flags. `cmp a, b` es exactamente `subs xzr, a, b`: el resultado se escribe en el registro cero y se descarta, pero los flags quedan. Igual que `adds` hace la suma con flags y `cmp` no es más que una resta.

Eso importa al leer código: si se ve un `subs` con destino real, el resultado **y** los flags se usan; si se ve un `cmp`, solo los flags. Y si se ve una `sub` normal, no se toca ningún flag.

Ese detalle explica un fallo de lectura frecuente: ver `subs` y pensar que solo resta. Si el destino es un registro real, el resultado se guarda; si es `xzr`, es un `cmp` disfrazado. Y al revés, un `cmp` no se puede usar para calcular una diferencia: el valor se ha perdido.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué diferencia hay entre `sub` y `subs`?</summary>

<code>sub</code> no toca los flags; <code>subs</code> los actualiza.

</details>

## Paso 4 — `csel` y `cneg`: elegir sin saltar

```bash
aarch64-linux-gnu-objdump -d arm_flags_o2 | sed -n '/<maximo>:/,/ret/p'
aarch64-linux-gnu-objdump -d arm_flags_o2 | sed -n '/<absoluto>:/,/ret/p'
```

**Antes de ejecutarlo.** `maximo(a,b)` devuelve el mayor y `absoluto(a)` el valor sin signo. ¿Se implementan con un salto?

**Qué deberías ver.**

```text
00000000004007ec <maximo>:
  4007ec:	6b00003f 	cmp	w1, w0
  4007f0:	1a80a020 	csel	w0, w1, w0, ge
  4007f4:	d65f03c0 	ret
0000000000400800 <absoluto>:
  400800:	7100001f 	cmp	w0, #0x0
  400804:	5a80a400 	cneg	w0, w0, lt
  400808:	d65f03c0 	ret
```

`csel w0, w1, w0, ge` elige `w1` si se cumple `ge` y `w0` si no. `cneg w0, w0, lt` niega `w0` si es menor que cero. Ninguna de las dos ramifica: se ejecutan siempre y el procesador no tiene que predecir nada.

Eso es lo que hace el compilador con `-O2`: convierte los `if` cortos en selecciones condicionales. Con `-O0` se ven los `cmp` seguidos de `b.cond` y saltos, que es lo que se lee en un binario sin optimizar.

Además de rendimiento, la selección sin saltos tiene una ventaja de seguridad: un salto condicional sobre un dato secreto (una clave, un bit de una contraseña) deja una huella en el predictor de ramas que otro proceso puede medir. `csel` no ramifica, así que no deja esa huella. Por eso las bibliotecas criptográficas escriben a mano las comparaciones de secretos con selección condicional y no con `if`.

<details class="checkpoint">
<summary>Checkpoint: ¿Por qué `csel` es más rápido que un salto condicional en un procesador con predicción?</summary>

Porque no hay que predecir una rama ni vaciar el pipeline si la predicción falla.

</details>

## Paso 5 — `b.cond`: el salto condicional

```bash
aarch64-linux-gnu-objdump -d calc_arm | grep -m1 "b.gt"
```

**Antes de ejecutarlo.** En `main` hay un `if (argc < 2)`. ¿Cómo se ve el salto?

**Qué deberías ver.**

```text
  40077c:	540001ac 	b.gt	4007b0 <main+0x50>
```

`b.gt` salta si se cumple `gt` según los flags que dejó el `cmp` anterior. La familia es `b.eq`, `b.ne`, `b.lt`, `b.ge`, `b.gt`, `b.le`, `b.hi`, `b.lo`, `b.cs`, `b.cc`, `b.mi`, `b.pl`, `b.vs`, `b.vc`. Las primeras comparan con signo; `hi`/`lo`/`cs`/`cc` comparan sin signo.

El desplazamiento del salto es relativo al `pc` y está codificado en la propia instrucción, no en un registro, así que se calcula al desensamblar y no se puede cambiar sin reescribir la instrucción entera desde el principio. Por eso un `b.cond` no puede saltar a cualquier dirección: el rango es limitado, y para distancias grandes el compilador usa una secuencia con `adrp` y `br`.

Las condiciones también se pueden negar: `b.le` es lo contrario de `b.gt`, y el compilador elige una u otra según cómo esté escrito el `if` para que el caso más probable caiga en el camino sin salto. En un listado, el orden de los bloques suele delatar cuál consideró probable el autor del código.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué diferencia hay entre `b.gt` y `b.hi`?</summary>

<code>b.gt</code> compara con signo; <code>b.hi</code> compara sin signo (mayor).

</details>

## Paso 6 — Comparar con x86-64

```bash
aarch64-linux-gnu-objdump -d arm_flags_o2 | sed -n '/<es_mayor>:/,/ret/p' | head -4
```

**Antes de ejecutarlo.** En x86-64, `a > b` se compila con `cmp` y `setg` o `cmovg`. ¿Qué instrucciones equivalentes hay aquí?

**Qué deberías ver.**

```text
00000000004007e0 <es_mayor>:
  4007e0:	6b01001f 	cmp	w0, w1
  4007e4:	1a9fd7e0 	cset	w0, gt
  4007e8:	d65f03c0 	ret
```

El paralelo es directo: `cmp` ↔ `cmp`, `cset` ↔ `setcc`, `csel` ↔ `cmovcc`, `cneg` ↔ `neg` + `cmov`, `b.cond` ↔ `jcc`. La diferencia está en los flags: x86-64 los lee con `pushfq`/`popfq` o los consulta con `jcc`, y ARM64 con `mrs`/`msr` sobre `nzcv`.

Y hay una diferencia de filosofía: ARM64 tiene selección condicional en casi todas las instrucciones (`csel`, `cneg`, `cinc`, `csinc`), así que el compilador evita ramificar más a menudo. En x86-64 solo `cmov` cumple ese papel, y solo para mover valores.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué instrucción de x86-64 equivale a `csel`?</summary>

<code>cmovcc</code>.

</details>

## Lo que acabas de aprender

`cmp` es una resta que descarta el resultado y deja N, Z, C y V en `PSTATE`; `cset`, `csel` y `cneg` usan esos flags para elegir valores sin saltar; `b.cond` es el salto condicional. Leer `nzcv` con `mrs` es el equivalente a `pushfq` en x86-64.

Con eso se puede seguir cualquier `if` en un listado ARM64: buscar el `cmp`, mirar qué condición se usa y ver si el compilador eligió un salto o una selección, que es la mitad del trabajo de leer código optimizado.

## Ejercicios

1. Escribe una función que devuelva `a >= b` y comprueba que usa `cset ge`.
2. Lee `nzcv` tras `cmp` de `0x7fffffff` y `-1` y explica el bit V.
3. Compila `arm_flags.c` con `-O0` y `-O2` y cuenta cuántos `b.cond` aparecen en cada caso.

## Para profundizar

- *Arm Architecture Reference Manual for A-profile architecture*, Arm Ltd.
- [Registros y ABI](01-registros-y-abi.md) para el contexto de los registros.
- Módulo 02 para `cmp`/`test`/`jcc` en x86-64.

## Fuentes

- Arm Architecture Reference Manual (ARMv8-A), instrucciones `CMP`, `CSET`, `CSEL`, `CNEG`, `SUBS`.
- Salidas capturadas con GCC 14.2.0 (aarch64-linux-gnu) y QEMU sobre `labs/calc/arm_flags`.
