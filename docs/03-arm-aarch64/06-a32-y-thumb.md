# ARM32, Thumb y la era anterior a AArch64

**Nivel:** intermedio · **Duración:** 3 h · **Prerrequisitos:** 03/01, 03/02

```text
$ qemu-arm ./arm32
suma=5 max=3 lee=7 fact=120
$ qemu-arm ./arm32_thumb
suma=5 max=3 lee=7 fact=120
```

Dos binarios, mismo resultado, mismo `file`: `ELF 32-bit LSB executable, ARM, EABI5`. Pero uno usa instrucciones ARM de 4 bytes y el otro Thumb de 2 y 4. Esta página compara los listados, explica la ejecución condicional de ARM32 y por qué el Thumb de hoy ya no es el de los móviles de 2005.

## Qué vas a saber hacer

- Distinguir ARM y Thumb en un listado.
- Leer instrucciones condicionales de ARM32 (`movge`, `movlt`).
- Reconocer el prólogo `push {fp, lr}` y el retorno `bx lr`.
- Explicar los `it` blocks de Thumb-2.
- Saber qué cambia entre A32/T32 y A64.

## Los artefactos

`labs/calc/arm32.c` es el mismo para las dos variantes.

```bash
cd labs/calc
arm-linux-gnueabihf-gcc -O0 -g -Wall -marm arm32.c -o arm32 -static
arm-linux-gnueabihf-gcc -O0 -g -Wall -mthumb arm32.c -o arm32_thumb -static
qemu-arm ./arm32
qemu-arm ./arm32_thumb
```

Salida:

```text
suma=5 max=3 lee=7 fact=120
suma=5 max=3 lee=7 fact=120
```

El fuente está en [assets/codigo/arm32.c](../assets/codigo/arm32.c).

## Paso 1 — Mismo fuente, dos juegos de instrucciones

```bash
file arm32 arm32_thumb
readelf -A arm32 | grep -E "Tag_CPU_arch|Tag_THUMB|Tag_ARM"
```

**Antes de ejecutarlo.** Si el resultado es igual, ¿cómo se distingue un binario ARM de uno Thumb?

**Qué deberías ver.**

```text
arm32:       ELF 32-bit LSB executable, ARM, EABI5 version 1 (GNU/Linux), statically linked
arm32_thumb: ELF 32-bit LSB executable, ARM, EABI5 version 1 (GNU/Linux), statically linked
  Tag_CPU_arch: v7
  Tag_ARM_ISA_use: Yes
  Tag_THUMB_ISA_use: Thumb-2
```

No se distingue por la cabecera: las dos variantes declaran soporte para ARM y Thumb-2, porque el procesador puede mezclarlas y el binario en la práctica lo hace (las rutinas de libc pueden estar en cualquiera de los dos modos). La ISA es una propiedad **por dirección**, no por fichero.

El bit menos significativo de la dirección de una función indica el modo al que se salta: 1 es Thumb, 0 es ARM. `bx lr` y `blx` usan ese bit. Por eso un listado de un binario real puede tener funciones ARM y Thumb mezcladas sin ninguna marca visible más que la forma de las instrucciones.

El desensamblador no adivina: los compiladores emiten **mapping symbols** (`$a`, `$t`, `$d`) que marcan dónde empieza cada región de código ARM, Thumb o datos. En binarios con símbolos se ven en `nm`; en un binario sin ellos, el desensamblador interpreta todo como ARM por defecto y produce basura en las zonas Thumb. Por eso hay que forzar el modo: `objdump -M force-thumb` o `radare2 -a arm -b 16`.

<details class="checkpoint">
<summary>Checkpoint: ¿Cómo sabe el procesador si la dirección a la que salta es ARM o Thumb?</summary>

Por el bit 0 de la dirección: 0 es ARM, 1 es Thumb.

</details>

## Paso 2 — Ejecución condicional

```bash
arm-linux-gnueabihf-objdump -d arm32 | sed -n '/<maximo>:/,/bx.*lr/p' | sed -n '9,13p'
```

**Antes de ejecutarlo.** `maximo(a,b)` es un ternario. En A64 se veía un `csel`. ¿Cómo se ve en ARM32?

**Qué deberías ver.**

```text
   103a4:\te1520003 \tcmp\tr2, r3
   103a8:\ta1a03002 \tmovge\tr3, r2
   103ac:\tb1a03003 \tmovlt\tr3, r3
   103b0:\te1a00003 \tmov\tr0, r3
```

Dos `mov`, uno con la condición `ge` y otro con `lt`. En ARM32 **casi cualquier instrucción** puede llevar una condición en los bits 31–28: `movge` solo se ejecuta si el resultado del `cmp` es mayor o igual, y `movlt` solo si es menor. Las dos se decodifican siempre; una se ejecuta y la otra se convierte en un `nop` lógico.

Esa era la gran ventaja de ARM en su época: un `if` corto no necesitaba ramificación ni predicción. Se ofrecía entre 1 y 4 instrucciones sin saltos. En A64 la ejecución condicional general desapareció: solo queda en `csel`, `cneg`, `csinc` y en los saltos `b.cond`.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué instrucción ARM32 se ejecuta si la condición del sufijo es falsa?</summary>

Se convierte en una instrucción que no hace nada (el procesador la ejecuta como no-op).

</details>

## Paso 3 — Prólogo y retorno: `push {fp, lr}` y `bx lr`

```bash
arm-linux-gnueabihf-objdump -d arm32 | sed -n '/<factorial>:/,/ble/p'
```

**Antes de ejecutarlo.** `factorial` se llama a sí misma. ¿Qué guarda en la pila?

**Qué deberías ver.**

```text
000103f8 <factorial>:
   103f8:\te92d4800 \tpush\t{fp, lr}
   103fc:\te28db004 \tadd\tfp, sp, #4
   10400:\te24dd008 \tsub\tsp, sp, #8
   10404:\te50b0008 \tstr\tr0, [fp, #-8]
   10408:\te51b3008 \tldr\tr3, [fp, #-8]
   1040c:\te3530001 \tcmp\tr3, #1
   10410:\tda000007 \tble\t10434 <factorial+0x3c>
```

`push {fp, lr}` guarda el marco anterior y el link register, que en ARM32 es `r14`/`lr` (y en A64 será `x30`). El retorno es `bx lr`: salta a la dirección de `lr` y, de paso, cambia de modo si el bit 0 lo pide. En A64 `bl`/`ret` hacen lo mismo con `x30`, pero ya no hay interworking: todo es A64.

Fíjese en la diferencia con `pop {fp}` de `suma`: una función que no llama a nadie no necesita guardar `lr`. El compilador lo decide por función.

La convención de llamada de 32 bits (AAPCS32) es la de AArch64 recortada: los cuatro primeros argumentos enteros van en `r0`–`r3`, el resto en la pila; el resultado vuelve en `r0`; `r0`–`r3` y `r12` son volátiles; `r4`–`r11` deben preservarse. La pila debe estar alineada a 8 bytes en los puntos de llamada. Si se compara con SysV x86-64, es la misma idea con menos registros y sin los `rdi`/`rsi` de cuatro letras.

<details class="checkpoint">
<summary>Checkpoint: ¿Por qué `factorial` guarda `lr` y `suma` no?</summary>

Porque llama a &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;factorial&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt; con &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;bl&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;, que sobrescribe &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;lr&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;; &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;suma&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt; no llama a nadie.

</details>

## Paso 4 — Modo escalado de direccionamiento

```bash
arm-linux-gnueabihf-gcc -O2 -g -Wall -marm arm32.c -o arm32_o2 -static
arm-linux-gnueabihf-objdump -d arm32_o2 | sed -n '/<lee>:/,/bx.*lr/p'
```

**Antes de ejecutarlo.** Con `-O0` se veían `lsl`, `add` y `ldr` por separado. Con `-O2`, ¿hacen falta?

**Qué deberías ver.**

```text
000103f0 <lee>:
   103f0:\te7900101 \tldr\tr0, [r0, r1, lsl #2]
   103f4:\te12fff1e \tbx\tlr
```

Una sola instrucción: `ldr` con base `r0`, índice `r1` y desplazamiento `lsl #2`. ARM32 tiene ese modo escalado desde siempre; A64 también lo tiene (`ldr w0, [x0, w1, sxtw #2]`), así que en eso no cambia nada.

Lo que sí cambia es el número de registros y el tamaño: ARM32 tiene 16 registros (`r0`–`r15`) y todas las instrucciones ARM miden 4 bytes alineadas a 4. Con Thumb, la mayoría miden 2.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué instrucción de ARM32 hace el mismo trabajo que `ldr w0, [x0, w1, sxtw #2]`?</summary>

<code>ldr r0, [r0, r1, lsl #2]</code>.

</details>

## Paso 5 — Thumb y los `it` blocks

```bash
arm-linux-gnueabihf-objdump -d arm32_thumb | sed -n '/<maximo>:/,/bx.*lr/p' | sed -n '8,14p'
```

**Antes de ejecutarlo.** Thumb no tiene sufijos condicionales en 16 bits. ¿Cómo se escribe un `if` corto?

**Qué deberías ver.**

```text
   10382:\t4293      \tcmp\tr3, r2
   10384:\tbfb8      \tit\tlt
   10386:\t4613      \tmovlt\tr3, r2
   10388:\t4618      \tmov\tr0, r3
   1038a:\t370c      \tadds\tr7, #12
   1038c:\t46bd      \tmov\tsp, r7
```

`it lt` es la instrucción de Thumb-2 que hace que la siguiente (hasta cuatro) se ejecute condicionalmente. `movlt` conserva el sufijo por claridad, pero la condición la da el `it`. Sin `it`, `movlt` no existiría en Thumb de 16 bits.

También se ve la mezcla de tamaños: `cmp r3, r2` es `4293` (16 bits), y en el epílogo `ldr.w r7, [sp], #4` es `f85d 7b04` (32 bits). El `.w` indica instrucción ancha: Thumb-2 puede usar 32 bits cuando una operación no cabe en 16, y el procesador las decodifica sin problema.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué significa el sufijo `.w` en `ldr.w`?</summary>

Que la instrucción es de 32 bits (Thumb-2), no de 16.

</details>

## Paso 6 — Qué cambió con AArch64

```bash
arm-linux-gnueabihf-objdump -d arm32_o2 | sed -n '/<maximo>:/,/bx.*lr/p'
```

**Antes de ejecutarlo.** Comparado con `03/02`, donde `maximo` era `cmp` + `csel` + `ret`, ¿qué se ha ganado y qué se ha perdido?

**Qué deberías ver.**

```text
000103e4 <maximo>:
   103e4:\te1510000 \tcmp\tr1, r0
   103e8:\ta1a00001 \tmovge\tr0, r1
   103ec:\te12fff1e \tbx\tlr
```

A64 ganó registros (31 en vez de 16), dirección de 64 bits, instrucciones más regulares y un conjunto de selección condicional sin sufijos (`csel`). Perdió la ejecución condicional general y el tamaño fijo de 16 bits de Thumb: en A64 todo mide 4 bytes.

Para el análisis práctico: si un binario es A64 (como los de `03/01` a `03/05`), no se verán sufijos `eq`/`ne`/`lt` en instrucciones que no sean saltos ni `csel`. Si se ven `movge` o `push {r4, lr}`, es ARM32 o Thumb. Y si se ven `it` o instrucciones de 2 bytes en el volcado, es Thumb.

En Android esa convivencia se ve en la práctica: los APK con librerías nativas llevan carpetas `lib/armeabi-v7a` (ARM32 y Thumb) y `lib/arm64-v8a` (A64). Un mismo `.so` puede estar en las dos, y el analista tiene que mirar cuál ejecuta el dispositivo antes de decir qué código corre.

<details class="checkpoint">
<summary>Checkpoint: ¿Cómo se reconoce un listado A64 frente a uno ARM32 de un vistazo?</summary>

Por los nombres: &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;movge&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;/&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;push {r4, lr}&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;/&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;bx lr&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt; son 32 bits ARM; &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;ret&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;, &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;x0&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt; y &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;csel&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt; son A64.

</details>

## Lo que acabas de aprender

ARM32 usa 16 registros, instrucciones de 4 bytes y condiciones en casi todas las instrucciones; el retorno es `bx lr` y el prólogo típico `push {fp, lr}`. Thumb es el mismo procesador decodificando instrucciones de 2 bytes y algunas de 4 (Thumb-2), con `it` para los condicionales. A64 rompe con los dos: 31 registros, todo 4 bytes, sin sufijos condicionales y con `ret`.

Saber distinguirlos importa porque un binario de Android antiguo o un `.so` de un móvil pueden ser de cualquiera de las dos variantes, y las herramientas de análisis muestran los tres a la vez en el mismo volcado de texto largo y legible.

## Ejercicios

1. Compila `arm32.c` con `-mthumb -O2` y busca `it` blocks; cuenta cuántos aparecen.
2. Desensambla `arm32` con `-d` y busca todos los `push`; anota los registros que guarda cada uno.
3. Compara el tamaño de `arm32` y `arm32_thumb` con `ls -l`; explica la diferencia.

## Para profundizar

- *Arm Architecture Reference Manual*, perfiles ARMv7-A y ARMv8-A.
- `qemu-arm -strace` para ver las syscalls de 32 bits.
- [Instrucciones y flags](02-instrucciones.md) para comparar con A64.

## Fuentes

- Arm Architecture Reference Manual (ARMv7-A), instrucciones condicionales y Thumb-2.
- Salidas capturadas con GCC 14.2.0 (arm-linux-gnueabihf) y QEMU sobre `labs/calc/arm32`.
