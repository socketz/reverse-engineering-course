# Protecciones: ASLR, PIE, NX, canario y Fortify

**Nivel:** intermedio · **Duración:** 3 h · **Prerrequisitos:** 01/03, 04/03, 04/06

```text
$ ./protections.sh calc calc_pie calc_execstack calc_canary calc_fort
calc             tipo=EXEC  pila=RW   canario=0 fortify=0 bind_now=0
calc_pie         tipo=DYN   pila=RW   canario=0 fortify=0 bind_now=0
calc_execstack   tipo=EXEC  pila=RWE  canario=0 fortify=0 bind_now=0
calc_canary      tipo=EXEC  pila=RW   canario=1 fortify=0 bind_now=0
calc_fort        tipo=DYN   pila=RW   canario=0 fortify=2 bind_now=0
```

Cinco binarios del mismo fuente, cinco combinaciones de protecciones. Cada línea es una decisión de compilación que cambia lo que un desbordamiento puede hacer. Esta página mide las cinco con `readelf`, `nm` y `gdb`, y explica qué ataque bloquea cada una.

## Qué vas a saber hacer

- Comprobar si un binario es PIE, si la pila es ejecutable y si tiene canario.
- Ver el canario en `fs:0x28` y entender por qué termina en `00`.
- Explicar qué hace ASLR y qué no.
- Reconocer Fortify por sus símbolos `__printf_chk`.
- Resumir las protecciones de un binario con un script propio.

## Los artefactos

`labs/calc/protections.sh` resume las protecciones de uno o varios binarios. Los binarios se generan desde `calc.c`:

```bash
cd labs/calc
gcc -O0 -g -no-pie -fno-pie calc.c -o calc
gcc -O0 -g -fPIE -pie calc.c -o calc_pie
gcc -O0 -g -z execstack -no-pie -fno-pie calc.c -o calc_execstack
gcc -O0 -g -fstack-protector-all -no-pie -fno-pie calc.c -o calc_canary
gcc -O2 -g -D_FORTIFY_SOURCE=2 -fstack-protector-strong -fPIE -pie calc.c -o calc_fort
./protections.sh calc calc_pie calc_execstack calc_canary calc_fort
```

El script completo está en [assets/codigo/protections.sh](../assets/codigo/protections.sh) y se puede ejecutar sobre cualquier binario ELF.

## Paso 1 — ASLR: direcciones que cambian

```bash
./maps | grep -E "heap|pila"
./maps | grep -E "heap|pila"
cat /proc/sys/kernel/randomize_va_space
```

**Antes de ejecutarlo.** `maps` imprime la dirección del montón y de una variable local. ¿Son iguales en dos ejecuciones?

**Qué deberías ver.**

```text
heap      0x29d732a0
pila      0x7ffc8563e1dc
heap      0x178bd2a0
pila      0x7ffda71b4d8c
2
```

No. El montón y la pila cambian en cada ejecución porque el kernel aleatoriza la base de las regiones: eso es **ASLR**. El valor 2 en `randomize_va_space` significa aleatorización completa (pila, montón, bibliotecas y, si es PIE, el ejecutable).

La dirección de `main` no cambia en `maps` porque `calc` no es PIE: su código está en una dirección fija `0x401196`. ASLR no protege lo que no es reubicable. Para desactivarlo se usa `setarch -R` o escribir 0 en el fichero, pero en un contenedor sin `CAP_SYS_ADMIN` puede fallar con `Operation not permitted`: es lo que ocurre aquí, y por eso el laboratorio compara ejecuciones en vez de desactivarlo.

El número de bits que se aleatorizan importa: en x86-64 la pila usa unos 22 bits de entropía y las bibliotecas unos 28, así que adivinar una dirección a ciegas es caro pero no imposible en procesos que se relanzan muchas veces. Por eso un ataque con ASLR suele necesitar una fuga de direcciones o un proceso que no muera al fallar, como un servidor que atiende peticiones.

<details class="checkpoint">
<summary>Checkpoint: ¿Por qué la dirección de `main` no cambia entre las dos ejecuciones?</summary>

Porque &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;calc&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt; no es PIE: su código se carga en una dirección fija y ASLR no lo mueve.

</details>

## Paso 2 — PIE: el ejecutable reubicable

```bash
readelf -h ./calc | grep Type
readelf -h ./calc_pie | grep Type
```

**Antes de ejecutarlo.** Un ejecutable normal se carga en una dirección fija. ¿Qué tipo tiene uno reubicable?

**Qué deberías ver.**

```text
  Type:                              EXEC (Executable file)
  Type:                              DYN (Position-Independent Executable file)
```

`EXEC` es un binario de dirección fija; `DYN` es un PIE, que se puede cargar en cualquier base y por tanto entra en el ASLR. La diferencia práctica: en un `EXEC` la dirección de una función es constante (`0x401196`), y un exploit puede saltar a ella sin filtrar nada; en un PIE hay que filtrar una dirección primero.

Compilar con `-fPIE -pie` es lo que hace `gcc` por defecto en muchas distribuciones. En el laboratorio `calc` se compila con `-no-pie` a propósito, para que las direcciones del listado sean estables mientras se aprende; en el resto del curso se indica cuándo hace falta PIE.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué información necesita un exploit para saltar a una función en un binario PIE?</summary>

Una dirección de una función o de la base del binario, obtenida con una fuga.

</details>

## Paso 3 — NX: la pila no se ejecuta

```bash
readelf -l ./calc | grep -A1 GNU_STACK | tail -1
readelf -l ./calc_execstack | grep -A1 GNU_STACK | tail -1
```

**Antes de ejecutarlo.** Si la pila es ejecutable, un desbordamiento puede poner código en ella y saltar. ¿Cómo se ve eso en las cabeceras?

**Qué deberías ver.**

```text
                 0x0000000000000000 0x0000000000000000  RW     0x10
                 0x0000000000000000 0x0000000000000000  RWE    0x10
```

`RW` es la pila normal: lectura y escritura, sin ejecución. `RWE` es el resultado de `-z execstack`: lectura, escritura y ejecución. La protección se llama **NX** (No-eXecute) en la CPU y **DEP** en Windows; el kernel marca las páginas de pila y montón como no ejecutables.

Con NX, un shellcode en la pila provoca un fallo de segmento al saltar a él. Por eso los exploits modernos usan ROP: en vez de ejecutar código propio, encadenan fragmentos de código existente. El taller T4 muestra el otro lado: un cargador que marca una página como ejecutable con `mprotect`, que es lo que hace un JIT o un packer.

<details class="checkpoint">
<summary>Checkpoint: ¿Por qué un shellcode en la pila falla con NX y uno en `.text` no?</summary>

Porque la pila está marcada como no ejecutable; en &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;.text&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt; sí lo es, y ahí es donde vive el código legítimo que ROP reutiliza.

</details>

## Paso 4 — El canario

```bash
nm -D ./calc_canary | grep stack_chk_fail
gdb -q -batch -ex start -ex 'p/x *(unsigned long*)($fs_base+0x28)' ./calc_canary 2>&1 | tail -1
gdb -q -batch -ex start -ex 'p/x *(unsigned long*)($fs_base+0x28)' ./calc_canary 2>&1 | tail -1
```

**Antes de ejecutarlo.** Con `-fstack-protector-all`, el compilador añade un valor antes de la dirección de retorno. ¿Dónde se guarda y cómo es?

**Qué deberías ver.**

```text
                 U __stack_chk_fail@GLIBC_2.4
$1 = 0x57b948683a458600
$1 = 0x95878b1d3d24b900
```

El símbolo `__stack_chk_fail` es la función que se llama si el canario no coincide. El valor se lee en `fs:0x28` (TLS, 04/02) y **termina en `00`**: el byte nulo es deliberado, para que una copia de cadena que se detenga en el nulo no lo sobrescriba entero. Y cambia en cada ejecución, porque se genera al arrancar el proceso.

El canario detecta el desbordamiento, no lo impide: si se sobrescribe, el programa aborta con `*** stack smashing detected ***` antes de volver. Un atacante que conozca el valor por una fuga puede escribir el canario correcto en su carga y saltarse la comprobación sin que el programa se entere de nada.

<details class="checkpoint">
<summary>Checkpoint: ¿Por qué el byte menos significativo del canario es siempre cero?</summary>

Para que una copia de cadena que se detenga en el nulo no lo sobrescriba por completo.

</details>

## Paso 5 — Fortify

```bash
nm -D ./calc_fort | grep -E "printf_chk|stack_chk"
```

**Antes de ejecutarlo.** `-D_FORTIFY_SOURCE=2` cambia las llamadas a funciones de libc por versiones comprobadas. ¿Cómo se ven?

**Qué deberías ver.**

```text
                 U __fprintf_chk@GLIBC_2.3.4
                 U __printf_chk@GLIBC_2.3.4
```

`printf` se convierte en `__printf_chk`, que recibe un parámetro extra con el tamaño del búfer y aborta si el formato escribe más. Fortify solo actúa con optimización (`-O2`) y sobre funciones conocidas; no protege una copia manual con un bucle.

En un binario real, ver `__printf_chk`, `__memcpy_chk` o `__strcpy_chk` indica que se compiló con Fortify. Su ausencia no prueba que no haya protección, porque el código puede no usar esas funciones.

<details class="checkpoint">
<summary>Checkpoint: ¿Por qué Fortify necesita optimización para funcionar?</summary>

Porque necesita conocer el tamaño de los objetos en tiempo de compilación, y eso solo lo sabe el optimizador.

</details>

## Paso 6 — El resumen

```bash
./protections.sh calc calc_pie calc_execstack calc_canary calc_fort
```

**Antes de ejecutarlo.** ¿Qué binario tiene más protecciones y cuál menos?

**Qué deberías ver.**

```text
calc             tipo=EXEC  pila=RW   canario=0 fortify=0 bind_now=0
calc_pie         tipo=DYN   pila=RW   canario=0 fortify=0 bind_now=0
calc_execstack   tipo=EXEC  pila=RWE  canario=0 fortify=0 bind_now=0
calc_canary      tipo=EXEC  pila=RW   canario=1 fortify=0 bind_now=0
calc_fort        tipo=DYN   pila=RW   canario=0 fortify=2 bind_now=0
```

`calc` es el menos protegido de los cinco: sin PIE, sin canario y sin Fortify, que es justo lo que se necesita para que las direcciones del listado sean estables en los primeros módulos. `calc_execstack` es todavía peor que todos los anteriores: además de todo eso permite ejecutar la pila directamente sin ningún límite. `calc_fort` tiene PIE y Fortify, pero no canario porque `calc.c` no tiene ningún array local que lo necesite aunque se pida `-fstack-protector-strong`.

Ninguno tiene `bind_now`: el RELRO es parcial. Ese es el resumen que se hace de un binario antes de decidir por dónde atacarlo, y es lo que herramientas como `checksec` automatizan.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué protección falta en todos los binarios del ejemplo y cómo se activaría?</summary>

<code>bind_now</code> (RELRO total); se activa con <code>-Wl,-z,now</code>.

</details>

## Lo que acabas de aprender

Las protecciones son decisiones de compilación y de sistema: PIE y ASLR mueven las direcciones, NX impide ejecutar datos, el canario detecta desbordamientos de pila, Fortify comprueba tamaños en libc y RELRO protege la GOT. Ninguna es infalible por separado; juntas encarecen la explotación, y por eso un binario moderno las lleva casi todas activadas por defecto.

En Windows los nombres son otros: DEP (NX), ASLR, `/GS` (canario), CFG (Control Flow Guard) y SafeSEH. El análisis empieza igual: mirar qué tiene activado el binario antes de suponer qué se puede hacer con él.

Y hay una protección que no se ve en las cabeceras: la que impone el sistema en tiempo de ejecución, como el `mprotect` que aplica RELRO, el `seccomp` que filtra syscalls o las políticas de SELinux y AppArmor. Un binario puede estar compilado sin PIE y aun así correr en un entorno donde un exploit no llega a ejecutarse porque el filtro de syscalls lo mata antes.

## Ejercicios

1. Compila `calc` con `-fstack-protector-all` y comprueba con `gdb` que el canario aparece en la pila de `main`.
2. Añade a `protections.sh` una columna para RELRO total (`-Wl,-z,now`).
3. Explica por qué `calc_fort` no tiene canario aunque se pidió `-fstack-protector-strong`.

## Para profundizar

- `man 1 gcc`, `man 5 elf`, `man 7 random`.
- [PLT, GOT e IAT](../01-binarios/05-elf.md) y [Carga de binarios](06-carga-de-binarios.md).
- Taller T4 para `mprotect` y memoria ejecutable.

## Fuentes

- `elf(5)`, `gcc(1)`, `random(7)`.
- Salidas capturadas con GCC 14.2.0 y GDB 16.3 sobre `labs/calc`.
