# El flujo completo sobre un binario sin símbolos

**Nivel:** intermedio · **Duración:** 4 h · **Prerrequisitos:** 06/01, 02/07

```text
$ file calc_strip
calc_strip: ELF 64-bit LSB executable, x86-64, ... stripped
$ nm calc_strip
nm: calc_strip: no symbols
$ objdump -d -M intel calc_strip | sed -n '/401060:/,/hlt/p' | tail -2
  401074:	48 c7 c7 70 11 40 00 	mov    rdi,0x401170
  40107b:	ff 15 57 2f 00 00 	call   QWORD PTR [rip+0x2f57]  # 403fd8
```

El mismo `calc`, pero sin nombres ni DWARF: `strip --strip-all` deja 14.416 bytes en vez de 18.736. El flujo de 06/01 se sigue aplicando, solo que hay que encontrar `main` y las funciones a mano. Esta página lo recorre de principio a fin y comprueba que el comportamiento es exactamente el mismo.

## Qué vas a saber hacer

- Repetir el triaje sobre un binario stripped.
- Encontrar `main` a partir del punto de entrada.
- Identificar funciones por su lista de instrucciones, no por su nombre.
- Poner breakpoints por dirección en `gdb`.
- Verificar que la reconstrucción es correcta con una entrada nueva.

## El artefacto

```bash
cd labs/calc
cp calc calc_strip
strip --strip-all calc_strip
./calc_strip 5
```

Salida:

```text
8 -2
```

## Paso 1 — Qué se pierde con `strip`

```bash
file calc_strip
nm calc_strip
ls -l calc calc_strip | awk '{print $5, $9}'
strings -n 6 calc_strip | grep -E "%d|uso"
```

**Antes de ejecutarlo.** `strip --strip-all` quita la tabla de símbolos. ¿Qué queda?

**Qué deberías ver.**

```text
calc_strip: ELF 64-bit LSB executable, x86-64, version 1 (SYSV), dynamically linked, interpreter /lib64/ld-linux-x86-64.so.2, ..., stripped
nm: calc_strip: no symbols
18736 calc
14416 calc_strip
uso: %s <n>
%d %ld
```

`file` ahora dice `stripped`. `nm` no encuentra símbolos. El fichero pierde 4.320 bytes: la tabla `.symtab` y las secciones `.debug_*` / `.strtab` de nombres. Pero las cadenas de `.rodata` siguen, porque el programa las necesita; y las importaciones (`atoi`, `printf`) siguen en `.dynsym`, porque el cargador las necesita.

Eso es todo lo que se pierde: nombres de funciones y líneas. El código, las cadenas y las llamadas a libc están intactos. Por eso el análisis sigue siendo posible, solo cuesta más.

<details class="checkpoint">
<summary>Checkpoint: ¿Por qué `atoi` sigue apareciendo en `nm -D calc_strip` aunque `nm` no vea ningún símbolo?</summary>

Porque &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;.dynsym&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt; se conserva: el cargador dinámico necesita resolver las funciones importadas.

</details>

## Paso 2 — Encontrar `main` desde el punto de entrada

```bash
readelf -h calc_strip | grep Entry
objdump -d -M intel calc_strip | sed -n '/401060:/,/hlt/p' | tail -4
```

**Antes de ejecutarlo.** Sin `main` en la tabla de símbolos, ¿cómo se llega a él?

**Qué deberías ver.**

```text
  Entry point address:               0x401060
  401072:	31 c9               	xor    ecx,ecx
  401074:	48 c7 c7 70 11 40 00 	mov    rdi,0x401170
  40107b:	ff 15 57 2f 00 00 	call   QWORD PTR [rip+0x2f57]  # 403fd8
```

El punto de entrada `0x401060` es `_start`, que el enlazador conserva porque `readelf -h` lo necesita. Ese código es el mismo de siempre: prepara argumentos y llama a `__libc_start_main` con `rdi = 0x401170`. Ese valor es la dirección de `main`.

La única diferencia con 06/01 es que el `call` ya no lleva nombre (`__libc_start_main@plt` desaparece porque el enlazador no tiene símbolo para la PLT), pero la entrada `0x403fd8` de la IAT sí conserva el nombre importado. Se puede comprobar con `objdump -R calc_strip | grep libc_start`.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué registro lleva la dirección de `main` antes de llamar a `__libc_start_main`?</summary>

<code>rdi</code>.

</details>

## Paso 3 — `main` en el listado

```bash
objdump -d -M intel calc_strip | sed -n '/401170:/,/ret/p' | head -12
gdb -q -batch -ex "b *0x401170" -ex "run 5" -ex "info registers rdi rsi" ./calc_strip 2>&1 | tail -4
```

**Antes de ejecutarlo.** La dirección `0x401170` es el comienzo de una función. ¿Cómo se confirma que es `main`?

**Qué deberías ver.**

```text
  401170:	55                  	push   rbp
  401171:	48 89 e5            	mov    rbp,rsp
  401174:	53                  	push   rbx
  401175:	48 83 ec 28         	sub    rsp,0x28
```

```text
rdi            0x2                 2
rsi            0x7fffadaee018      140736107307032
```

En el listado, el prólogo de una función normal. En `gdb`, al parar en esa dirección con `run 5`, `rdi` vale 2: `argc` es 2 porque el programa recibió un argumento, y `rsi` es el puntero a `argv`. Eso confirma que `0x401170` es `main` sin necesidad de símbolos.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué dos registros confirman que `0x401170` es `main` al arrancar el programa?</summary>

Los primeros dos argumentos de &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;main&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;: &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;argc&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt; y &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;argv&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;.

</details>

## Paso 4 — Identificar las funciones llamadas

```bash
objdump -d -M intel calc_strip | grep -E "call.*401(146|15a)"
objdump -d -M intel calc_strip | sed -n '/401146:/,/40115a:/p' | tail -3
objdump -d -M intel calc_strip | sed -n '/401166:/,/401170:/p' | head -3
```

**Antes de ejecutarlo.** `main` llama a dos direcciones. ¿Qué hacen?

**Qué deberías ver.**

```text
  4011d0:	e8 85 ff ff ff      	call   40115a <atoi@plt+0x10a>
  4011e2:	e8 5f ff ff ff      	call   401146 <atoi@plt+0xf6>
```

```text
  401156:	01 d0               	add    eax,edx
```

```text
  401166:	48 8b 45 f8         	mov    rax,QWORD PTR [rbp-0x8]
  40116a:	48 2b 45 f0         	sub    rax,QWORD PTR [rbp-0x10]
```

El `objdump` ya no sabe nombrar las funciones y muestra `atoi@plt+0x10a`, una etiqueta falsa que solo indica cercanía al símbolo más próximo. Pero el contenido es claro: `0x401146` suma dos enteros (`add eax,edx`) y `0x40115a` resta dos `long` (`sub rax,QWORD PTR`). Por el contexto —una llamada con `esi=0x3` y otra con `esi=0x7`— se reconstruyen los nombres: `0x401146` es `suma` y `0x40115a` es `resta`.

Esa reconstrucción se anota en una tabla mientras se analiza: dirección, nombre propuesto, evidencia. Es lo que en un análisis real se llama *formalizar la hipótesis* y evita confundir funciones más adelante.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué instrucción delata que `0x401146` es una suma?</summary>

<code>add eax,edx</code>.

</details>

## Paso 5 — Confirmar en `gdb` con breakpoints por dirección

```bash
gdb -q -batch -ex "b *0x401146" -ex "run 5" -ex "info registers rdi rsi" -ex "x/2i \$pc" ./calc_strip 2>&1 | tail -5
```

**Antes de ejecutarlo.** Si `0x401146` es `suma`, al entrar con `5` los argumentos deben ser 5 y 3.

**Qué deberías ver.**

```text
Breakpoint 1, 0x0000000000401146 in ?? ()
rdi            0x5                 5
rsi            0x3                 3
=> 0x401146:	push   %rbp
   0x401147:	mov    %rsp,%rbp
```

`gdb` muestra `in ?? ()` porque no tiene símbolos, pero los registros son los mismos que en 06/01: `rdi=5`, `rsi=3`. La función es la misma y la hipótesis se confirma.

Ese `in ?? ()` es la señal de que se está depurando a ciegas: todo hay que deducirlo del estado de registros y memoria.

Con símbolos, `gdb` mostraría `suma (a=5, b=3)` y la línea del fuente. Sin ellos, solo registros. Por eso el depurador no sustituye al listado: es una forma de confirmar lo que el listado ya sugiere.

<details class="checkpoint">
<summary>Checkpoint: ¿Por qué `gdb` dice `in ?? ()`?</summary>

Porque el binario no tiene tabla de símbolos ni DWARF.

</details>

## Tabla de reconstrucción

Lo que se escribe mientras se analiza un binario stripped es una tabla así:

| Dirección | Nombre propuesto | Evidencia |
|---|---|---|
| `0x401170` | `main` | `rdi`/`rsi` al arrancar; llamada desde `_start` |
| `0x401146` | `suma` | `add eax,edx`; llamada con `esi=3` |
| `0x40115a` | `resta` | `sub rax,[rbp-0x10]`; llamada con `esi=7` |

Esa tabla es el entregable del análisis estático: no un fuente reconstruido, sino un mapa de direcciones con nombres y la razón de cada nombre. Cuando se pasa al depurador, se usan esas direcciones; cuando se pasa a un decompilador, se renombran las funciones con esos nombres. Sin la tabla, cada herramienta inventa sus propios nombres (`sub_401146`) y el análisis se vuelve incoherente entre pasos.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué evidencia sostiene el nombre `resta` para `0x40115a`?</summary>

Que la reconstrucción corresponde al comportamiento real y no solo a una lectura plausible del listado.

</details>

## Paso 6 — Verificar el comportamiento

```bash
ltrace -e 'atoi+printf' ./calc_strip 5 2>&1 | head -3
./calc_strip 10
./calc_strip 0
```

**Antes de ejecutarlo.** `ltrace` no depende de los símbolos del binario. ¿Qué muestra?

**Qué deberías ver.**

```text
calc_strip->atoi(0x7fff..., ...) = 5
calc_strip->printf("%d %ld\n", 8, -2)                  = 5
8 -2
13 3
3 -7
```

`ltrace` sigue interceptando `atoi` y `printf` porque esas funciones están en la libc y su PLT sigue en `.dynplt`. Y las salidas con `10` y `0` son `13 3` y `3 -7`, exactamente las mismas que con el binario sin strip.

La conclusión del flujo es que el binario stripped se ha reconstruido por completo: `main` en `0x401170`, `suma` en `0x401146`, `resta` en `0x40115a`, y el comportamiento verificado con entradas nuevas. El coste ha sido mayor que en 06/01, pero el método es el mismo.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué se gana verificando con `ltrace` y con dos ejecuciones extra?</summary>

Que en &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;0x40115a&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt; hay &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;sub eax,edx&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt; con el mismo patrón que la suma, y que &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;ltrace&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt; muestra la resta.

</details>

## Qué automatizan las herramientas

Un decompilador como Ghidra o un desensamblador como radare2 hace tres cosas de las que aquí se han hecho a mano. Primero, encuentra las funciones: analiza las llamadas y crea un grafo con una entrada por dirección, y les pone nombres provisionales como `FUN_00401146`. Segundo, resuelve las referencias: asocia las cadenas de `.rodata` a las instrucciones que las cargan, con lo que `"uso: %s <n>"` se ve junto al código que la usa. Tercero, genera un seudocódigo C a partir del listado, que ahorra la lectura de los `mov`/`add` uno a uno.

Ninguna de esas tres cosas sustituye a la tabla: los nombres provisionales siguen siendo provisionales, y un seudocódigo mal tipado puede engañar más que un listado. La ventaja es la velocidad: lo que aquí ha costado una página se hace en minutos, y el analista se concentra en decidir qué significa cada función. Ese es justamente el motivo de que los módulos 01 a 05 vayan antes que el módulo 06 de herramientas básicas de análisis de binarios.

## Lo que acabas de aprender

`strip` quita nombres y líneas, no código. El flujo se adapta: se encuentra `main` siguiendo el punto de entrada hasta `__libc_start_main`, se identifican las funciones por su contenido y por las constantes que las rodean, se confirman los argumentos con `gdb` por dirección y se verifica el comportamiento con entradas nuevas.

Con eso, un binario sin símbolos deja de ser un bloque opaco: es un conjunto de funciones anónimas con unas direcciones, un conjunto de llamadas y un comportamiento que se puede comprobar. Las herramientas de decompilado (Ghidra, x64dbg, radare2) automatizan parte de ese trabajo, pero el método es este.

## Ejercicios

1. Compila `calc.c` con `-O2` y `strip`, y repite los pasos: ¿sigue habiendo `mov esi,0x3`?
2. Busca en `calc_strip` una función que no se haya identificado y propón su nombre con evidencia.
3. Compara `objdump -R calc_strip` con `nm -D calc_strip`: ¿qué símbolos de la IAT aparecen?

## Para profundizar

- [Triaje y flujo](01-flujo-de-trabajo.md) para el caso con símbolos.
- [Compilación](../01-binarios/07-compilacion.md) para qué guarda `strip`.
- `man 1 strip`, `man 5 elf`.

## Fuentes

- Salidas capturadas con binutils, GDB 16.3 y ltrace sobre `labs/calc/calc` y `calc_strip`.
