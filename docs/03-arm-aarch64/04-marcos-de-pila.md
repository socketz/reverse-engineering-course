# ARM64: marcos de pila, prólogos y canario

**Nivel:** intermedio · **Duración:** 3 h · **Prerrequisitos:** 03/01, 03/03, 01/03

```text
$ qemu-aarch64 ./arm_frame
suma=14 fact=120
buf=hola
$ qemu-aarch64 ./arm_frame $(python3 -c "print('A'*40)")
qemu: uncaught target signal 11 (Segmentation fault) - core dumped
$ qemu-aarch64 ./arm_frame_canary $(python3 -c "print('A'*40)")
*** stack smashing detected ***: terminated
qemu: uncaught target signal 6 (Aborted) - core dumped
```

Cuarenta bytes en un búfer de dieciséis. Sin canario, el proceso muere con un fallo de segmento; con canario, aborta antes y lo dice. Esta página lee el marco de pila ARM64 en el listado, lo mira en `gdb-multiarch` y reproduce el desbordamiento con las dos variantes.

## Qué vas a saber hacer

- Leer un prólogo y un epílogo ARM64.
- Recorrer la cadena de marcos con `x29` y `x30` en `gdb-multiarch`.
- Localizar variables locales por su offset respecto a `sp`.
- Explicar por qué se guarda `x30` cuando hay llamadas.
- Ver el canario en el listado y entender su comprobación.

## El artefacto

`labs/calc/arm_frame.c` tiene una función con variable local, una recursiva y una vulnerable con `strcpy`.

```bash
cd labs/calc
aarch64-linux-gnu-gcc -O0 -g -Wall arm_frame.c -o arm_frame -static
aarch64-linux-gnu-gcc -O0 -g -fstack-protector-all -Wall arm_frame.c -o arm_frame_canary -static
qemu-aarch64 ./arm_frame
```

Salida:

```text
suma=14 fact=120
buf=hola
```

El fuente está en [assets/codigo/arm_frame.c](../assets/codigo/arm_frame.c).

## Paso 1 — Prólogo y epílogo

```bash
aarch64-linux-gnu-objdump -d arm_frame | sed -n '/<vulnerable>:/,/ret/p'
```

**Antes de ejecutarlo.** `vulnerable` tiene un búfer local y llama a `strcpy`. ¿Qué guarda en la pila?

**Qué deberías ver.**

```text
000000000040078c <vulnerable>:
  40078c:	a9bd7bfd 	stp	x29, x30, [sp, #-48]!
  400790:	910003fd 	mov	x29, sp
  400794:	f9000fe0 	str	x0, [sp, #24]
  400798:	910083e0 	add	x0, sp, #0x20
  40079c:	f9400fe1 	ldr	x1, [sp, #24]
  4007a0:	94003ab8 	bl	40f280 <strcpy>
  4007a4:	910083e0 	add	x0, sp, #0x20
  4007a8:	aa0003e1 	mov	x1, x0
  4007ac:	900002c0 	adrp	x0, 458000
  4007b0:	91252000 	add	x0, x0, #0x948
  4007b4:	94000403 	bl	4017c0 <_IO_printf>
  4007b8:	d503201f 	nop
  4007bc:	a8c37bfd 	ldp	x29, x30, [sp], #48
  4007c0:	d65f03c0 	ret
```

El prólogo son dos instrucciones: `stp x29, x30, [sp, #-48]!` guarda el marco anterior y la dirección de retorno y resta 48 a `sp` (pre-indexado con escritura); `mov x29, sp` fija el marco nuevo. El epílogo es la inversa: `ldp x29, x30, [sp], #48` restaura los dos registros y suma 48 (post-indexado), y `ret` salta a `x30`.

El marco mide 48 bytes: 16 para `x29`/`x30`, 8 para el argumento `s` guardado en `[sp, #24]`, y 16 para el búfer en `[sp, #0x20]`. El búfer está en la parte **alta** del marco, por encima de los registros guardados: un desbordamiento hacia arriba no los toca directamente, sino que sale del marco hacia el de quien llamó.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué dos registros guarda el prólogo y en qué orden?</summary>

<code>x29</code> y <code>x30</code>, en ese orden, con <code>stp</code>.

</details>

## Paso 2 — El marco en el depurador

```bash
qemu-aarch64 -g 12345 ./arm_frame &
gdb-multiarch -q ./arm_frame
(gdb) set architecture aarch64
(gdb) target remote :12345
(gdb) b factorial
(gdb) c
(gdb) info registers x29 x30 sp
(gdb) x/4gx $sp
(gdb) bt
```

**Antes de ejecutarlo.** `factorial` acaba de entrar y su prólogo ya se ejecutó. ¿Qué hay en `[sp]` y en `[sp+8]`?

**Qué deberías ver.**

```text
x29            0x7e52ebc10670      138894607713904
x30            0x4007f0            4196336
sp             0x7e52ebc10670      0x7e52ebc10670
0x7e52ebc10670:	0x00007e52ebc10690	0x00000000004007f0
0x7e52ebc10680:	0x00000000004a7740	0x00000005004a6000
#0  factorial (n=5) at arm_frame.c:10
#1  0x00000000004007f0 in main (argc=1, argv=0x7e52ebc10878) at arm_frame.c:20
```

`x29` y `sp` coinciden porque el prólogo hizo `mov x29, sp`. En `[sp]` está el `x29` anterior (`0x7e52ebc10690`, que es el marco de `main`) y en `[sp+8]` el `x30` guardado (`0x4007f0`, la vuelta a `main`). `bt` reconstruye la pila siguiendo esa cadena: cada marco guarda el puntero al anterior.

Para conectar con QEMU hace falta `set architecture aarch64` antes de `target remote`; si no, `gdb-multiarch` interpreta los registros como x86 y todo sale mal. Y el proceso se queda parado esperando al depurador hasta que se hace `c`.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué contiene `[sp]` en el primer marco de una función que acaba de entrar?</summary>

El &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;x29&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt; del llamador, que es el puntero al marco anterior.

</details>

## Paso 3 — Variables locales

```bash
aarch64-linux-gnu-objdump -d arm_frame | sed -n '/<suma_local>:/,/ret/p'
```

**Antes de ejecutarlo.** `suma_local` tiene una variable `local`. ¿Dónde vive?

**Qué deberías ver.**

```text
0000000000400720 <suma_local>:
  400720:	d10083ff 	sub	sp, sp, #0x20
  400724:	b9000fe0 	str	w0, [sp, #12]
  400728:	b9000be1 	str	w1, [sp, #8]
  40072c:	b9400fe1 	ldr	w1, [sp, #12]
  400730:	b9400be0 	ldr	w0, [sp, #8]
  400734:	0b000020 	add	w0, w1, w0
  400738:	b9001fe0 	str	w0, [sp, #28]
  40073c:	b9401fe0 	ldr	w0, [sp, #28]
  400740:	531f7800 	lsl	w0, w0, #1
  400744:	910083ff 	add	sp, sp, #0x20
  400748:	d65f03c0 	ret
```

`sub sp, sp, #0x20` reserva 32 bytes. Los argumentos se guardan en `[sp, #12]` y `[sp, #8]`, y `local` en `[sp, #28]`. Con `-O0` todo va a la pila y se recarga en cada uso; con `-O2` esos accesos desaparecen y los valores viven en registros.

Fíjese en que la función no guarda `x29` ni `x30`: no llama a nadie, así que no necesita retorno guardado, y no usa el marco. El compilador solo abre marco cuando hace falta.

<details class="checkpoint">
<summary>Checkpoint: ¿Por qué `suma_local` no guarda `x30`?</summary>

Porque no llama a ninguna función: no hay &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;bl&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt; que sobrescriba &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;x30&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;.

</details>

## Paso 4 — Llamadas anidadas y recursión

```bash
aarch64-linux-gnu-objdump -d arm_frame | sed -n '/<factorial>:/,/ret/p' | head -12
```

**Antes de ejecutarlo.** `factorial` se llama a sí misma. ¿Qué pasa con `x30` en cada llamada?

**Qué deberías ver.**

```text
000000000040074c <factorial>:
  40074c:	a9be7bfd 	stp	x29, x30, [sp, #-32]!
  400750:	910003fd 	mov	x29, sp
  400754:	b9001fe0 	str	w0, [sp, #28]
  400758:	b9401fe0 	ldr	w0, [sp, #28]
  40075c:	7100041f 	cmp	w0, #0x1
  400760:	5400006c 	b.gt	40076c <factorial+0x20>
  400764:	52800020 	mov	w0, #0x1
  400768:	14000007 	b	400784 <factorial+0x38>
  40076c:	b9401fe0 	ldr	w0, [sp, #28]
  400770:	51000400 	sub	w0, w0, #0x1
  400774:	97fffff6 	bl	40074c <factorial>
```

Cada llamada guarda su propio `x29`/`x30` en su marco y hace `bl factorial`, que sobrescribe `x30` con la vuelta a la línea siguiente. Al volver, cada marco restaura su `x30` y puede retornar a su llamador. Sin ese `stp`, la primera llamada recursiva perdería la dirección de vuelta de la anterior.

Ese es el mismo mecanismo que en x86-64 con `push rbp`/`push rip`, pero aquí el retorno no se empuja: se copia en `x30` y se salva explícitamente si va a haber más llamadas.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué pasaría si `factorial` no guardara `x30` antes de su `bl`?</summary>

La segunda llamada sobrescribiría &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;x30&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt; y al volver saltaría a la dirección de la primera, en un bucle o en un sitio incorrecto.

</details>

## Paso 5 — El canario en ARM64

```bash
aarch64-linux-gnu-objdump -d arm_frame_canary | sed -n '/<vulnerable>:/,/ret/p' | head -12
aarch64-linux-gnu-objdump -d arm_frame_canary | sed -n '/<vulnerable>:/,/ret/p' | tail -8
```

**Antes de ejecutarlo.** Con `-fstack-protector-all`, el compilador coloca un valor entre el búfer y los registros guardados. ¿Cómo se lee y se comprueba?

**Qué deberías ver.**

```text
0000000000400818 <vulnerable>:
  400818:	d10103ff 	sub	sp, sp, #0x40
  40081c:	a9037bfd 	stp	x29, x30, [sp, #48]
  400820:	9100c3fd 	add	x29, sp, #0x30
  400824:	f90007e0 	str	x0, [sp, #8]
  400828:	f00004e0 	adrp	x0, 49f000
  40082c:	f9462c00 	ldr	x0, [x0, #3160]
  400830:	f9400001 	ldr	x1, [x0]
  400834:	f90017e1 	str	x1, [sp, #40]
```

```text
  400870:	eb010042 	subs	x2, x2, x1
  400874:	d2800001 	mov	x1, #0x0
  400878:	54000040 	b.eq	400880 <vulnerable+0x68>
  40087c:	94004979 	bl	412e60 <__stack_chk_fail>
```

El canario se lee de una variable global (`adrp` + `ldr` + `ldr`) y se guarda en `[sp, #40]`, entre el búfer (`[sp, #0x18]`) y los registros guardados (`[sp, #48]`). Al salir se compara el valor guardado con el original con `subs` y, si no coincide, se llama a `__stack_chk_fail`. En ARM64 el canario no está en `fs:0x28` como en x86-64 Linux: está en una variable que el cargador inicializa, y por eso el acceso es `adrp` + dos `ldr`.

<details class="checkpoint">
<summary>Checkpoint: ¿Dónde se guarda el canario en ARM64 Linux y cómo se comprueba?</summary>

En una variable global inicializada por el cargador; se compara con &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;subs&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt; y se llama a &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;__stack_chk_fail&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt; si difiere.

</details>

## Paso 6 — El desbordamiento

```bash
qemu-aarch64 ./arm_frame $(python3 -c "print('A'*40)")
qemu-aarch64 ./arm_frame_canary $(python3 -c "print('A'*40)")
```

**Antes de ejecutarlo.** El búfer mide 16 bytes y se escriben 40. ¿Qué se sobrescribe en cada binario?

**Qué deberías ver.**

```text
qemu: uncaught target signal 11 (Segmentation fault) - core dumped
*** stack smashing detected ***: terminated
qemu: uncaught target signal 6 (Aborted) - core dumped
```

Sin canario, los 40 bytes salen del búfer y alcanzan el marco de `main`: se corrompen `x29` y `x30` guardados, y al volver `ret` salta a `0x4141414141414141`, que no es una dirección válida. Con canario, la escritura pisa el canario antes y la comprobación del epílogo aborta con `SIGABRT` (6) tras imprimir el aviso.

El aviso sale por `stderr` y el proceso muere antes de volver: el atacante no llega a controlar `x30`. Eso no lo hace invulnerable: si conoce el canario por una fuga, puede escribirlo correctamente y saltarse la comprobación.

<details class="checkpoint">
<summary>Checkpoint: ¿Por qué el binario con canario muere con `SIGABRT` y no con `SIGSEGV`?</summary>

Porque el canario se comprueba antes de &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;ret&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt; y &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;__stack_chk_fail&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt; llama a &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;abort&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;, que envía &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;SIGABRT&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;.

</details>

## Lo que acabas de aprender

El marco ARM64 se construye con `stp x29, x30, [sp, #-N]!` y `mov x29, sp`, y se deshace con `ldp x29, x30, [sp], #N` y `ret`. Las variables locales van en offsets de `sp`, el retorno en `x30` y la cadena de marcos en `x29`. El canario se coloca entre el búfer y los registros guardados y se comprueba con `subs` antes de volver.

Eso permite leer cualquier función ARM64: el tamaño del marco, qué registros guarda, dónde están sus variables locales y si tiene canario o no. Y reproducir el desbordamiento con `qemu-aarch64` sin tener hardware ARM delante, que es justo lo que hace viable este laboratorio completo.

## Ejercicios

1. Compila `arm_frame.c` con `-O2` y compara el prólogo de `vulnerable`.
2. Ejecuta `arm_frame` con 24 bytes de entrada y explica por qué no falla.
3. Cambia el tamaño del búfer a 32 y comprueba en qué offset queda el canario.

## Para profundizar

- *Arm Architecture Reference Manual*, instrucciones `STP`, `LDP`, `BL`, `RET`.
- [Marcos de pila en x86-64](../02-x86-64/06-marcos-de-pila.md) para comparar.
- [Protecciones](../04-sistemas-operativos/08-protecciones.md) para el canario en general.

## Fuentes

- AAPCS64, Arm Ltd.; Arm Architecture Reference Manual (ARMv8-A).
- Salidas capturadas con GCC 14.2.0 (aarch64-linux-gnu), QEMU y GDB 16.3 (`gdb-multiarch`) sobre `labs/calc/arm_frame`.
