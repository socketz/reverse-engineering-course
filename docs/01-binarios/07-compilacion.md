# De fuente a ejecutable: las cuatro etapas

**Nivel:** básico · **Duración:** 3 h · **Prerrequisitos:** 01/02

```text
$ ls -l /tmp/st
18736 calc
48888 calc.i
 7088 calc.o
15622 calc.s
```

Cuatro ficheros con el mismo programa. El `.i` tiene 48 KB de código preprocesado; el `.s` es ensamblador legible; el `.o` es un objeto con huecos sin resolver; el ejecutable los resuelve y añade el cargador. Entender qué se pierde en cada etapa es lo que permite leer un binario sin fuente.

## Qué vas a saber hacer

- Ejecutar y explicar las cuatro etapas: preprocesar, compilar, ensamblar y enlazar.
- Reconocer símbolos definidos y sin resolver en un objeto.
- Explicar la diferencia entre un ejecutable PIE y uno de direcciones fijas.
- Relacionar las secciones del fuente con las del ELF.
- Quitar símbolos y medir lo que se pierde.

## El artefacto

Se usa `calc.c`, el programa del curso. Las cuatro etapas con las flags de siempre:

```bash
mkdir -p /tmp/st && cd labs/calc
F="-O0 -g -no-pie -fno-pie -Wall"
gcc -E calc.c -o /tmp/st/calc.i
gcc $F -S calc.c -o /tmp/st/calc.s
gcc $F -c calc.c -o /tmp/st/calc.o
gcc $F calc.c -o /tmp/st/calc
```

El fuente está en [assets/codigo/calc.c](../assets/codigo/calc.c).

## Paso 1 — Preprocesar: el fichero crece

```bash
ls -l /tmp/st/calc.i
head -5 /tmp/st/calc.i
```

**Antes de ejecutarlo.** `calc.c` ocupa menos de 400 bytes. ¿Por qué el `.i` ocupa 48 KB?

**Qué deberías ver.**

```text
48888 /tmp/st/calc.i
# 0 "calc.c"
# 0 "<built-in>"
# 0 "<command-line>"
# 1 "/usr/include/stdc-predef.h" 1 3 4
```

El preprocesador expande `#include`: pega el contenido de `stdio.h`, `stdlib.h` y todo lo que esas cabeceras incluyen. El resultado sigue siendo C, con macros expandidas y directivas `#` que indican de qué fichero viene cada línea.

Para el reversing importa poco —nadie analiza un `.i`—, pero explica por qué un error de compilación señala una línea de una cabecera del sistema y no del fuente.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué dos operaciones hace el preprocesador además de incluir ficheros?</summary>

Expandir macros y eliminar comentarios.

</details>

## Paso 2 — Compilar: aparece el ensamblador

```bash
sed -n '1,12p' /tmp/st/calc.s
```

**Antes de ejecutarlo.** ¿El `.s` contiene comentarios del fuente? ¿Contiene los `#include`?

**Qué deberías ver.**

```text
        .file   "calc.c"
        .text
        .type   suma, @function
suma:
.LFB6:
        .cfi_startproc
        pushq   %rbp
        .cfi_def_cfa_offset 16
        .cfi_offset 6, -16
        movq    %rsp, %rbp
        .cfi_def_cfa_register 6
        movl    %edi, -4(%rbp)
```

Los `#include` han desaparecido: el compilador solo ve las declaraciones. Aparecen etiquetas (`.LFB6`), directivas de depuración (`.cfi_*`) y las instrucciones en sintaxis AT&T (`movl %edi, -4(%rbp)`), que es la que usa `gcc -S` por defecto.

`.cfi_startproc` y las `.cfi_*` no son código: describen el marco para que el depurador y el *unwinding* puedan reconstruirlo. Ocupan buena parte del `.s` y desaparecen del binario final (se convierten en `.eh_frame`).

<details class="checkpoint">
<summary>Checkpoint: ¿Por qué el `.s` es mucho más grande que el fuente original?</summary>

Porque incluye las directivas de depuración &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;.cfi_*&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt; y porque el compilador genera código explícito para cada operación.

</details>

## Paso 3 — Ensamblar: el objeto tiene huecos

```bash
nm /tmp/st/calc.o
```

**Antes de ejecutarlo.** El objeto aún no está enlazado. ¿Qué pasa con las llamadas a `printf`?

**Qué deberías ver.**

```text
                 U atoi
                 U fprintf
000000000000002a T main
                 U printf
0000000000000014 t resta
                 U stderr
0000000000000000 t suma
```

`U` significa **undefined**: el símbolo se usa pero no está definido aquí. `T` y `t` son definidos (global y local). `suma` y `resta` empiezan en 0 y 0x14 porque el objeto se direcciona desde cero; el enlazador decidirá dónde van.

El objeto es un ELF incompleto: tiene secciones y símbolos, pero las direcciones definitivas y las bibliotecas aún no están.

El objeto también contiene una tabla de relocaciones que dice qué hay que parchear al enlazar: las llamadas a `printf` dejan un hueco de 4 bytes que el enlazador rellenará con un desplazamiento a la PLT. Ese mecanismo es el mismo que se estudia en la página de PLT y GOT, pero en su versión previa al enlazado.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué significa que `printf` aparezca como `U` y no como `T`?</summary>

Que está declarado pero no definido en este objeto; su dirección la pondrá el enlazador al unir &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;libc&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;.

</details>

## Paso 4 — Enlazar: aparecen las direcciones y las dependencias

```bash
readelf -d /tmp/st/calc | grep NEEDED
readelf -h /tmp/st/calc | grep -E "Type|Entry"
```

**Antes de ejecutarlo.** El objeto no sabe dónde está `printf`. ¿Quién lo resuelve?

**Qué deberías ver.**

```text
 0x0000000000000001 (NEEDED)   Shared library: [libc.so.6]
  Type:                         EXEC (Executable file)
  Entry point address:          0x401060
```

El enlazador añade la dependencia de `libc.so.6`, coloca las secciones en direcciones definitivas y fija el punto de entrada. También genera la PLT y la GOT para las llamadas externas, que es el mecanismo de la página [PLT, GOT e IAT](05-elf.md).

Con `-no-pie` las direcciones son fijas. Sin esa opción, el enlazador genera un PIE:

```bash
gcc -O0 -g calc.c -o /tmp/st/calc_pie
readelf -h /tmp/st/calc_pie | grep Type
```

**Qué deberías ver.**

```text
  Type:  DYN (Position-Independent Executable file)
```

<details class="checkpoint">
<summary>Checkpoint: ¿Qué ventaja de seguridad tiene un PIE y qué coste paga?</summary>

Ventaja: el binario se carga en una base aleatoria y complica los exploits con direcciones fijas. Coste: reubicaciones al cargar y direcciones que cambian entre ejecuciones.

</details>

## Paso 5 — Las secciones del fuente y del ELF

**Antes de ejecutarlo.** En el fuente se escribe `section .data` y `section .bss`. ¿Son las mismas que las del ELF?

Las directivas del ensamblador (`section .data`, `section .bss`, `section .text`) colocan cada cosa en su sitio:

```asm
section .data
mensaje db "hola", 0

section .bss
buffer  resb 64

section .text
_start:
```

`db` reserva e inicializa un byte; `resb` reserva sin inicializar. El enlazador convierte eso en secciones del ELF con permisos distintos:

```bash
readelf -SW /tmp/st/calc | grep -E "\.text|\.rodata|\.data|\.bss"
```

**Qué deberías ver.**

```text
  [13] .text    PROGBITS 0000000000401060 ...  AX
  [15] .rodata  PROGBITS 0000000000402000 ...   A
  [24] .data    PROGBITS 0000000000404018 ...  WA
  [25] .bss     NOBITS   0000000000404040 ...  WA
```

`.bss` es `NOBITS`: no ocupa bytes en el fichero, solo declara tamaño. `.rodata` no existe en el fuente de `calc`, pero el compilador la crea para las cadenas literales.

Hay una diferencia que sorprende al principio: en el fuente se escribe `.data` y en el ELF aparecen `.data`, `.rodata` y `.bss` por separado. El compilador decide según el contenido —lo que es constante va a `.rodata`, lo inicializado a `.data`, lo que solo se reserva a `.bss`— y el enlazador agrupa por permisos. Por eso un mismo fuente puede acabar con más secciones de las que declaró.

> **Procedencia.** Las secciones del programa y la cadena de herramientas están adaptadas de Ed Jorgensen, *x86-64 Assembly Language Programming with Ubuntu*, §4.4–4.6 y §5.1–5.5 (CC BY-NC-SA 4.0). Traducción y cambios: curso de Reverse Engineering, 2026. https://commons.libretexts.org/book/eng-19854

El tamaño de `.bss` sí cuenta en memoria: un `resb 1048576` no añade un megabyte al fichero, pero el proceso lo ocupa al arrancar. Esa asimetría se usa en retos de memoria y también aparece en malware que reserva buffers enormes sin engordar la muestra.

<details class="checkpoint">
<summary>Checkpoint: ¿Por qué `.bss` no engorda el ejecutable?</summary>

Porque solo declara un tamaño; el cargador reserva esa memoria y la pone a cero al crear el proceso.

</details>

## Paso 6 — Quitar símbolos

```bash
cp /tmp/st/calc /tmp/st/calc.stripped
strip -s /tmp/st/calc.stripped
ls -l /tmp/st/calc /tmp/st/calc.stripped
nm /tmp/st/calc.stripped
```

**Antes de ejecutarlo.** Si se quitan los símbolos, ¿el programa deja de funcionar?

**Qué deberías ver.**

```text
18736 /tmp/st/calc
14416 /tmp/st/calc.stripped
nm: /tmp/st/calc.stripped: no symbols
```

Pierde 4 KB y todos los nombres. El programa sigue funcionando: los símbolos son para el enlazador y el depurador, no para la CPU. A partir de aquí, `main`, `suma` y `resta` pasan a ser `entry`, `FUN_00401146` y similares en Ghidra.

Ese es el binario real con el que se trabaja al llegar a las herramientas: sin nombres, sin tipos y con la misma lógica.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué información se pierde además de los nombres de función?</summary>

Los nombres de variables estáticas, los tipos y la relación entre direcciones y líneas de código.

</details>

## Comprobación

Este laboratorio se puede verificar sin mirar la solución:

```bash
cd labs/calc
./check.sh
```

**Qué deberías ver.**

```text
OK calc 5
OK insn
OK control
OK args
OK frame
OK patterns
OK ejercicios
OK probe (cero extendido)
OK conv32 (cdecl)
9 comprobaciones, 0 fallos
```

El script ejecuta cada binario del laboratorio y compara con la salida esperada. Si algo falla, imprime la diferencia. Es la versión local de lo que un curso interactivo comprueba en el navegador.

## Lo que acabas de aprender

Compilar no es un paso: son cuatro. El preprocesador pega cabeceras, el compilador genera ensamblador, el ensamblador produce un objeto con huecos y el enlazador resuelve esos huecos y añade dependencias. Los símbolos son la última capa, y se pueden quitar sin romper nada: el binario sigue ejecutándose igual, solo deja de decir cómo se llaman sus partes.

Ese recorrido explica por qué un binario tiene secciones con permisos distintos, por qué `printf` aparece como `U` en un objeto y por qué `strip` es el primer paso de cualquier análisis real.

Merece la pena quedarse con una idea: cada etapa **descarta** información. El preprocesador pierde los comentarios, el compilador pierde la estructura del C, el ensamblador pierde las etiquetas simbólicas y el enlazador pierde la independencia entre módulos. Cuando se hace reversing se recorre el camino al revés, y cada cosa que se recupera es una capa de esa pérdida. Por eso dos compilaciones del mismo fuente con flags distintas producen binarios que no se parecen, y por eso los análisis serios anotan la versión del compilador y las flags.

## Ejercicios

1. Compila con `-O2` y compara el tamaño del `.s` con el de `-O0`.
2. Enlaza `calc.o` a mano con `ld` y explica el error que aparece.
3. Usa `objcopy --only-keep-debug` y comprueba qué queda en cada fichero.

## Para profundizar

- Jorgensen, *x86-64 Assembly Language Programming with Ubuntu*, capítulos 4 y 5: https://commons.libretexts.org/book/eng-19854
- `man 1 ld`, `man 1 strip`, `man 5 elf`.
- [PLT, GOT e IAT](05-elf.md) para el siguiente nivel de detalle del enlazado.

## Fuentes

- Ed Jorgensen, *x86-64 Assembly Language Programming with Ubuntu*, §4.4–4.6 y §5.1–5.5, CC BY-NC-SA 4.0.
- Salidas capturadas con GCC 14.2.0 y binutils 2.44 sobre `labs/calc/calc.c`.
