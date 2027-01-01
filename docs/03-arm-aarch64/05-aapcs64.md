# ARM64: AAPCS64, estructuras y extensión de argumentos

**Nivel:** intermedio · **Duración:** 3 h · **Prerrequisitos:** 03/01, 03/04

```text
$ qemu-aarch64 ./arm_abi
par=1,2 grande=10,20,30 sum=60 ext=200,-56 tres=7,8,9
```

Una estructura de 16 bytes vuelve en dos registros; una de 24, por un puntero que el llamador pasa en `x8`; una de 12, empaquetada en dos registros con `bfxil`. Esta página recorre las reglas de AAPCS64 para estructuras y para argumentos más pequeños que un registro, y las compara con x86-64.

## Qué vas a saber hacer

- Saber cuándo una estructura se devuelve en registros y cuándo por puntero.
- Localizar el puntero oculto de retorno en `x8`.
- Explicar cómo se pasa una estructura grande por valor.
- Leer la extensión de `char`, `short` e `int` en el listado.
- Comparar con SysV y con Windows x64.

## El artefacto

`labs/calc/arm_abi.c` devuelve estructuras de 12, 16 y 24 bytes, pasa una de 24 por valor y convierte `unsigned char` y `signed char` a `long`.

```bash
cd labs/calc
aarch64-linux-gnu-gcc -O0 -g -Wall arm_abi.c -o arm_abi -static
qemu-aarch64 ./arm_abi
```

Salida:

```text
par=1,2 grande=10,20,30 sum=60 ext=200,-56 tres=7,8,9
```

El fuente está en [assets/codigo/arm_abi.c](../assets/codigo/arm_abi.c).

## Paso 1 — Estructura de 16 bytes: dos registros

```bash
aarch64-linux-gnu-objdump -d arm_abi | sed -n '/<devolver_par>:/,/ret/p' | tail -5
```

**Antes de ejecutarlo.** `struct par { long a; long b; }` ocupa 16 bytes. ¿Dónde vuelve?

**Qué deberías ver.**

```text
  40073c:	a94107e0 	ldp	x0, x1, [sp, #16]
  400740:	910083ff 	add	sp, sp, #0x20
  400744:	d65f03c0 	ret
```

En `x0` y `x1`, con un `ldp` que carga los dos a la vez. La regla de AAPCS64 es: si la estructura cabe en 16 bytes, se devuelve en `x0` y `x1` (o en `d0`/`d1` si es de punto flotante). El llamador la recibe con `stp x0, x1, [sp, #128]` y ya tiene los dos campos en memoria.

Ese límite de 16 bytes es el que decide todo lo demás: por debajo, todo va en registros; por encima, hace falta memoria y un puntero.

La regla se aplica igual a los tipos de punto flotante: una estructura de hasta 16 bytes formada solo por `float` o `double` (HFA, *homogeneous floating-point aggregate*) vuelve en `d0`–`d3` o `v0`–`v3`. Y si la estructura mezcla enteros y flotantes, se parte: los campos enteros van a `x0`/`x1` y los flotantes a sus registros, siempre que no se pase del límite. Esa partición es la causa de que dos compiladores distintos generen código parecido pero no idéntico para la misma estructura.

<details class="checkpoint">
<summary>Checkpoint: ¿En qué registros vuelve una estructura de 16 bytes con dos `long`?</summary>

En &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;x0&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt; y &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;x1&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;.

</details>

## Paso 2 — Estructura de 12 bytes: empaquetada

```bash
aarch64-linux-gnu-objdump -d arm_abi | sed -n '/<devolver_tres>:/,/ret/p' | tail -8
```

**Antes de ejecutarlo.** `struct tres { int a; int b; int c; }` ocupa 12 bytes. ¿Cómo caben tres enteros en dos registros?

**Qué deberías ver.**

```text
  400800:	b9402be1 	ldr	w1, [sp, #40]
  400804:	b3407c20 	bfxil	x0, x1, #0, #32
  400808:	aa0203e4 	mov	x4, x2
  40080c:	aa0003e5 	mov	x5, x0
  400810:	aa0403e0 	mov	x0, x4
  400814:	aa0503e1 	mov	x1, x5
  400818:	9100c3ff 	add	sp, sp, #0x30
  40081c:	d65f03c0 	ret
```

Los tres `int` se empaquetan: dos en `x0` (16 bits… en realidad 32 + 32) y el tercero en la mitad baja de `x1`. `bfxil` inserta los bits de un registro en otro en la posición indicada, que es como el compilador construye el par.

La regla no es «un campo por registro» sino «los bytes de la estructura se copian a los registros en orden». Por eso una estructura de 12 bytes usa 1,5 registros y una de 16 usa dos completos.

<details class="checkpoint">
<summary>Checkpoint: ¿Cuántos registros usa una estructura de 8 bytes con un solo `long`?</summary>

Uno solo: los 8 bytes caben en un registro.

</details>

## Paso 3 — Estructura de 24 bytes: el puntero en `x8`

```bash
aarch64-linux-gnu-objdump -d arm_abi | sed -n '/<devolver_grande>:/,/ret/p' | head -6
aarch64-linux-gnu-objdump -d arm_abi | sed -n '/<devolver_grande>:/,/ret/p' | tail -6
```

**Antes de ejecutarlo.** `struct grande` tiene tres `long` (24 bytes). No cabe en dos registros. ¿Dónde se construye?

**Qué deberías ver.**

```text
0000000000400748 <devolver_grande>:
  400748:	d10103ff 	sub	sp, sp, #0x40
  40074c:	aa0803e3 	mov	x3, x8
  400750:	f9000fe0 	str	x0, [sp, #24]
```

```text
  400780:	a9000460 	stp	x0, x1, [x3]
  400784:	f9000862 	str	x2, [x3, #16]
  400788:	910103ff 	add	sp, sp, #0x40
  40078c:	d65f03c0 	ret
```

La función no devuelve la estructura en registros: el llamador reserva sitio y pasa la dirección en `x8`. La función copia el resultado ahí con `stp x0, x1, [x3]` y `str x2, [x3, #16]`. En el llamador:

```bash
aarch64-linux-gnu-objdump -d arm_abi | sed -n '/<main>:/,/bl.*devolver_grande/p' | tail -4
```

**Qué deberías ver.**

```text
  4007d8:	9101a3e0 	add	x0, sp, #0x68
  4007dc:	aa0003e8 	mov	x8, x0
  4007e0:	d28003c2 	mov	x2, #0x1e
```

`add x0, sp, #0x68` calcula la dirección del destino en la pila de `main` y `mov x8, x0` la pasa como argumento oculto. `x8` es el registro de resultado indirecto de AAPCS64: no es un argumento normal y no se usa para otra cosa en las llamadas.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué registro usa AAPCS64 para el puntero de retorno de una estructura grande?</summary>

<code>x8</code>.

</details>

## Paso 4 — Estructura grande por valor: se pasa por referencia

```bash
aarch64-linux-gnu-objdump -d arm_abi | sed -n '/<sumar_grande>:/,/ret/p'
```

**Antes de ejecutarlo.** `sumar_grande(struct grande g)` recibe la estructura por valor. ¿Se copian 24 bytes a la pila?

**Qué deberías ver.**

```text
0000000000400790 <sumar_grande>:
  400790:	f81f0ff3 	str	x19, [sp, #-16]!
  400794:	aa0003f3 	mov	x19, x0
  400798:	f9400261 	ldr	x1, [x19]
  40079c:	f9400660 	ldr	x0, [x19, #8]
  4007a0:	8b000021 	add	x1, x1, x0
  4007a4:	f9400a60 	ldr	x0, [x19, #16]
  4007a8:	8b000020 	add	x0, x1, x0
  4007ac:	f84107f3 	ldr	x19, [sp], #16
  4007b0:	d65f03c0 	ret
```

No se copia: el llamador pasa la **dirección** de su copia en `x0`, y la función lee los campos con `ldr` desde `x19`. La semántica de C es «por valor», pero la ABI pasa un puntero a una copia que hace el llamador; la función no puede modificar la original.

Ese es el mismo truco que en x86-64 SysV para estructuras de más de 16 bytes, y explica por qué una función que recibe una estructura grande y no la modifica puede leer directamente de la pila del llamador.

Eso tiene una consecuencia práctica: si la estructura es grande y la función solo lee uno de sus campos, el listado muestra un `ldr` con el offset del campo sobre el puntero, sin copia previa. Y si la función la devuelve, el llamador puede quedarse con la copia sin que la original cambie.

<details class="checkpoint">
<summary>Checkpoint: ¿Por qué la función llamada no puede modificar la estructura original aunque reciba un puntero?</summary>

Porque el puntero apunta a una copia que hizo el llamador, no al original.

</details>

## Paso 5 — Extensión de argumentos estrechos

```bash
aarch64-linux-gnu-objdump -d arm_abi | sed -n '/<ext_u>:/,/ret/p' | tail -3
aarch64-linux-gnu-objdump -d arm_abi | sed -n '/<ext_s>:/,/ret/p' | tail -3
```

**Antes de ejecutarlo.** `ext_u(unsigned char)` y `ext_s(signed char)` devuelven `long`. ¿Qué instrucción carga el valor?

**Qué deberías ver.**

```text
  400798:	39403fe0 	ldrb	w0, [sp, #15]
  40079c:	910043ff 	add	sp, sp, #0x10
```

```text
  4007ac:	39803fe0 	ldrsb	x0, [sp, #15]
  4007b0:	910043ff 	add	sp, sp, #0x10
```

`ldrb` carga sin signo en `w0` y deja los 32 bits altos de `x0` a cero; `ldrsb` carga con signo y extiende a 64 bits en `x0`. El resultado es `200` y `-56`. La diferencia está en la instrucción, no en el tipo del registro.

Y hay un detalle de plataforma: en ARM Linux, `char` sin calificador es **sin signo** por defecto, al contrario que en x86-64. Por eso `char c = -56` en ARM vale 200, y el programa necesitó `signed char` para obtener -56. En un binario ARM, ver `ldrb` donde se esperaba `ldrsb` suele ser eso.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué instrucción usaría el compilador para convertir un `short` con signo a `long`?</summary>

<code>ldrsh</code>.

</details>

## Paso 6 — Comparar con x86-64 y Windows

```bash
aarch64-linux-gnu-objdump -d arm_abi | sed -n '/<devolver_par>:/,/ret/p' | tail -3
```

**Antes de ejecutarlo.** En x86-64 SysV, una estructura de 16 bytes vuelve en `rax` y `rdx`. ¿Qué cambia?

**Qué deberías ver.**

```text
  40073c:	a94107e0 	ldp	x0, x1, [sp, #16]
  400740:	910083ff 	add	sp, sp, #0x20
  400744:	d65f03c0 	ret
```

En x86-64 SysV las estructuras de hasta 16 bytes vuelven en `rax` y `rdx`, y las mayores por puntero oculto en `rdi`. En Windows x64 solo caben en `rax` las de 8 bytes; las mayores van por puntero en `rcx`. En ARM64 el límite es 16 bytes y el puntero oculto va en `x8`, que es un registro reservado a ese uso.

Resumen de la regla ARM64: hasta 16 bytes, en `x0`/`x1` empaquetados; más de 16, el llamador reserva y pasa la dirección en `x8`; como parámetro, hasta 16 bytes se copian a registros y más de 16 se pasa un puntero a una copia.

Los flotantes siguen su propio camino: `double` y `float` se pasan en `d0`–`d7` (los primeros ocho), no en `x0`–`x7`. Por eso una función `double f(double a, double b)` no toca `x0` ni `x1`, y una llamada a `printf("%f", x)` con un `double` carga `d0` además de poner el formato en `x0`. En un listado, ver `fmov` o `ldr d0, [sp, ...]` antes de un `bl` indica que se está pasando un flotante.

<details class="checkpoint">
<summary>Checkpoint: ¿Cuál es el límite de tamaño para devolver una estructura en registros en ARM64 y en Windows x64?</summary>

16 bytes en ARM64; 8 bytes en Windows x64.

</details>

## Lo que acabas de aprender

AAPCS64 decide por tamaño: hasta 16 bytes, la estructura viaja en `x0`/`x1` empaquetada; por encima, el llamador reserva memoria y pasa la dirección en `x8`. Como parámetro, las grandes se pasan por referencia a una copia. Los tipos estrechos se extienden con `ldrb`/`ldrsb`/`ldrh`/`ldrsh` según el signo, y en ARM Linux `char` es sin signo.

Con eso se puede leer una función que devuelve o recibe estructuras sin perderse: si aparece un `x8` al principio, es el puntero de retorno; si el primer argumento se usa como dirección, es una estructura grande pasada por valor.

## Ejercicios

1. Devuelve una estructura de 17 bytes y comprueba que ya usa `x8`.
2. Cambia `struct par` a `{int a; int b;}` y mira cómo se empaqueta en un solo registro.
3. Compila con `-O2` y comprueba si `sumar_grande` sigue recibiendo un puntero.

## Para profundizar

- *Procedure Call Standard for the Arm 64-bit Architecture* (AAPCS64), secciones de paso y retorno de tipos compuestos.
- [Registros y ABI](01-registros-y-abi.md) y [Marcos de pila](04-marcos-de-pila.md).
- [ABI Win64](../02-x86-64/05-abi-win64.md) para comparar con Windows.

## Fuentes

- AAPCS64, Arm Ltd.
- Salidas capturadas con GCC 14.2.0 (aarch64-linux-gnu) y QEMU sobre `labs/calc/arm_abi`.
