# PLT, GOT e IAT: cómo llama un binario a una función que no está dentro

**Nivel:** intermedio · **Duración:** 3 h · **Prerrequisitos:** 01/02, 02/03

```text
0000000000401030 <printf@plt>:
  401030: ff 25 ca 2f 00 00   jmp    QWORD PTR [rip+0x2fca]   # 404000
  401036: 68 00 00 00 00      push   0x0
  40103b: e9 e0 ff ff ff      jmp    401020
```

`printf` no está dentro de `calc`. Está en `libc.so.6`, que se carga en una dirección distinta en cada ejecución. Aun así, el binario la llama con un `call` normal, y no hay ninguna dirección fija de `printf` en el código. Este walkthrough explica el mecanismo —PLT y GOT— y su equivalente en Windows, la IAT, que aparece en cualquier binario de PE.

## Qué vas a saber hacer

- Distinguir secciones de segmentos en un ELF y saber cuál usa el cargador.
- Leer la tabla de relocaciones y localizar los `JUMP_SLOT`.
- Explicar qué hacen la PLT y la GOT en una llamada, paso a paso.
- Ver el *lazy binding* en acción con `LD_DEBUG`.
- Reconocer la IAT en un PE y emparejarla con la GOT.

## El artefacto

Se usa `calc`, el binario del curso, compilado sin PIE:

```bash
cd labs/calc
make
./calc 5
```

Salida:

```text
8 -2
```

El código completo está en [la ficha del laboratorio](../labs/calc.md) y se puede descargar desde [assets/codigo/calc.c](../assets/codigo/calc.c).

## Paso 1 — La cabecera y el punto de entrada

```bash
readelf -h calc | sed -n '1,14p'
```

**Antes de ejecutarlo.** ¿Quién decide en qué dirección empieza la ejecución: el enlazador o el cargador?

**Qué deberías ver.**

```text
ELF Header:
  Magic:   7f 45 4c 46 02 01 01 00 00 00 00 00 00 00 00 00
  Class:                             ELF64
  Data:                              2's complement, little endian
  Type:                              EXEC (Executable file)
  Machine:                           Advanced Micro Devices X86-64
  Entry point address:               0x401060
```

`Type: EXEC` significa direcciones fijas (sin PIE). El `Entry point` es la primera instrucción que ejecuta el cargador, y corresponde a `_start`, no a `main`: la libc arranca primero y llama a `main` después.

<details class="checkpoint">
<summary>Checkpoint: Si el binario fuera PIE, ¿qué valor esperarías en `Type` y qué cambiaría en el punto de entrada?</summary>

<code>Type: DYN</code> (shared object) y un punto de entrada relativo, que el cargador suma a la base elegida.

</details>

## Paso 2 — Secciones frente a segmentos

```bash
readelf -SW calc | grep -E "\.plt|\.got|\.text|\.rodata|\.data|\.bss"
```

**Antes de ejecutarlo.** ¿El cargador mapea secciones o segmentos?

**Qué deberías ver.**

```text
  [12] .plt       PROGBITS  0000000000401020 001020 000040 10  AX  0  0 16
  [13] .text      PROGBITS  0000000000401060 001060 0001a6 00  AX  0  0 16
  [15] .rodata    PROGBITS  0000000000402000 002000 000019 00   A  0  0  4
  [22] .got       PROGBITS  0000000000403fd8 002fd8 000010 08  WA  0  0  8
  [23] .got.plt   PROGBITS  0000000000403fe8 002fe8 000030 08  WA  0  0  8
  [24] .data      PROGBITS  0000000000404018 003018 000010 00  WA  0  0  8
  [25] .bss       NOBITS    0000000000404040 003028 000010 00  WA  0  0 32
```

Cada sección tiene dirección, tamaño y permisos (`AX` ejecutable, `WA` escribible). Pero el cargador no las mapea una a una: mapea **segmentos**, que agrupan secciones con los mismos permisos. `readelf -l` los muestra. Las secciones son para el enlazador y para las herramientas; los segmentos, para el cargador.

<details class="checkpoint">
<summary>Checkpoint: ¿Por qué `.rodata` y `.text` pueden acabar en segmentos distintos aunque ambas sean de solo lectura?</summary>

Porque los permisos se agrupan por página: &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;.text&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt; es ejecutable y &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;.rodata&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt; no, así que van en segmentos distintos aunque ambas sean de solo lectura.

</details>

## Paso 3 — Relocaciones: lo que hay que arreglar al cargar

```bash
readelf -r calc | sed -n '/rela.plt/,$p'
```

**Antes de ejecutarlo.** El código llama a `printf`, pero `printf` está en otra biblioteca. ¿Qué deja el enlazador para que el cargador lo resuelva?

**Qué deberías ver.**

```text
Relocation section '.rela.plt' at offset 0x560 contains 3 entries:
  Offset          Info           Type            Sym. Value  Sym. Name + Addend
000000404000  000200000007 R_X86_64_JUMP_SLO  0000000000000000  printf@GLIBC_2.2.5 + 0
000000404008  000300000007 R_X86_64_JUMP_SLO  0000000000000000  fprintf@GLIBC_2.2.5 + 0
000000404010  000500000007 R_X86_64_JUMP_SLO  0000000000000000  atoi@GLIBC_2.2.5 + 0
```

Tres `JUMP_SLOT`: huecos de 8 bytes en `0x404000`, `0x404008` y `0x404010` que el cargador rellenará con las direcciones reales. Esa zona es la **GOT** (`.got.plt`).

El nombre `R_X86_64_JUMP_SLOT` es literal: una ranura para un salto. El enlazador no sabe dónde estará `printf`; solo sabe que hay un hueco que hay que rellenar.

<details class="checkpoint">
<summary>Checkpoint: ¿Cuántos huecos necesita un binario que llama a cinco funciones de libc?</summary>

Cinco, uno por símbolo importado; más las entradas propias de la GOT.

</details>

## Paso 4 — La PLT: el trampolín

```bash
objdump -d -j .plt -M intel ./calc | sed -n '/printf@plt>:/,+3p'
```

**Antes de ejecutarlo.** El `call` del programa no puede ir a `printf` directamente. ¿A dónde va?

**Qué deberías ver.**

```text
0000000000401030 <printf@plt>:
  401030: ff 25 ca 2f 00 00   jmp    QWORD PTR [rip+0x2fca]   # 404000
  401036: 68 00 00 00 00      push   0x0
  40103b: e9 e0 ff ff ff      jmp    401020
```

`main` hace `call 401030 <printf@plt>`. La PLT es un bloque de 16 bytes por función que hace un **salto indirecto a través de la GOT**. Si la entrada ya está resuelta, salta a `printf` y termina. Si no, ejecuta las dos instrucciones siguientes: empuja el índice de la relocación (`push 0x0`) y salta al resolutor común (`0x401020`), que llama a `_dl_runtime_resolve`.

Ese resolutor busca el símbolo, escribe la dirección en la GOT y salta a ella. La próxima vez, el primer `jmp` ya va directo.

Se puede comprobar el estado inicial de la GOT: antes de ejecutar, las tres entradas apuntan a `0x401036`, la instrucción del `push`.

```bash
objdump -s -j .got.plt ./calc
```

**Qué deberías ver.**

```text
 403fe8 083e4000 00000000 00000000 00000000  .>@.............
 403ff8 00000000 00000000 36104000 00000000  ........6.@.....
 404008 46104000 00000000 56104000 00000000  F.@.....V.@.....
```

`0x00401036`, `0x00401046` y `0x00401056`: los `push` de cada trampolín. La GOT empieza apuntando al código que la rellenará.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué dirección contiene la GOT de `printf` después de la primera llamada?</summary>

La dirección real de &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;printf&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt; en &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;libc.so.6&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;, escrita por el resolutor.

</details>

## Paso 5 — Ver el *lazy binding*

```bash
LD_DEBUG=bindings ./calc 5 2>&1 | grep -m3 -E "printf|atoi"
```

**Antes de ejecutarlo.** La resolución ocurre en la primera llamada, no al arrancar. ¿Qué esperas ver y en qué orden?

**Qué deberías ver.**

```text
121021: binding file ./calc [0] to /lib/x86_64-linux-gnu/libc.so.6 [0]: normal symbol `atoi' [GLIBC_2.2.5]
121021: binding file ./calc [0] to /lib/x86_64-linux-gnu/libc.so.6 [0]: normal symbol `printf' [GLIBC_2.2.5]
```

`atoi` se resuelve antes que `printf` porque se llama antes en `main`. Cada símbolo se enlaza la primera vez que se usa: eso es **lazy binding**, el comportamiento por defecto de ELF.

Se puede desactivar con `LD_BIND_NOW=1` o con el flag de enlazado `-z now`; en ese caso todas las entradas se resuelven al arrancar. Muchos binarios endurecidos lo hacen para que la GOT sea de solo lectura (**RELRO completo**), lo que impide que un atacante la sobrescriba.

> **Aviso — la GOT escribible es un objetivo.** Si la GOT está en una página escribible y un fallo permite escribir en ella, cambiar una entrada convierte la siguiente llamada a `printf` en un salto a código arbitrario. Se detecta con `readelf -l` buscando un segmento `GNU_RELRO` y comprobando `BIND_NOW`. Se mitiga con `-z now -z relro`.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué diferencia hay entre `-z lazy` y `-z now` en el momento en que se escribe la GOT?</summary>

Con &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;-z lazy&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt; se escribe en la primera llamada; con &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;-z now&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt; se escribe al arrancar, antes de &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;main&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;.

</details>

## Paso 6 — La IAT: el mismo problema en Windows

```bash
objdump -p args.exe | sed -n '/The Import Tables/,+12p'
```

**Antes de ejecutarlo.** Un PE necesita llamar a `KERNEL32.dll`. ¿Dónde guarda las direcciones?

**Qué deberías ver.**

```text
The Import Tables (interpreted .idata section contents)
 vma:            Hint    Time      Forward  DLL       First
                 Table   Stamp     Chain    Name      Thunk
 0000d000        0000d040 00000000 00000000 0000d62c 0000d1c8

        DLL Name: KERNEL32.dll
        vma:     Ordinal  Hint  Member-Name  Bound-To
        0000d1c8  <none>  0124  DeleteCriticalSection
        0000d1d0  <none>  014a  EnterCriticalSection
        0000d1d8  <none>  0283  GetLastError
```

Esa tabla es la **IAT** (*Import Address Table*). Cada entrada es un puntero a la función importada, y el cargador de Windows la rellena al cargar el proceso. Es el equivalente exacto de la GOT.

La diferencia está en **cuándo** y **cómo** se rellena. Windows no usa *lazy binding* por defecto: resuelve todas las importaciones al arrancar, recorriendo la IAT y escribiendo las direcciones. Tampoco hay un trampolín por función como la PLT: el código llama directamente a `[iat_entry]`, un `call` indirecto a través de la tabla.

| Concepto | ELF (Linux) | PE (Windows) |
|---|---|---|
| Tabla de direcciones | GOT (`.got.plt`) | IAT (`.idata`) |
| Trampolín de llamada | PLT | No existe |
| Resolución | Perezosa por defecto (`lazy`) | Al cargar (`eager`) |
| Resolución explícita | `dlsym` | `GetProcAddress` |
| Sección de imports | `.rela.plt` + `.dynsym` | `.idata` |

Las dos tablas resuelven el mismo problema: llamar a código cuya dirección no se conoce al compilar. Y las dos son objetivos clásicos de explotación, por la misma razón: si se puede escribir en ellas, se puede redirigir una llamada legítima a código propio sin tocar el ejecutable original.

<details class="checkpoint">
<summary>Checkpoint: ¿Por qué en Windows no hace falta un `push` de índice antes de resolver, como en la PLT?</summary>

Porque el cargador conoce todas las direcciones al arrancar y las escribe en la IAT; no hace falta resolver en la primera llamada.

</details>

## Lo que acabas de aprender

Un binario no contiene las direcciones de las funciones de sus bibliotecas: contiene huecos y una tabla. En ELF, la PLT es el trampolín y la GOT el hueco; el cargador rellena la GOT la primera vez que se llama a cada función, salvo que se enlace con `-z now`. En PE, la IAT es la tabla y se rellena al cargar el proceso.

Ese mecanismo explica por qué `printf` aparece como `printf@plt` en un listado, por qué la GOT es un objetivo de escritura, y por qué dos binarios del mismo fuente pueden tener secciones distintas según cómo se enlacen.

## Ejercicios

1. Compila `calc` con `-z now -z relro` y comprueba con `readelf -l` que aparece `GNU_RELRO`.
2. Localiza en `objdump -d` el `call` a `printf@plt` y anota las tres instrucciones que ejecuta la primera vez.
3. En `args.exe`, busca la entrada de `VirtualProtect` en la IAT y explica por qué un malware la importaría.

## Para profundizar

- `man 5 elf`, `man 8 ld.so`, `man 3 dlsym`.
- System V ABI, §5 (program loading) y §6 (dynamic linking).
- Microsoft Learn, «PE Format» (sección `.idata` y *import address table*).
- Página de descargas del laboratorio: [código fuente](../labs/calc.md).

## Fuentes

- System V ABI, AMD64 Supplement, §5 y §6.
- Tool Interface Standard (TIS) ELF Specification.
- Microsoft, *PE Format*, documentación pública.
- Salidas capturadas con binutils 2.44 y GDB 16.3 sobre `labs/calc`.
