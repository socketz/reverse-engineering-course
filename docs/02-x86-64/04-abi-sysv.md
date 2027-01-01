# ABI SysV: cómo se pasan los argumentos en Linux

**Nivel:** intermedio · **Duración:** 3 h · **Prerrequisitos:** 02/01 a 02/03

```text
  4012d1: 6a 08            push   0x8
  4012d3: 6a 07            push   0x7
  4012d5: 41 b9 06 00 00 00 mov    r9d,0x6
  4012db: 41 b8 05 00 00 00 mov    r8d,0x5
  4012e1: b9 04 00 00 00   mov    ecx,0x4
  4012e6: ba 03 00 00 00   mov    edx,0x3
  4012eb: be 02 00 00 00   mov    esi,0x2
  4012f0: bf 01 00 00 00   mov    edi,0x1
  4012f5: e8 71 fe ff ff   call   40116b <sum8>
```

Ocho argumentos para una función que suma ocho números. Los seis primeros van en registros; los dos últimos, **empujados a la pila en orden inverso**. Esta página explica la regla completa: qué registro toca a cada argumento, por qué la pila debe estar alineada a 16 bytes, qué es la red zone y qué registros está obligada a preservar la función llamada.

## Qué vas a saber hacer

- Asignar argumentos a registros en una llamada de hasta seis parámetros.
- Localizar el séptimo argumento en la pila.
- Explicar la alineación de 16 bytes y reconocer el `sub rsp` que la corrige.
- Distinguir registros *caller-saved* de *callee-saved*.
- Reconocer la red zone en una función hoja.

## El artefacto

`labs/calc/args.c` tiene cuatro funciones: `sum6`, `sum8`, `doble` (hoja) y `pesada` (muchas variables). Se compila con las flags del curso:

```bash
cd labs/calc
gcc -O0 -g -no-pie -fno-pie -Wall args.c -o args
./args
```

Salida:

```text
21 36 42 778
```

Veintiuno es `sum6(1..6)`, treinta y seis es `sum8(1..8)`, cuarenta y dos es `doble(21)` y 778 es `pesada(10)`.

## Paso 1 — Los seis primeros argumentos van en registros

```bash
objdump -d -M intel ./args | sed -n '/<sum6>:/,/^$/p' | head -10
```

**Antes de ejecutarlo.** `sum6` recibe seis `long`. ¿Dónde esperas encontrarlos: seis posiciones de pila o seis registros?

**Qué deberías ver.**

```text
0000000000401126 <sum6>:
  401126: 55                  push   rbp
  401127: 48 89 e5            mov    rbp,rsp
  40112a: 48 89 7d f8         mov    QWORD PTR [rbp-0x8],rdi
  40112e: 48 89 75 f0         mov    QWORD PTR [rbp-0x10],rsi
  401132: 48 89 55 e8         mov    QWORD PTR [rbp-0x18],rdx
  401136: 48 89 4d e0         mov    QWORD PTR [rbp-0x20],rcx
  40113a: 4c 89 45 d8         mov    QWORD PTR [rbp-0x28],r8
  40113e: 4c 89 4d d0         mov    QWORD PTR [rbp-0x30],r9
```

Seis registros, en este orden: `rdi`, `rsi`, `rdx`, `rcx`, `r8`, `r9`. La función los guarda en su marco porque se compiló con `-O0`, pero el reparto ya está hecho por el llamador.

Ese orden no es casual ni configurable: es parte de la ABI **System V AMD64**, la que usan Linux, BSD y macOS. Si se cambia, las bibliotecas del sistema dejan de entender las llamadas.

<details class="checkpoint">
<summary>Checkpoint: Si una función recibe un `int` como tercer argumento, ¿en qué registro llega y con qué ancho se escribe?</summary>

En &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;edx&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;, con 32 bits; el valor se escribe en la mitad baja del registro.

</details>

## Paso 2 — El séptimo argumento va a la pila

```bash
objdump -d -M intel ./args | grep -B10 "call.*<sum8>"
```

**Antes de ejecutarlo.** Hay seis registros de argumento y ocho valores. ¿En qué orden se empujan los dos que sobran?

**Qué deberías ver.**

```text
  4012d1: 6a 08               push   0x8
  4012d3: 6a 07               push   0x7
  4012d5: 41 b9 06 00 00 00   mov    r9d,0x6
  4012db: 41 b8 05 00 00 00   mov    r8d,0x5
  4012e1: b9 04 00 00 00      mov    ecx,0x4
  4012e6: ba 03 00 00 00      mov    edx,0x3
  4012eb: be 02 00 00 00      mov    esi,0x2
  4012f0: bf 01 00 00 00      mov    edi,0x1
  4012f5: e8 71 fe ff ff      call   40116b <sum8>
```

Se empuja primero el octavo (8) y luego el séptimo (7). Como la pila crece hacia abajo, el último en entrar queda **arriba**, es decir, en la dirección más baja. Así, dentro de la función, el séptimo argumento está en `[rbp+16]` y el octavo en `[rbp+24]`.

El orden inverso es obligatorio: si se empujaran al revés, el séptimo y el octavo llegarían intercambiados y la suma saldría mal sin ningún error visible.

<details class="checkpoint">
<summary>Checkpoint: Dentro de `sum8`, ¿cuál es la dirección del octavo argumento respecto a `rbp`?</summary>

En &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;[rbp+24]&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;: el séptimo en &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;[rbp+16]&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt; y el octavo 8 bytes más arriba.

</details>

## Paso 3 — La pila se alinea a 16 bytes antes de llamar

```bash
objdump -d -M intel ./args | sed -n '/<main>:/,+6p'
```

**Antes de ejecutarlo.** En el momento exacto del `call`, ¿qué múltiplo debe cumplir `rsp`?

**Qué deberías ver.**

```text
00000000004012aa <main>:
  4012aa: 55                  push   rbp
  4012ab: 48 89 e5            mov    rbp,rsp
  4012ae: 41 55               push   r13
  4012b0: 41 54               push   r12
  4012b2: 53                  push   rbx
  4012b3: 48 83 ec 08         sub    rsp,0x8
```

Al entrar en `main`, `rsp` está a 8 bytes de un múltiplo de 16 (porque el `call` empujó la dirección de retorno). El `push rbp` lo alinea; los tres `push` siguientes lo desalinean otra vez, y el `sub rsp,0x8` lo devuelve a un múltiplo de 16.

Ese `sub rsp,8` no reserva ninguna variable: **solo realinea**. La regla existe porque las instrucciones SSE (`movaps`, `movdqa`) exigen direcciones alineadas y porque algunas funciones de libc asumen esa alineación.

> **Aviso — SIGSEGV dentro de `printf` sin motivo aparente.** Si se llama con `rsp` desalineado, `printf` puede fallar en un `movaps` sobre su propio marco, y el depurador señala una instrucción que no tiene relación con el código escrito. Se detecta mirando `rsp` en el momento del `call`: debe terminar en `0`.

<details class="checkpoint">
<summary>Checkpoint: ¿Por qué el `sub rsp,8` aparece después de los `push` y no antes?</summary>

Porque los &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;push&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt; cambian la alineación; el ajuste se calcula al final, cuando ya se sabe cuántos registros se han preservado.

</details>

## Paso 4 — La red zone: 128 bytes gratis bajo `rsp`

```bash
gcc -O2 -fno-pie -no-pie -Wall args.c -o args_o2
objdump -d -M intel ./args_o2 | sed -n '/<doble>:/,/^$/p'
```

**Antes de ejecutarlo.** Una función que no llama a nadie necesita guardar un valor temporal. ¿Reservará pila con `sub rsp`?

**Qué deberías ver.**

```text
00000000004011b0 <doble>:
  4011b0: 48 01 ff            add    rdi,rdi
  4011b3: 48 89 7c 24 f8      mov    QWORD PTR [rsp-0x8],rdi
  4011b8: 48 8b 44 24 f8      mov    rax,QWORD PTR [rsp-0x8]
  4011bd: c3                  ret
```

Escribe en `[rsp-8]` sin haber reservado nada. Eso es la **red zone**: los 128 bytes por debajo de `rsp` están reservados para la función actual, siempre que no llame a otra. Si hubiera una llamada, el `call` los sobrescribiría.

El compilador lo usa para funciones hoja porque ahorra dos instrucciones. En un listado, un acceso a `[rsp-8]`, `[rsp-16]`… sin `sub rsp` previo es la firma de la red zone.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué pasa si una función usa la red zone y después llama a `printf`?</summary>

<code>printf</code> haría su propio <code>call</code>, que empuja la dirección de retorno sobre esos bytes y destruye el valor temporal.

</details>

## Paso 5 — Registros que la función debe preservar

```bash
objdump -d -M intel ./args | sed -n '/<main>:/,/^$/p' | tail -12
```

**Antes de ejecutarlo.** `main` guarda `rbx`, `r12` y `r13` al principio. ¿Por qué se molesta, si nadie los va a mirar?

**Qué deberías ver.**

```text
  401346: 48 8d 65 e8         lea    rsp,[rbp-0x18]
  40134a: 5b                  pop    rbx
  40134b: 41 5c               pop    r12
  40134d: 41 5d               pop    r13
  40134f: 5d                  pop    rbp
  401350: c3                  ret
```

El `lea rsp,[rbp-0x18]` sustituye al `add rsp,8` del prólogo: recupera el puntero de una sola vez en lugar de deshacer cada ajuste. Los `pop` van en orden inverso a los `push`, como una pila.

Porque son **callee-saved**: si una función los usa, está obligada a dejarlos como estaban. `main` los usa para guardar resultados intermedios entre llamadas y los restaura antes de volver.

El reparto es: `rbx`, `rbp`, `r12`–`r15` los preserva quien llama (callee-saved); el resto (`rax`, `rcx`, `rdx`, `rsi`, `rdi`, `r8`–`r11`) los puede destruir la función llamada (caller-saved). Por eso un valor que deba sobrevivir a una llamada se guarda en `rbx` o en la pila, nunca en `rcx`.

<details class="checkpoint">
<summary>Checkpoint: Si guardas un contador en `r10` y llamas a `printf`, ¿qué le pasa al contador?</summary>

Se pierde: &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;r10&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt; es caller-saved y &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;printf&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt; puede usarlo libremente.

</details>

## Paso 6 — El valor de retorno

`sum6` termina con `add` y `ret` sin escribir ningún registro adicional: el resultado se queda en `rax`. Para tipos mayores de 8 bytes, la ABI cambia: se devuelve en `rax` y `rdx`, o en memoria si no cabe.

```bash
objdump -d -M intel ./args | sed -n '/<sum6>:/,/^$/p' | tail -4
```

**Qué deberías ver.**

```text
  40116b: 5d                  pop    rbp
  40116c: c3                  ret
```

No hay `mov rax, ...` final porque el `add` ya dejó el valor en `rax`. El llamador lo recoge de ahí, igual que en `suma` del módulo 02/01.

<details class="checkpoint">
<summary>Checkpoint: ¿Dónde buscarías el valor de retorno de una función que devuelve una `struct` de 32 bytes?</summary>

En la memoria reservada por el llamador, cuya dirección se pasa como argumento oculto en &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;rdi&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;.

</details>

## Argumentos de coma flotante

Los `float` y `double` no viajan en los registros enteros. La ABI tiene ocho registros vectoriales, `xmm0`–`xmm7`, para los ocho primeros argumentos de punto flotante, y también devuelve en `xmm0`.

```bash
cd labs/calc
gcc -O0 -no-pie -fno-pie -S media.c -o - | sed -n '/media:/,/ret/p'
```

**Qué deberías ver.**

```text
media:
	pushq	%rbp
	movq	%rsp, %rbp
	movsd	%xmm0, -8(%rbp)
	movsd	%xmm1, -16(%rbp)
	movsd	-8(%rbp), %xmm0
	addsd	-16(%rbp), %xmm0
	movsd	.LC0(%rip), %xmm1
	divsd	%xmm1, %xmm0
	popq	%rbp
	ret
```

Se omiten las directivas `.cfi_*`, que solo describen el marco para el depurador. `xmm0` y `xmm1`, no `rdi` y `rsi`. Y la división usa `divsd` (escalar, doble precisión), no `div`. Cuando una función mezcla enteros y flotantes, cada familia tiene su propia secuencia de registros: el tercer argumento entero va en `rdx`, el tercer `double` en `xmm2`.

## Lo que acabas de aprender

La ABI no es una convención opcional: es el contrato que permite que código compilado por distintos compiladores se llame entre sí. Seis argumentos en `rdi`, `rsi`, `rdx`, `rcx`, `r8`, `r9`; el séptimo y siguientes en la pila, en orden inverso; `rsp` alineado a 16 antes de cada `call`; 128 bytes de red zone para funciones hoja; `rbx`, `rbp` y `r12`–`r15` preservados por la función llamada.

Con esto se puede leer una llamada completa en un listado y saber qué valor va a cada parámetro sin ejecutar nada.

## Ejercicios

1. Escribe una función de diez argumentos y localiza dónde queda el noveno en el listado del llamador.
2. Compila `args.c` con `-mno-red-zone` y explica qué cambia en `doble`.
3. Fuerza un desalineado con una función en ensamblador que haga `sub rsp,8` antes de llamar a `printf` y documenta el fallo.

## Para profundizar

- System V ABI, AMD64 Supplement, §3.2: https://gitlab.com/x86-psABIs/x86-64-ABI
- Jorgensen, *x86-64 Assembly Language Programming with Ubuntu*, §9 y §12: https://commons.libretexts.org/book/eng-19854
- La variante de Windows, en la página siguiente.

## Fuentes

- System V Application Binary Interface, AMD64 Architecture Processor Supplement, §3.2 (convención de llamada) y §3.4 (red zone).
- Ed Jorgensen, *x86-64 Assembly Language Programming with Ubuntu*, capítulo 9, CC BY-NC-SA 4.0.
- Salidas capturadas con GCC 14.2.0, binutils 2.44 y GDB 16.3 sobre `labs/calc/args.c`.
