# ARM64: registros, argumentos y convención de llamada

**Nivel:** básico · **Duración:** 3 h · **Prerrequisitos:** 02/04, 04/01

```text
$ qemu-aarch64 ./calc_arm 5
8 -2
$ file calc_arm
calc_arm: ELF 64-bit LSB executable, ARM aarch64, version 1 (GNU/Linux), statically linked
```

El mismo `calc.c` compilado para ARM64 da el mismo resultado, pero el binario no se ejecuta directamente en un x86-64: hace falta un emulador que traduzca cada instrucción ARM64 al conjunto de instrucciones del procesador anfitrión. Esta página monta ese entorno, lee el listado ARM64 y explica dónde van los argumentos, dónde vuelve el resultado y qué registros debe preservar una función.

## Qué vas a saber hacer

- Ejecutar un binario ARM64 en una máquina x86-64 con `qemu-aarch64`.
- Nombrar los registros de ARM64 y su relación con los de 32 bits.
- Localizar los ocho primeros argumentos y el noveno en el listado.
- Explicar `bl`, `ret`, `x29` y `x30`.
- Comparar la convención ARM64 con SysV y Win64.

## Los artefactos

`labs/calc/calc.c` se compila con el compilador cruzado; `labs/calc/arm_args.c` tiene dos funciones de seis y nueve argumentos para ver dónde se pasan.

```bash
cd labs/calc
aarch64-linux-gnu-gcc -O0 -g -no-pie calc.c -o calc_arm -static
qemu-aarch64 ./calc_arm 5
aarch64-linux-gnu-gcc -O0 -g -Wall arm_args.c -o arm_args -static
qemu-aarch64 ./arm_args
```

Salida:

```text
8 -2
sum6=21
sum9=45
```

Los fuentes están en [assets/codigo/calc.c](../assets/codigo/calc.c) y [assets/codigo/arm_args.c](../assets/codigo/arm_args.c).

## Paso 1 — Ejecutar ARM64 sin ARM64

```bash
qemu-aarch64 ./calc_arm 5
file calc_arm
```

**Antes de ejecutarlo.** El binario es ARM64 y la máquina es x86-64. ¿Qué hace falta para ejecutarlo?

**Qué deberías ver.**

```text
8 -2
calc_arm: ELF 64-bit LSB executable, ARM aarch64, version 1 (GNU/Linux), statically linked
```

`qemu-aarch64` interpreta cada instrucción ARM64 y traduce las llamadas al sistema a las del host. Funciona porque el binario es **estático**: no necesita cargador ni libc del sistema ARM.

Si se compila dinámico, hace falta decirle dónde está la libc cruzada:

```bash
aarch64-linux-gnu-gcc -O0 -g calc.c -o calc_arm_dyn
qemu-aarch64 -L /usr/aarch64-linux-gnu ./calc_arm_dyn 5
```

**Qué deberías ver.**

```text
8 -2
```

`-L` es el equivalente a `chroot` para el cargador: busca `/lib/ld-linux-aarch64.so.1` dentro de ese directorio. Sin `-L`, el binario dinámico falla con «No such file or directory» aunque el fichero exista.

<details class="checkpoint">
<summary>Checkpoint: ¿Por qué el binario estático no necesita `-L`?</summary>

Porque estático no abre ninguna biblioteca: todo su código y su libc están dentro del ejecutable.

</details>

## Paso 2 — Los registros

```bash
aarch64-linux-gnu-objdump -d calc_arm | sed -n '/<main>:/,/b.gt/p' | head -8
```

**Antes de ejecutarlo.** En x86-64 los argumentos van en `rdi`, `rsi`… ¿Qué nombres tienen en ARM64?

**Qué deberías ver.**

```text
0000000000400760 <main>:
  400760:	a9bc7bfd 	stp	x29, x30, [sp, #-64]!
  400764:	910003fd 	mov	x29, sp
  400768:	f9000bf3 	str	x19, [sp, #16]
  40076c:	b9002fe0 	str	w0, [sp, #44]
  400770:	f90013e1 	str	x1, [sp, #32]
  400774:	b9402fe0 	ldr	w0, [sp, #44]
  400778:	7100041f 	cmp	w0, #0x1
  40077c:	540001ac 	b.gt	4007b0 <main+0x50>
```

ARM64 tiene 31 registros de propósito general `x0`–`x30`, más `sp` (pila) y `xzr` (cero). Cada `x` tiene una vista de 32 bits `w`: `w0` es la mitad baja de `x0`. Escribir en `w0` pone a cero la mitad alta de `x0`; leer `w0` solo ve 32 bits.

En `main` se ve el patrón: `w0` (argc) y `x1` (argv) se guardan en la pila porque el compilador no optimiza, y luego se recargan para `cmp w0, #0x1`. La instrucción `stp x29, x30, [sp, #-64]!` es el prólogo: guarda dos registros y resta 64 a `sp` en una sola instrucción.

`xzr` es un registro que siempre vale cero y que se usa como destino cuando se quiere descartar un resultado; `sp` no es un registro general, tiene restricciones de uso. Y `x29` y `x30` no son «especiales» por hardware: son convención, y el compilador los usa para el marco y el retorno porque la ABI lo dice.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué pasa con la mitad alta de `x0` al escribir en `w0`?</summary>

Se ponen a cero: escribir en &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;w0&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt; escribe los 32 bits bajos y borra los altos.

</details>

## Paso 3 — Dónde van los argumentos

```bash
aarch64-linux-gnu-objdump -d arm_args | sed -n '/<sum9>:/,/ret/p' | head -12
```

**Antes de ejecutarlo.** `sum9` recibe nueve enteros. ¿Cuántos caben en registros?

**Qué deberías ver.**

```text
0000000000400770 <sum9>:
  400770:	d10103ff 	sub	sp, sp, #0x40
  400774:	f9001fe0 	str	x0, [sp, #56]
  400778:	f9001be1 	str	x1, [sp, #48]
  40077c:	f90017e2 	str	x2, [sp, #40]
  400780:	f90013e3 	str	x3, [sp, #32]
  400784:	f9000fe4 	str	x4, [sp, #24]
  400788:	f9000be5 	str	x5, [sp, #16]
  40078c:	f90007e6 	str	x6, [sp, #8]
  400790:	f90003e7 	str	x7, [sp]
```

Ocho argumentos en `x0`–`x7`. El noveno ya está en la pila cuando se entra: lo coloca quien llama. En el listado de `main`:

```bash
aarch64-linux-gnu-objdump -d arm_args | sed -n '/<main>:/,/bl.*sum9/p' | tail -10
```

**Qué deberías ver.**

```text
  400818:	d2800120 	mov	x0, #0x9
  40081c:	f90003e0 	str	x0, [sp]
  400820:	d2800107 	mov	x7, #0x8
  400824:	d28000e6 	mov	x6, #0x7
  400828:	d28000c5 	mov	x5, #0x6
  40082c:	d28000a4 	mov	x4, #0x5
  400830:	d2800083 	mov	x3, #0x4
  400834:	d2800062 	mov	x2, #0x3
  400838:	d2800041 	mov	x1, #0x2
  40083c:	d2800020 	mov	x0, #0x1
  400840:	97ffffcc 	bl	400770 <sum9>
```

El 9 va a `[sp]` antes de la llamada; los otros ocho, a `x0`–`x7`. El orden de las instrucciones está invertido por el compilador, pero el resultado es el mismo: el noveno argumento viaja en la pila.

<details class="checkpoint">
<summary>Checkpoint: ¿Cuántos argumentos de tipo entero pasan por registro en ARM64 y en x86-64?</summary>

Ocho por registro en ARM64 y seis en x86-64 SysV.

</details>

## Paso 4 — Retorno y enlace

```bash
aarch64-linux-gnu-objdump -d calc_arm | sed -n '/<suma>:/,/ret/p'
```

**Antes de ejecutarlo.** `suma` recibe dos enteros y devuelve su suma. ¿Dónde deja el resultado?

**Qué deberías ver.**

```text
0000000000400720 <suma>:
  400720:	d10043ff 	sub	sp, sp, #0x10
  400724:	b9000fe0 	str	w0, [sp, #12]
  400728:	b9000be1 	str	w1, [sp, #8]
  40072c:	b9400fe1 	ldr	w1, [sp, #12]
  400730:	b9400be0 	ldr	w0, [sp, #8]
  400734:	0b000020 	add	w0, w1, w0
  400738:	910043ff 	add	sp, sp, #0x10
  40073c:	d65f03c0 	ret
```

El resultado vuelve en `w0` (o `x0` si es de 64 bits). `ret` salta a la dirección que quedó guardada en `x30` por `bl`, que es el «link register»: la llamada guarda ahí el punto de retorno en vez de empujarlo a la pila.

Eso hace que una función que llame a otra tenga que salvar `x30` antes, porque el segundo `bl` la sobrescribe. Por eso el prólogo de `main` guarda `x29` y `x30` con `stp`: `x29` es el marco de pila y `x30` el retorno.

<details class="checkpoint">
<summary>Checkpoint: ¿Por qué una función que llama a otra debe guardar `x30`?</summary>

Porque &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;bl&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt; sobrescribe &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;x30&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt; con la dirección de vuelta de la nueva llamada, y perdería la suya.

</details>

## Paso 5 — Quién guarda qué

```bash
aarch64-linux-gnu-objdump -d calc_arm | sed -n '/<main>:/,/str.*x19/p' | head -4
```

**Antes de ejecutarlo.** En x86-64 hay registros que la función llamada debe preservar y otros que puede destruir. ¿Cuáles son en ARM64?

**Qué deberías ver.**

```text
0000000000400760 <main>:
  400760:	a9bc7bfd 	stp	x29, x30, [sp, #-64]!
  400764:	910003fd 	mov	x29, sp
  400768:	f9000bf3 	str	x19, [sp, #16]
```

La ABI divide los registros en dos grupos. `x0`–`x18` son **volátiles** (quien llama debe asumir que se destruyen); `x19`–`x28` son **callee-saved** (la función llamada debe restaurarlos si los usa); `x29` es el frame pointer y `x30` el link register. `x18` es especial en algunas plataformas: en Windows ARM64 está reservado y no se debe tocar.

`main` guarda `x19` porque lo usa y debe devolverlo intacto a su llamador. Ese es el mismo contrato que en x86-64 con `rbx`, `rbp`, `r12`–`r15`.

La pila también tiene regla: en el punto de llamada debe estar alineada a 16 bytes. Por eso los prólogos restan múltiplos de 16 (`sub sp, sp, #0x40`) y por eso un desbordamiento que cambie `sp` por un valor impar hace fallar la siguiente llamada a libc, que usa instrucciones que exigen alineación. Un fallo de alineación se ve como `SIGBUS` o como un `abort` dentro de `printf`, no como un error en el sitio donde se corrompió la pila.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué registros debe salvar una función ARM64 antes de usarlos?</summary>

<code>x19</code>–<code>x28</code>, y también <code>x29</code> y <code>x30</code> si los modifica.

</details>

## Paso 6 — Comparar con x86-64

```bash
aarch64-linux-gnu-objdump -d arm_args | grep -m2 "bl"
```

**Antes de ejecutarlo.** ¿Qué instrucción sustituye a `call` y a `ret`?

**Qué deberías ver.**

```text
  400814:	940003fb 	bl	401800 <_IO_printf>
  400840:	97ffffcc 	bl	400770 <sum9>
```

`bl` es el `call` de ARM64: salta y guarda la vuelta en `x30`. `ret` es el `ret` de x86-64. La diferencia está en los argumentos: x86-64 SysV usa `rdi`, `rsi`, `rdx`, `rcx`, `r8`, `r9` (seis) y el resto en la pila; ARM64 usa `x0`–`x7` (ocho). Windows x64 usa `rcx`, `rdx`, `r8`, `r9` (cuatro) y shadow space; Windows ARM64 usa `x0`–`x7` y `x8` para el resultado indirecto.

Esa es la primera cosa que hay que mirar al leer un listado ARM64: si hay `x0`–`x7` cargados antes de un `bl`, son los argumentos; si hay valores en `[sp]`, son los que no caben.

<details class="checkpoint">
<summary>Checkpoint: ¿Cuántos argumentos van en registro en Windows x64 frente a ARM64?</summary>

Cuatro en Windows x64 (con shadow space) y ocho en ARM64.

</details>

## Lo que acabas de aprender

ARM64 tiene 31 registros `x0`–`x30`, con vistas `w` de 32 bits, `sp` y `xzr`. Los ocho primeros argumentos van en `x0`–`x7`, el noveno en la pila, y el resultado vuelve en `x0`. `bl` guarda el retorno en `x30` y `ret` salta a él; por eso las funciones que llaman a otras salvan `x30`.

La ABI es un contrato: `x0`–`x18` volátiles, `x19`–`x28` callee-saved. Con eso y `qemu-aarch64` se puede leer cualquier listado ARM64 de Linux sin tener una máquina ARM, que es justo lo que hace falta para analizar binarios de Android o de servidores ARM.

## Ejercicios

1. Compila `arm_args.c` con `-O2` y compara el listado: ¿desaparecen los `str`/`ldr` a la pila?
2. Ejecuta `calc_arm` con `qemu-aarch64 -strace` y mira las syscalls que hace.
3. Escribe una función ARM64 en asm que devuelva la suma de `x0` y `x1` y llámala desde C.

## Para profundizar

- *Procedure Call Standard for the Arm 64-bit Architecture* (AAPCS64), Arm Ltd.
- `qemu-aarch64 -strace` y `qemu-aarch64 -d in_asm`.
- Módulo 02 para la convención de x86-64 y compararla.

## Fuentes

- AAPCS64, Arm Ltd.
- Salidas capturadas con GCC 14.2.0 (aarch64-linux-gnu) y QEMU sobre `labs/calc/calc_arm` y `arm_args`.
