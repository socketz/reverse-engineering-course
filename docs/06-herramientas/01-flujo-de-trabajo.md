# Triaje y flujo: estático, dinámico, verificación

**Nivel:** básico · **Duración:** 3 h · **Prerrequisitos:** 01/07, 02/07, 04/04

```text
$ file calc
calc: ELF 64-bit LSB executable, x86-64, ... with debug_info, not stripped
$ strings -n 6 calc | grep "%"
uso: %s <n>
%d %ld
$ ltrace -e 'atoi+printf' ./calc 5
calc->atoi(...) = 5
calc->printf("%d %ld\n", 8, -2) = 5
```

Un binario desconocido, cinco minutos. Antes de abrir un decompilador o de perder una tarde en el depurador, se mira qué es, qué importa, qué cadenas tiene y qué símbolos conserva. Esta página hace ese triaje sobre `calc`, propone una hipótesis a partir del listado estático y la comprueba con `gdb`, `ltrace` y una ejecución más.

## Qué vas a saber hacer

- Hacer un triaje en cinco minutos con `file`, `sha256sum`, `nm` y `strings`.
- Formular una hipótesis de qué hace un binario antes de ejecutarlo.
- Confirmarla en el listado estático con `objdump`.
- Verla en marcha con `gdb` y con `ltrace`/`strace`.
- Verificarla con una entrada nueva y explicar la discrepancia si la hay.

## El artefacto

`labs/calc/calc` es el binario de siempre, compilado con `-O0 -g -no-pie`. El objetivo es averiguar qué hace sin mirar `calc.c`: solo con el binario.

```bash
cd labs/calc
ls -l calc
```

## Paso 1 — Identidad y forma

```bash
file calc
sha256sum calc
readelf -h calc | grep -E "Type|Machine"
```

**Antes de ejecutarlo.** ¿Qué se quiere saber de un fichero antes de leerlo?

**Qué deberías ver.**

```text
calc: ELF 64-bit LSB executable, x86-64, version 1 (SYSV), dynamically linked, interpreter /lib64/ld-linux-x86-64.so.2, BuildID[sha1]=..., for GNU/Linux 3.2.0, with debug_info, not stripped
9ab485415c85140d2c0f7cffc9b7fc493cf448dede637ac890c74fbb94b83328  calc
  Type:                              EXEC (Executable file)
  Machine:                           Advanced Micro Devices X86-64
```

`file` ya dice cuatro cosas: ELF 64 bits, x86-64, dinámico y **con información de depuración y símbolos** (`not stripped`). Eso significa que el análisis será fácil: hay nombres y líneas. Si dijera `stripped`, habría que reconstruir nombres a mano.

`sha256sum` da la identidad del fichero: dos muestras con el mismo hash son el mismo binario, y es lo que se anota al documentar un análisis. `readelf -h` confirma el tipo: `EXEC` (no PIE) y `Machine` x86-64.

Ese `not stripped` es el hallazgo que cambia el esfuerzo esperado: un binario con símbolos se lee casi como un fuente; uno sin ellos es donde se aplica todo lo de los módulos 01 a 05.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué dice `file` que reduce el trabajo de esta página, y por qué?</summary>

<code>with debug_info, not stripped</code>: hay nombres de funciones y líneas, así que se puede leer como fuente casi.

</details>

## Paso 2 — Dependencias y cadenas

```bash
nm -D calc | grep " U " | head -6
strings -n 6 calc | grep -E "%|uso" | head -5
```

**Antes de ejecutarlo.** ¿Qué funciones de libc importa un programa que lee un número y lo imprime?

**Qué deberías ver.**

```text
                 U __libc_start_main@GLIBC_2.34
                 U atoi@GLIBC_2.2.5
                 U fprintf@GLIBC_2.2.5
                 U printf@GLIBC_2.2.5
uso: %s <n>
%d %ld
```

Cuatro importaciones. `atoi` convierte una cadena en entero, `printf` y `fprintf` escriben con formato, `__libc_start_main` es la CRT. Con eso ya se puede imaginar el esqueleto: toma un argumento, lo convierte con `atoi` y lo imprime con `printf`. No hay `open`, `socket` ni `fopen`: el programa no toca ficheros ni red, y por tanto no hay que perder el tiempo mirando esas capas de red.

Las dos cadenas de formato confirman el `%d %ld`: imprime un `int` y un `long`. Ese `%ld` es una pista de que hay una resta con `long` o un valor de 64 bits.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué función importada indica que el programa lee un número de la línea de comandos?</summary>

<code>atoi</code>.

</details>

## Paso 3 — Símbolos locales

```bash
nm calc | grep -E "suma|resta| main"
```

**Antes de ejecutarlo.** El binario no está stripped. ¿Qué nombres propios conserva?

**Qué deberías ver.**

```text
000000000040115a t resta
0000000000401146 t suma
0000000000401170 T main
```

`suma` y `resta` son funciones estáticas (símbolos `t`, locales), `main` es global (`T`). Sus direcciones están ordenadas: `suma` en `0x401146`, `resta` en `0x40115a`, `main` en `0x401170`. Esa cercanía sugiere que están en el mismo fichero y en el orden del fuente.

Con tres nombres y dos formatos, la hipótesis se puede escribir: `main` lee un número `n`, llama a `suma(n, algo)` y a `resta(n, algo)`, e imprime los dos resultados con `%d %ld`. Lo que falta es saber los valores `algo`: eso lo dice el listado.

<details class="checkpoint">
<summary>Checkpoint: ¿Para qué sirve saber que `suma` es `t` y `main` es `T`?</summary>

La &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;t&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt; indica símbolo local (estático, no exportado) y &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;T&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt; global; con eso se sabe qué podría llamar otro módulo.

</details>

## Paso 4 — Estático: el listado de `main`

```bash
objdump -d -M intel calc | sed -n '/<main>:/,/ret/p' | head -30
```

**Antes de ejecutarlo.** ¿Qué constantes esperas ver en el listado?

**Qué deberías ver.**

```text
  401180:	83 7d dc 01         	cmp    DWORD PTR [rbp-0x24],0x1
  401184:	7f 27               	jg     4011ad <main+0x3d>
  401186:	48 8b 45 d0         	mov    rax,QWORD PTR [rbp-0x30]
  ...
  4011c8:	be 07 00 00 00      	mov    esi,0x7
  4011cd:	48 89 c7            	mov    rdi,rax
  4011d0:	e8 85 ff ff ff      	call   40115a <resta>
  4011d5:	48 89 c3            	mov    rbx,rax
  4011d8:	8b 45 ec            	mov    eax,DWORD PTR [rbp-0x14]
  4011db:	be 03 00 00 00      	mov    esi,0x3
  4011e0:	89 c7               	mov    edi,eax
  4011e2:	e8 5f ff ff ff      	call   401146 <suma>
  4011e7:	48 89 da            	mov    rdx,rbx
  4011ea:	89 c6               	mov    esi,eax
  4011ec:	bf 11 20 40 00      	mov    edi,0x402011
  4011f6:	e8 35 fe ff ff      	call   401030 <printf@plt>
```

El listado muestra la comparación de `argc` con 1, la llamada a `atoi` y, más abajo, las llamadas a `resta` y `suma`. En el `call` a `resta` se carga `esi` con `0x7`; en el `call` a `suma`, con `0x3`. El resultado de `resta` se guarda en `rbx` y se pasa como tercer argumento a `printf` (`rdx`), mientras que el de `suma` va en `esi`. Con eso la hipótesis se completa: imprime `n+3` y `n-7`.

La lectura estática no ejecuta nada: se apoya en el listado y en los símbolos. Y no siempre es concluyente: si el binario no tuviera símbolos, habría que anotar las direcciones a mano y seguir el flujo de los registros.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué constante se pasa a `suma` y cuál a `resta`?</summary>

<code>suma(n, 3)</code> y <code>resta(n, 7)</code>.

</details>

## Paso 5 — Dinámico: `gdb`

```bash
gdb -q -batch -ex "b suma" -ex "run 5" -ex "info registers rdi rsi" -ex "x/i \$pc" -ex "bt 2" ./calc 2>&1 | tail -8
```

**Antes de ejecutarlo.** Si la hipótesis es correcta, al entrar en `suma` los argumentos deben ser 5 y 3. ¿Lo son?

**Qué deberías ver.**

```text
Breakpoint 1, suma (a=5, b=3) at calc.c:4
4	static int suma(int a, int b) { return a + b; }
rdi            0x5                 5
rsi            0x3                 3
=> 0x401150 <suma+10>:	mov    -0x4(%rbp),%edx
#0  suma (a=5, b=3) at calc.c:4
#1  0x00000000004011e7 in main (argc=2, argv=0x7ffe7a520268) at calc.c:13
```

`a=5`, `b=3`: el segundo argumento es 3, como decía el listado. La pila de llamadas (`bt`) confirma que viene de `main`. Y como el binario tiene `-g`, `gdb` muestra incluso el nombre de las variables y el número de línea. Eso es lo que se pierde en un binario stripped.

El aviso `Error disabling address space randomization: Operation not permitted` es del contenedor: no hay permiso para desactivar ASLR, y no afecta al análisis.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué muestra `bt` y por qué importa?</summary>

Qué función llamó a la actual y desde qué línea; confirma que el flujo viene de &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;main&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;.

</details>

## Paso 6 — Biblioteca, syscalls y verificación

```bash
ltrace -e 'atoi+printf' ./calc 5 2>&1 | head -4
```

**Antes de ejecutarlo.** `ltrace` intercepta llamadas a librerías; `strace`, syscalls. ¿Qué se espera en cada una?

**Qué deberías ver.**

```text
calc->atoi(0x7fff49a94aeb, ...) = 5
calc->printf("%d %ld\n", 8, -2)                  = 5
8 -2
```

`ltrace` confirma que `atoi` devolvió 5 y que `printf` recibió `8` y `-2` con el formato `%d %ld`. El 8 es `5+3` y el -2 es `5-7`, justo lo que decía la hipótesis. La primera línea muestra la dirección del argumento en vez del texto porque `ltrace` a veces no resuelve la cadena en el primer argumento; el valor de retorno sí es correcto.

La verificación final es la ejecución con una entrada que no se usó:

```bash
./calc 10
./calc 0
```

**Qué deberías ver.**

```text
13 3
3 -7
```

`10+3 = 13` y `10-7 = 3`; `0+3 = 3` y `0-7 = -7`. La hipótesis se sostiene con entradas nuevas, no solo con la que se miró. Si no se sostuviera, habría que volver al listado: quizá el 3 o el 7 dependen de otro argumento, o quizá hay un camino que no se ejecutó con `5`.

`strace -e trace=write ./calc 5` muestra algo más que el `printf`: el `write(1, "8 -2\n", 5)` de libc. La diferencia entre `ltrace` y `strace` es la capa que se mira: una función de biblioteca o una syscall.

<details class="checkpoint">
<summary>Checkpoint: ¿Por qué se verifica con una entrada nueva en vez de con `./calc 5`?</summary>

Porque una predicción con una entrada no usada comprueba que la regla deducida es general y no una casualidad de esa ejecución.

</details>

## Lo que acabas de aprender

El flujo tiene cuatro estaciones y no se salta ninguna. Identidad (`file`, `sha256sum`), dependencias y cadenas (`nm -D`, `strings`), lectura estática (`objdump`, símbolos) y observación dinámica (`gdb`, `ltrace`, `strace`). La verificación con una entrada nueva cierra el círculo: una hipótesis que solo se cumple con la entrada con la que se construyó no es una hipótesis, es una coincidencia.

Ese orden importa: si se empieza por el depurador sin triaje, se pierde tiempo en funciones irrelevantes; si se empieza por el decompilado sin comprobar, se documenta una hipótesis que nadie ha verificado. Y si el triaje dice que el binario no tiene símbolos, el mismo flujo sigue valiendo con más trabajo en el paso estático.

## Ejercicios

1. Haz el mismo triaje sobre `insn` y anota qué importa y qué cadenas tiene.
2. Cambia el argumento a `-3` en `calc` y predice la salida antes de ejecutarlo.
3. Compila `calc.c` con `strip` y repite el triaje: ¿qué se pierde y qué queda?

## Para profundizar

- [Herramientas del módulo 01](../01-binarios/07-compilacion.md) para `strip`, `nm` y secciones.
- `man 1 gdb`, `man 1 ltrace`, `man 1 strace`.
- Módulo 07 para llevar este flujo a crackmes y retos.

## Fuentes

- Salidas capturadas con GCC 14.2.0, binutils, GDB 16.3, ltrace y strace 6.13 sobre `labs/calc/calc`.
- Manual de `gdb` y de `ltrace`.
