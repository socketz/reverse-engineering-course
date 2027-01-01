# eBPF: programas que el kernel verifica

**Nivel:** avanzado · **Duración:** 3 h · **Prerrequisitos:** 12/01, 12/03

```text
$ clang -O2 -target bpf -c bpf_demo.c -o bpf_demo.o
$ file bpf_demo.o
bpf_demo.o: ELF 64-bit LSB relocatable, eBPF, version 1 (SYSV), not stripped
$ llvm-objdump -d --no-show-raw-insn bpf_demo.o | sed -n '4,14p'
Disassembly of section socket:

0000000000000000 <filtro>:
       0:	r7 = r1
       1:	r6 = 0x0
       2:	*(u32 *)(r10 - 0x4) = r6
       3:	r2 = r10
       4:	r2 += -0x4
       5:	r1 = 0x0 ll
       7:	call 0x1
       8:	if r0 == 0x0 goto +0x7 <filtro+0x80>
       9:	r1 = *(u32 *)(r0 + 0x0)
```

eBPF es un conjunto de instrucciones propio dentro del kernel, con un **verificador** que rechaza lo que no puede garantizar. Esta página compila un programa BPF mínimo (`labs/kernel/bpf_demo.c`) con `clang -target bpf`, lo desensambla con `llvm-objdump` y explica qué mira el verificador antes de dejarlo ejecutar.

> **Aviso — carga no verificada en este contenedor.** No hay `CAP_BPF` ni `bpftool`: el objeto se compila y se analiza, pero `bpftool prog load` se rechaza. La carga y el volcado del programa traducido (`xlated`) se hacen en tu VM; los comandos van marcados como pendientes.

## Qué vas a saber hacer

- Compilar un programa BPF a un ELF `EM_BPF`.
- Leer sus secciones (`socket`, `maps`, `license`).
- Reconocer la llamada a un helper y la relocación del mapa.
- Enumerar lo que el verificador acepta y rechaza.
- Explicar qué puede hacer un programa BPF que un LKM no puede permitirse.

## Paso 1 — Compilar a BPF

```bash
cd labs/kernel
clang -O2 -target bpf -c bpf_demo.c -o bpf_demo.o
file bpf_demo.o
llvm-readelf -h bpf_demo.o | grep -E "Type|Machine"
```

**Antes de ejecutarlo.** El fuente define un filtro de socket que incrementa un contador en un mapa y deja pasar los paquetes de más de 64 bytes. ¿Qué tipo de ELF sale?

**Qué deberías ver.**

```text
bpf_demo.o: ELF 64-bit LSB relocatable, eBPF, version 1 (SYSV), not stripped
  Type:                              REL (Relocatable file)
  Machine:                           EM_BPF
```

Un ELF relocatable con máquina `EM_BPF`: no es x86-64, es el conjunto de instrucciones de 64 bits de BPF, con sus propios registros `r0`–`r10` y sus propias reglas de llamada. El compilador lo genera desde C con `-target bpf`, sin bibliotecas ni `libbpf`.

Ese objeto no se ejecuta con el cargador de Linux: lo carga el kernel a través de la llamada `bpf()` y lo pasa antes por el verificador, que es lo que lo hace seguro por construcción.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué máquina declara el ELF y quién lo carga?</summary>

<code>EM_BPF</code>, relocatable; lo carga el kernel con la llamada <code>bpf()</code>.

</details>

## Paso 2 — Las secciones

```bash
llvm-readelf -S bpf_demo.o | grep -E "socket|maps|license"
llvm-readelf -s bpf_demo.o | grep -E "filtro|contador|licencia"
```

**Antes de ejecutarlo.** El fuente tiene un programa (`SEC("socket")`), un mapa (`SEC("maps")`) y la licencia. ¿En qué secciones caen?

**Qué deberías ver.**

```text
  [ 3] socket            PROGBITS        0000000000000000 000040 000090 00  AX  0   0  8
  [ 4] .relsocket        REL             0000000000000000 000160 000010 10   I  8   3  8
  [ 5] maps              PROGBITS        0000000000000000 0000d0 000010 00  WA  0   0  4
  [ 6] license           PROGBITS        0000000000000000 0000e0 000004 00  WA  0   0  1
     2: 0000000000000000   144 FUNC    GLOBAL DEFAULT     3 filtro
     3: 0000000000000000    16 OBJECT  GLOBAL DEFAULT     5 contador
     4: 0000000000000000     4 OBJECT  GLOBAL DEFAULT     6 _licencia
```

`filtro` ocupa 144 bytes en la sección `socket`, es decir exactamente 18 instrucciones de 8 bytes cada una; `contador` son 16 bytes en `maps` (la definición del mapa, no el mapa) y `_licencia` son 4 bytes (`GPL\0`) en `license`.

El nombre de la sección es lo que le dice al cargador qué tipo de programa es y qué helpers puede llamar: `socket` es un filtro de socket; `kprobe`, `xdp` o `tracepoint` serían otros.

<details class="checkpoint">
<summary>Checkpoint: ¿Cómo sabe el cargador que el programa es un filtro de socket?</summary>

Por el nombre de la sección donde está el programa.

</details>

## Paso 3 — El programa, instrucción a instrucción

```bash
llvm-objdump -d --no-show-raw-insn bpf_demo.o | sed -n '4,26p'
```

**Antes de ejecutarlo.** El programa guarda una clave en la pila, llama a `bpf_map_lookup_elem`, comprueba el resultado y suma 1. ¿Cuántas instrucciones salen?

**Qué deberías ver.**

```text
0000000000000000 <filtro>:
       0:	r7 = r1
       1:	r6 = 0x0
       2:	*(u32 *)(r10 - 0x4) = r6
       3:	r2 = r10
       4:	r2 += -0x4
       5:	r1 = 0x0 ll
       7:	call 0x1
       8:	if r0 == 0x0 goto +0x7 <filtro+0x80>
       9:	r1 = *(u32 *)(r0 + 0x0)
      10:	r1 += 0x1
      11:	*(u32 *)(r0 + 0x0) = r1
      12:	r1 = *(u32 *)(r7 + 0x0)
      13:	r6 = 0x1
      14:	if r1 > 0x40 goto +0x1 <filtro+0x80>
      15:	r6 = 0x0
      16:	r0 = r6
      17:	exit
```

Dieciocho instrucciones y ninguna instrucción de más de las necesarias. `r1` es el contexto (`skb`) y se guarda en `r7`; la clave `0` se escribe en la pila (`r10 - 4`); `r2` apunta a la clave y `r1` al mapa; `call 0x1` es `bpf_map_lookup_elem`. Si devuelve `NULL` (`r0 == 0`) salta al final; si no, incrementa el valor y compara `skb->len` con `0x40` (64).

Sin bucles, sin llamadas arbitrarias y con la pila acotada a unos cientos de bytes: eso es lo que el verificador necesita para poder demostrar que el programa termina en todos los caminos.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué helper llama `call 0x1` y qué comprueba la instrucción 8?</summary>

<code>bpf_map_lookup_elem</code>; comprueba que el resultado no sea <code>NULL</code> antes de usarlo.

</details>

## Paso 4 — La relocación del mapa

```bash
llvm-readelf -r bpf_demo.o
```

**Antes de ejecutarlo.** El programa usa `contador`, pero el objeto no sabe qué descriptor tendrá el mapa al cargarse. ¿Cómo se resuelve?

**Qué deberías ver.**

```text
Relocation section '.relsocket' at offset 0x160 contains 1 entries:
    Offset             Info             Type               Symbol's Value  Symbol's Name
0000000000000028  0000000300000001 R_BPF_64_64            0000000000000000 contador
```

Una única relocación `R_BPF_64_64` en el offset `0x28` (la instrucción 5, `r1 = 0x0 ll`) contra el símbolo `contador`, que es el único mapa que usa el programa. El cargador la rellena con el descriptor del mapa cuando lo crea.

Es el mismo mecanismo que las relocaciones del `.ko` de 12/01: el código no conoce direcciones y quien enlaza, en este caso el cargador de BPF, las pone.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué instrucción toca la relocación y con qué se rellena?</summary>

La instrucción 5 (&amp;amp;amp;amp;lt;code&amp;amp;amp;amp;gt;r1 = 0x0 ll&amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;gt;), con el descriptor del mapa.

</details>

## Paso 5 — Lo que mira el verificador

```bash
python3 -c "
for x in ['el programa termina (bucles acotados)',
          'todos los accesos a memoria son validos y acotados',
          'solo llama a helpers permitidos para su tipo',
          'la pila esta dentro de 512 bytes',
          'no hay punteros a datos del kernel sin comprobar',
          'licencia compatible con los helpers que usa']:
    print('-', x)"
```

**Antes de ejecutarlo.** El verificador no ejecuta el programa: lo analiza. ¿Qué tiene que demostrar?

**Qué deberías ver.**

```text
- el programa termina (bucles acotados)
- todos los accesos a memoria son validos y acotados
- solo llama a helpers permitidos para su tipo
- la pila esta dentro de 512 bytes
- no hay punteros a datos del kernel sin comprobar
- licencia compatible con los helpers que usa
```

El verificador recorre todos los caminos posibles del programa y rechaza el objeto si alguno puede salirse de lo permitido, aunque sea en un caso imposible de alcanzar. Por eso un BPF no puede hacer un bucle infinito ni leer memoria arbitraria: no es una convención, es una condición de carga.

Si el programa usa un helper que exige GPL, la sección `license` tiene que decir `GPL`; si no, el verificador lo rechaza al cargarlo y explica el motivo en el log completo del propio cargador del kernel de Linux.

<details class="checkpoint">
<summary>Checkpoint: ¿Por qué el verificador rechaza un bucle sin cota?</summary>

Porque no puede demostrar que termine; sin cota, el análisis no acaba.

</details>

## Paso 6 — Cargar en tu VM (pendiente de verificar aquí)

```bash
python3 -c "
print('bpftool prog load bpf_demo.o /sys/fs/bpf/filtro type socket')
print('bpftool prog dump xlated name filtro')
print('bpftool map show name contador')
print('bpftool prog dump jited name filtro | head')"
```

**Antes de ejecutarlo.** En una VM con `bpftool` y privilegios, el programa se carga, se traduce y se puede volcar. ¿Qué se ve?

**Qué deberías ver.**

```text
bpftool prog load bpf_demo.o /sys/fs/bpf/filtro type socket
bpftool prog dump xlated name filtro
bpftool map show name contador
bpftool prog dump jited name filtro | head
```

En la VM: `prog load` crea el programa y el mapa a partir del objeto; `dump xlated` muestra las instrucciones reescritas por el verificador; `map show` lista el mapa con su id; `dump jited` muestra el código nativo generado por el JIT. En este contenedor no hay `CAP_BPF` ni `bpftool`, así que esa parte queda pendiente de verificar en tu VM, aunque el objeto ya se ha compilado y desensamblado aquí.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué diferencia hay entre el volcado `xlated` y el `jited`?</summary>

<code>xlated</code> es el programa tras el verificador; <code>jited</code> es el código máquina que genera el JIT.

</details>

## Lo que acabas de aprender

Un programa eBPF es un ELF `EM_BPF` con el programa en una sección con nombre (`socket`, `kprobe`, `xdp`), los mapas en `maps` y la licencia en `license`. El cargador rellena las relocaciones de mapas y el verificador demuestra que el programa termina, no sale de su memoria y solo llama a helpers permitidos.

Frente a un LKM, el BPF no tiene privilegios de kernel: el verificador es la frontera que separa el programa del resto del kernel y la que lo hace cargable sin reiniciar.

## Cómo se corrige

El objeto se comprueba comparando el desensamblado con el fuente: el umbral de 64 aparece como `0x40`, la comprobación de `NULL` como un salto condicional sobre `r0` y el mapa como una relocación `R_BPF_64_64` contra `contador`.

Si la compilación falla con un error de cabecera, es que el fuente depende de `linux/bpf.h`; la versión del laboratorio define los tipos a mano para no necesitar libbpf ni las cabeceras del kernel.

## Ejercicios

1. Cambia el umbral `64` por `128` y localiza el `cmp` en el desensamblado.
2. Quita la comprobación de `NULL` y explica por qué el verificador podría rechazarlo.
3. Añade un segundo mapa y comprueba que aparecen dos relocaciones.

## Para profundizar

- [Anatomía de un módulo del kernel](01-anatomia-lkm.md) y [rootkits](03-rootkits-deteccion.md).
- Documentación del kernel sobre BPF (`Documentation/bpf/`) y de `bpftool`.

## Fuentes

- Salidas capturadas con clang 19.1.7, LLVM 19 y binutils 2.44 sobre `labs/kernel/bpf_demo.c`.
- La carga y el volcado con `bpftool` quedan pendientes de verificar en una VM con `CAP_BPF`.
- Contenido original del curso bajo CC BY-NC-SA 4.0.
