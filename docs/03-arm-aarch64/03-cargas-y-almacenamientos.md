# ARM64: cargas, almacenamientos y direccionamiento

**Nivel:** básico · **Duración:** 3 h · **Prerrequisitos:** 03/01, 03/02

```text
$ qemu-aarch64 ./arm_mem
suma=100 punto=6 global=7
x=6 idx=30
```

Un array, una estructura y una variable global. En ARM64 ninguna instrucción aritmética toca memoria: todo pasa por `ldr` y `str`, y el modo de direccionamiento va dentro de la propia instrucción. Esta página lee esos modos en el listado: desplazamiento, índice escalado, pre y post-incremento, pares y páginas.

## Qué vas a saber hacer

- Leer `ldr`/`str` con desplazamiento y con índice escalado.
- Explicar `ldp`/`stp` y cómo se accede a una estructura.
- Reconocer `adrp` + `add`/`ldr` para direcciones de página.
- Distinguir pre-indexado de post-indexado.
- Comparar con `[rip+...]` y `[rax+rcx*4]` de x86-64.

## El artefacto

`labs/calc/arm_mem.c` recorre un array, lee una estructura de tres campos, modifica un campo y lee una global.

```bash
cd labs/calc
aarch64-linux-gnu-gcc -O0 -g -Wall arm_mem.c -o arm_mem -static
qemu-aarch64 ./arm_mem
aarch64-linux-gnu-gcc -O2 -g -Wall arm_mem.c -o arm_mem_o2 -static
```

Salida:

```text
suma=100 punto=6 global=7
x=6 idx=30
```

El fuente está en [assets/codigo/arm_mem.c](../assets/codigo/arm_mem.c).

## Paso 1 — `ldr` y `str` con desplazamiento

```bash
aarch64-linux-gnu-objdump -d arm_mem_o2 | sed -n '/<mover_punto>:/,/ret/p'
```

**Antes de ejecutarlo.** `mover_punto(p, dx)` hace `p->x += dx`. ¿Cuántas instrucciones esperas?

**Qué deberías ver.**

```text
0000000000400840 <mover_punto>:
  400840:	b9400002 	ldr	w2, [x0]
  400844:	0b010042 	add	w2, w2, w1
  400848:	b9000002 	str	w2, [x0]
  40084c:	d65f03c0 	ret
```

Tres: cargar, sumar, guardar. `[x0]` es la dirección de `p`, que es el primer campo de la estructura (`x`). `w2` es un registro temporal. No hay `push` ni `pop`: la función no necesita pila.

El patrón «cargar, operar, guardar» es el noventa por ciento del código que se ve en un listado ARM64 de cualquier función que no llame a otras funciones ni use la pila para guardar sus variables locales en memoria. Si el valor no se modifica, solo hay `ldr`; si no se usa, solo `str`.

El sufijo del `ldr` dice el tamaño y el signo: `ldrb` carga un byte sin signo, `ldrsb` un byte con signo, `ldrh` media palabra, `ldrsh` media con signo, `ldrsw` una palabra con signo extendida a 64. Leer el sufijo equivocado cambia el valor: un `ldrb` de `0xff` da 255 y un `ldrsb` del mismo byte da -1.

<details class="checkpoint">
<summary>Checkpoint: ¿Por qué `mover_punto` no necesita prólogo ni epílogo?</summary>

Porque no llama a nada ni usa la pila: solo usa registros volátiles y vuelve con &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;ret&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;.

</details>

## Paso 2 — Escalar el índice

```bash
aarch64-linux-gnu-objdump -d arm_mem | sed -n '/<sumar_array>:/,/ret/p' | sed -n '8,13p'
```

**Antes de ejecutarlo.** `a[i]` con `int *` avanza 4 bytes por índice. ¿Cómo se multiplica por 4?

**Qué deberías ver.**

```text
  400738:	b98017e0 	ldrsw	x0, [sp, #20]
  40073c:	d37ef400 	lsl	x0, x0, #2
  400740:	f94007e1 	ldr	x1, [sp, #8]
  400744:	8b000020 	add	x0, x1, x0
  400748:	b9400000 	ldr	w0, [x0]
```

`ldrsw` carga un entero de 32 bits con signo y lo extiende a 64 (`x0`). Después `lsl x0, x0, #2` multiplica por 4, `add` suma la base del array y `ldr w0, [x0]` lee el elemento. Con `-O0` el compilador no usa el modo escalado y hace los pasos por separado.

Ese `lsl #2` es la pista de que el array es de `int`. Si fuera de `long`, sería `lsl #3`; de `short`, `lsl #1`; de `char`, no habría desplazamiento. El tamaño del elemento está escrito en la instrucción.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué instrucción aparecería en lugar de `lsl #2` para un array de `long`?</summary>

<code>lsl x0, x0, #3</code>.

</details>

## Paso 3 — Post-indexado: avanzar el puntero

```bash
aarch64-linux-gnu-objdump -d arm_mem_o2 | sed -n '/<sumar_array>:/,/ret/p' | tail -6
```

**Antes de ejecutarlo.** Con `-O2`, el bucle recorre el array con un puntero. ¿Cómo se avanza?

**Qué deberías ver.**

```text
  400800:	b8804441 	ldrsw	x1, [x2], #4
  400804:	8b010000 	add	x0, x0, x1
  400808:	eb03005f 	cmp	x2, x3
  40080c:	54ffffa1 	b.ne	400800 <sumar_array+0x20>
  400810:	d65f03c0 	ret
```

`ldrsw x1, [x2], #4` carga el valor apuntado por `x2` **y** suma 4 a `x2` después. Eso es post-indexado: el desplazamiento se aplica al registro después del acceso. Con pre-indexado sería `[x2, #4]!`, que suma antes de cargar.

El bucle compara el puntero con el final (`x3`, calculado antes con `add x3, x2, w1, uxtw #2`) y salta mientras no sean iguales. Es más eficiente que mantener un índice y multiplicarlo en cada vuelta.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué diferencia hay entre `[x2], #4` y `[x2, #4]!`?</summary>

<code>[x2], #4</code> suma después de cargar; <code>[x2, #4]!</code> suma antes y usa la dirección nueva.

</details>

## Paso 4 — Pares y estructuras

```bash
aarch64-linux-gnu-objdump -d arm_mem_o2 | sed -n '/<leer_punto>:/,/ret/p'
```

**Antes de ejecutarlo.** La estructura tiene `int x`, `int y` y `long z`. ¿Cómo se leen los tres campos?

**Qué deberías ver.**

```text
0000000000400820 <leer_punto>:
  400820:	29400c01 	ldp	w1, w3, [x0]
  400824:	f9400402 	ldr	x2, [x0, #8]
  400828:	0b030020 	add	w0, w1, w3
  40082c:	8b20c040 	add	x0, x2, w0, sxtw
  400830:	d65f03c0 	ret
```

`ldp w1, w3, [x0]` carga **dos** registros de 32 bits en una instrucción: `x` y `y`, que están contiguos en los offsets 0 y 4. `ldr x2, [x0, #8]` carga `z`, que está en el offset 8.

No hay hueco entre `y` y `z` porque los dos `int` ocupan 8 bytes y `long` está alineado a 8. Si la estructura fuera `char c; long z;`, habría 7 bytes de relleno y `z` estaría en el offset 8 igualmente; si fuera `int x; char c; long z;`, `z` estaría en el offset 16. El compilador coloca los campos en el orden declarado y añade relleno para alinear.

`ldp` y `stp` son la forma habitual de guardar y restaurar registros en los prólogos (`stp x29, x30, [sp, #-64]!`) y de copiar estructuras de dos en dos.

`ldp` y `stp` exigen que la dirección esté alineada al tamaño de los registros: para dos `x` (8 bytes cada uno), a 8; para dos `w`, a 4. Si no lo está, la instrucción falla con una excepción de alineación. Y para bloques de 16 bytes el compilador usa los registros SIMD `q0`–`q31` con `ldr q0, [x0]`, que es lo que se ve al copiar estructuras grandes o al guardar el estado de un `setjmp`.

<details class="checkpoint">
<summary>Checkpoint: ¿En qué offset estaría `z` en una estructura `int x; char c; long z;`?</summary>

En el offset 16: 4 de &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;x&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;, 1 de &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;c&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;, 3 de relleno y 8 de &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;z&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;.

</details>

## Paso 5 — Páginas: `adrp` y `add`

```bash
aarch64-linux-gnu-objdump -d arm_mem_o2 | sed -n '/<leer_global>:/,/ret/p'
```

**Antes de ejecutarlo.** `global` está en `.data`, a unos kilobytes del código. ¿Cómo se forma su dirección?

**Qué deberías ver.**

```text
0000000000400850 <leer_global>:
  400850:	90000500 	adrp	x0, 4a0000 <.got.plt+0x18>
  400854:	b9404000 	ldr	w0, [x0, #64]
  400858:	d65f03c0 	ret
```

`adrp` carga la dirección de la **página** (4 kB) que contiene el símbolo, y `ldr` suma el desplazamiento dentro de la página (`#64`). La dirección final es `0x4a0000 + 64 = 0x4a0040`. Dos instrucciones, y la primera solo necesita un desplazamiento de 21 bits con signo: por eso se puede alcanzar cualquier dirección dentro de ±4 GB con `adrp` + `add`/`ldr`.

Ese par es el equivalente a `lea rax, [rip+0x2fd5]` en x86-64, pero con una diferencia: `adrp` es relativo a la página del `pc`, no al `pc` exacto, así que el desplazamiento dentro de la página va aparte. En un binario PIE, `adrp` sigue funcionando porque el cargador ajusta la base.

Existe también la carga literal, `ldr x0, =valor` o `ldr x0, etiqueta`, que lee un valor de 8 bytes guardado en el propio código a continuación de la instrucción. El compilador la usa para constantes de 64 bits que no caben en un inmediato, y en un listado aparece como un `ldr` con una dirección cercana al `pc` en lugar de un registro base.

<details class="checkpoint">
<summary>Checkpoint: ¿Por qué `adrp` no puede sumar el desplazamiento completo en una sola instrucción?</summary>

Porque el desplazamiento de &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;adrp&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt; es de 21 bits con signo y se aplica a la página, no al byte.

</details>

## Paso 6 — Comparar con x86-64

```bash
aarch64-linux-gnu-objdump -d arm_mem_o2 | sed -n '/<leer_indice>:/,/ret/p'
objdump -d -M intel ./insn | grep -m1 "rax\*4"
```

**Antes de ejecutarlo.** `a[i]` en x86-64 se ve como `[rax+rcx*4]`. ¿Qué forma tiene en ARM64?

**Qué deberías ver.**

```text
0000000000400850 <leer_indice>:
  400850:	b861d800 	ldr	w0, [x0, w1, sxtw #2]
  400854:	d65f03c0 	ret
```

```text
  401150:	8b 04 85 60 40 40 00 	mov    eax,DWORD PTR [rax*4+0x404060]
```

La misma idea con otra sintaxis: `[x0, w1, sxtw #2]` es «base `x0` + índice `w1` con signo, escalado por 4». El `sxtw` indica que el índice es de 32 bits con signo y se extiende a 64 antes de sumar; sin él, se usaría el registro completo.

Diferencias que importan al leer: x86-64 permite escalas 1, 2, 4 y 8 en el modo de direccionamiento; ARM64 también, pero el desplazamiento inmediato de `ldr`/`str` está limitado (hasta 4095 bytes para 64 bits, 16380 para 32) y para distancias mayores hay que calcular la dirección con `add` o usar `adrp`. Y x86-64 tiene `[rip+...]` para datos cercanos; ARM64 usa `adrp` + desplazamiento.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué significa `sxtw #2` en `[x0, w1, sxtw #2]`?</summary>

Que &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;w1&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt; es un índice de 32 bits con signo, extendido a 64 y multiplicado por 4.

</details>

## Lo que acabas de aprender

En ARM64 solo `ldr`/`str` (y sus variantes) tocan memoria, y el modo de direccionamiento va en la instrucción: desplazamiento, índice escalado, pre-indexado, post-indexado y pares `ldp`/`stp`. Las estructuras se leen por offsets fijos y las globales con `adrp` + desplazamiento.

Con eso se puede reconstruir el acceso a datos de cualquier función, que es la mitad del trabajo al leer un binario desconocido: qué campo de qué estructura se toca, cuánto avanza un puntero en cada vuelta y si el índice está escalado por el tamaño del elemento.

## Ejercicios

1. Compila `arm_mem.c` con `-O2` y localiza todos los `ldp`/`stp`; explica cada uno.
2. Cambia el array a `long a[4]` y comprueba que el `lsl` pasa a `#3`.
3. Escribe una función que copie una estructura de 16 bytes y mira si usa `ldp`/`stp` o `ldr q`.

## Para profundizar

- *Arm Architecture Reference Manual*, instrucciones `LDR`, `STR`, `LDP`, `STP`, `ADRP`.
- [Registros y ABI](01-registros-y-abi.md) y [Instrucciones y flags](02-instrucciones.md).
- Módulo 02 para los modos de direccionamiento de x86-64.

## Fuentes

- Arm Architecture Reference Manual (ARMv8-A), secciones de carga/almacenamiento y `ADRP`.
- Salidas capturadas con GCC 14.2.0 (aarch64-linux-gnu) y QEMU sobre `labs/calc/arm_mem`.
