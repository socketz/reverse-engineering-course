# Llamadas al sistema: la frontera con el kernel

**Nivel:** intermedio · **Duración:** 3 h · **Prerrequisitos:** 04/01, 02/04

```text
openat(AT_FDCWD, "/etc/ld.so.cache", O_RDONLY|O_CLOEXEC) = 3
openat(AT_FDCWD, "/lib/x86_64-linux-gnu/libc.so.6", O_RDONLY|O_CLOEXEC) = 3
write(1, "8 -2\n", 5)                   = 5
```

Tres líneas de `strace` para un programa de dieciséis líneas. El proceso abrió dos ficheros y escribió cinco bytes: eso es todo lo que ha hablado con el kernel. Esta página muestra cómo pedir esas operaciones sin libc, con `syscall()` y con la instrucción `syscall`.

## Qué vas a saber hacer

- Leer una traza `strace` y contar las llamadas de un proceso.
- Explicar qué es un número de servicio y qué registros lo acompañan.
- Invocar una syscall desde C con `syscall()` y desde ensamblador.
- Distinguir la syscall de la función de libc que la envuelve.

## El artefacto

`labs/calc/raw.c` llama a `write` y `getpid` de dos formas: con `syscall()` y con asm inline.

```bash
cd labs/calc
gcc -O0 -g -no-pie -fno-pie -Wall raw.c -o raw
./raw
```

Salida:

```text
hola syscall
write=13 getpid=13230 asm_getpid=13230
```

El fuente está en [assets/codigo/raw.c](../assets/codigo/raw.c).

## Paso 1 — La traza de un programa pequeño

```bash
strace -o /tmp/st.txt -e trace=write,openat ./calc 5 >/dev/null
cat /tmp/st.txt
```

**Antes de ejecutarlo.** `calc` imprime dos enteros. ¿Cuántas llamadas esperas ver?

**Qué deberías ver.**

```text
openat(AT_FDCWD, "/etc/ld.so.cache", O_RDONLY|O_CLOEXEC) = 3
openat(AT_FDCWD, "/lib/x86_64-linux-gnu/libc.so.6", O_RDONLY|O_CLOEXEC) = 3
write(1, "8 -2\n", 5)                   = 5
+++ exited with 0 +++
```

Las dos primeras son del cargador dinámico: busca la libc y la abre. La tercera es el `printf`: escribe cinco bytes en el descriptor 1 (stdout). No hay más porque el programa no hace nada más.

`strace` funciona con `ptrace`: ejecuta el proceso, se detiene en cada entrada y salida de syscall y muestra los argumentos en forma legible. Es la misma técnica que usa un depurador, y por eso un programa puede detectar que está siendo trazado con `ptrace(PTRACE_TRACEME)`.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué proceso abre `/etc/ld.so.cache`: `calc` o el kernel?</summary>

El propio proceso &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;calc&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;, a través del cargador dinámico.

</details>

## Paso 2 — Cuántas llamadas hace un programa

```bash
strace -c -o /tmp/stc.txt ./calc 5 >/dev/null
tail -3 /tmp/stc.txt
sed -n '3,8p' /tmp/stc.txt
```

**Antes de ejecutarlo.** Un programa que imprime dos números, ¿cuántas syscalls hace en total?

**Qué deberías ver.**

```text
 48.03    0.000549         549         1          execve
 16.19    0.000185          23         8           mmap
  6.56    0.000075          25         3        mprotect
100.00    0.001143          32        35         2 total
```

Treinta y cinco llamadas, y solo una es del programa: la `write` del `printf` final. El resto es arranque de la libc: `execve`, ocho `mmap`, `mprotect`, `fstat`, `read` del enlazador. Ese es el «coste fijo» de un binario dinámico.

Un binario estático hace menos llamadas porque no carga libc, pero hace las mismas para lo que el programa pide. Y un `printf` con buffer no escribe en cada llamada: acumula hasta llenar el búfer o hasta que hay un `\n` en modo línea.

Algunas «llamadas» no llegan al kernel: `gettimeofday`, `clock_gettime` y `getcpu` las sirve el **vDSO**, una página de código compartida que el kernel mapea en cada proceso. `strace` no las ve porque no hay cambio de modo. Saber eso evita confundir «no aparece en la traza» con «no se ejecutó».

<details class="checkpoint">
<summary>Checkpoint: ¿Por qué `calc` hace `mmap` si no reserva memoria en su código?</summary>

Porque la libc mapea su código y sus datos al arrancar, y reserva el montón con &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;mmap&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;.

</details>

## Paso 3 — Qué es una llamada al sistema

```bash
grep -n "SYS_getpid" /usr/include/x86_64-linux-gnu/asm/unistd_64.h
```

**Antes de ejecutarlo.** Cada syscall tiene un número. ¿Es el mismo en todas las arquitecturas?

**Qué deberías ver.**

```text
39:#define __NR_getpid                             39
```

39 en x86-64. En i386 es 20, en ARM64 es 172: los números son **por arquitectura**, no globales. Esa es la razón de que los shells de código que llaman a syscalls directamente sean dependientes de la plataforma.

En x86-64 se invoca con la instrucción `syscall`, que salta al manejador `entry_SYSCALL_64` del kernel. El número va en `rax`, y los argumentos en `rdi`, `rsi`, `rdx`, `r10`, `r8`, `r9` (note que `rcx` falta porque `syscall` lo usa para la dirección de retorno). El resultado vuelve en `rax`; un valor negativo entre `-4095` y `-1` es un código de error.

Un ejemplo con la syscall `write` (número 1): `rax=1`, `rdi=1` (stdout), `rsi=dirección del mensaje`, `rdx=longitud`. Al volver, `rax=13`. Si el descriptor no fuera válido, `rax` sería `-9` (`-EBADF`). El kernel no usa `errno`; es la libc la que, al ver un valor en ese rango, lo convierte en `-1` y escribe el código en `errno`. Por eso una syscall directa puede devolver `-EBADF` y una función de libc siempre devuelve `-1`.

<details class="checkpoint">
<summary>Checkpoint: ¿Por qué el cuarto argumento de una syscall va en `r10` y no en `rcx`?</summary>

Porque &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;syscall&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt; guarda en &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;rcx&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt; la dirección de retorno y en &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;r11&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt; los flags, así que el argumento 4 se pasa en &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;r10&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;.

</details>

## Paso 4 — Llamar sin libc

```bash
./raw
```

**Antes de ejecutarlo.** `syscall()` es una función de libc que hace la instrucción por ti. ¿Qué devuelve?

**Qué deberías ver.**

```text
hola syscall
write=13 getpid=13230 asm_getpid=13230
```

Los tres resultados coinciden: `write` escribió 13 bytes, `getpid` devolvió el PID. La diferencia es invisible para el programa y visible en `strace`:

```bash
strace -o /tmp/raw.txt -e trace=write,getpid ./raw >/dev/null
cat /tmp/raw.txt
```

**Qué deberías ver.**

```text
write(1, "hola syscall\n", 13)          = 13
getpid()                                = 13249
getpid()                                = 13249
write(1, "write=13 getpid=13249 asm_getpid"..., 39) = 39
```

Dos `getpid()`: uno de `syscall(SYS_getpid)` y otro del asm. Ambos aparecen igual porque a `strace` le da igual quién los llame. La libc no «hace» la syscall de otra forma: es la misma instrucción, solo que con un envoltorio que traduce el código de error a `errno`.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué ventaja tiene usar `syscall()` en vez de `syscall` en asm?</summary>

Ventaja: es portable y el compilador conoce los clobbers; desventaja: pasa por libc. En asm no hay traducción de errores.

</details>

## Paso 5 — La instrucción desde C

```bash
objdump -d -M intel ./raw | sed -n '/<main>:/,/ret/p' | head -30
```

**Antes de ejecutarlo.** ¿Cómo se ve una llamada a `syscall()` compilada?

**Qué deberías ver.**

```text
  401173:       b8 27 00 00 00        mov    eax,0x27
  401178:       0f 05                 syscall
```

`0x27` = 39, el número de `getpid`. El compilador pone el número en `eax` y emite `syscall`. En el asm inline del fuente se ve igual: `"a"(39)` fija `eax`, y `"=a"(p2)` recibe el resultado. La lista de clobbers (`rcx`, `r11`) avisa al compilador de que la instrucción los destruye.

Esa es la forma que usan los metasploits y los shellcodes: sin libc, sin convenciones de llamada, solo número y registros.

Fíjese en que las dos primeras llamadas, `syscall(SYS_write,...)` y `syscall(SYS_getpid)`, pasan por la PLT y acaban en la libc: el listado muestra `call 401040 <syscall@plt>`. La tercera no: `mov eax,0x27` seguido de `syscall` es la instrucción directa. Esa diferencia es la que se busca cuando se escribe shellcode: una llamada a `syscall@plt` no existe fuera del proceso, porque la dirección depende de dónde se cargue la libc.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué dos registros garantiza el kernel que cambian tras `syscall`?</summary>

<code>rcx</code> (dirección de retorno) y <code>r11</code> (flags).

</details>

## Paso 6 — El equivalente en Windows

```bash
objdump -p calc.exe | grep -m3 -E "DLL Name"
```

**Antes de ejecutarlo.** Un PE importa funciones de DLL. ¿De cuál sale la capa más cercana al kernel?

**Qué deberías ver.**

```text
 DLL Name: KERNEL32.dll
 DLL Name: msvcrt.dll
```

Windows no expone `syscall(number)` a los programas. Las funciones de Win32 llaman a `ntdll!NtWriteFile`, `NtCreateFile`, etc., y esas hacen `syscall` con el número de servicio. El número no está en la DLL: **cambia entre versiones de Windows** y suele estar en el propio stub (`mov eax, imm32; syscall`), así que los exploits y los rootkits suelen resolverlo dinámicamente.

Esa es la diferencia de diseño con Linux: allí el número es un contrato estable por arquitectura; en Windows es un detalle de implementación que se cambia entre builds. Los proyectos que mantienen esas tablas las publican por versión de Windows, y una de las tareas de un reversing de driver es comprobar a qué número corresponde cada `Nt*` en la build analizada. Por eso un cheat que llama directamente a syscalls de Windows (para evadir hooks de `ntdll`) tiene que averiguar el número en tiempo de ejecución, técnica conocida como *direct/indirect syscalls*.

<details class="checkpoint">
<summary>Checkpoint: ¿Por qué un rootkit prefiere llamar a `NtWriteFile` que a `WriteFile`?</summary>

Porque &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;WriteFile&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt; es Win32 y puede estar hooked; &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;NtWriteFile&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt; está más abajo y el hook intermedio se salta.

</details>

## Cómo se lee una traza

Tres preguntas ordenan cualquier `strace`. Primero, qué ficheros se abren y con qué permisos: `openat` con `O_RDONLY`, `O_WRONLY` o `O_CREAT` dice qué intenta leer o escribir. Segundo, qué se escribe y a dónde: los descriptores 0, 1 y 2 son entrada, salida y error; un `socket` o un `connect` delata red. Tercero, qué falla: los errores (`ENOENT`, `EACCES`, `EAGAIN`) muestran intentos que no salieron, y muchas veces ahí está el comportamiento interesante.

Para el análisis de malware conviene además `-f` (seguir hijos y hilos) y `-s 200` (más bytes por cadena). Sin `-f` un proceso que hace `fork` sigue ejecutándose y la traza se corta en el `clone`.

## Lo que acabas de aprender

Una llamada al sistema es la única forma de que un proceso pida algo al kernel: número en `rax`, argumentos en registros, `syscall`. La libc es un envoltorio; `strace` la hace visible, y `syscall()` o asm permiten saltarla.

En reversing, esa frontera es donde se mira el comportamiento de un binario: un malware que no usa libc pero hace `openat`, `read` y `socket`, o un driver que llama a `Nt*` directamente, se ve igual en una traza. Entender los números y los registros es lo que permite leer esa traza.

## Ejercicios

1. Compila `raw.c` con `-static` y compara `strace -c` con el dinámico.
2. Escribe una syscall `write` en asm inline y comprueba que devuelve el número de bytes.
3. Busca en `unistd_64.h` el número de `openat` y compáralo con el de ARM64.

## Para profundizar

- `man 2 syscall`, `man 1 strace`, `syscall(2)`.
- Listado de números por arquitectura en `/usr/include/x86_64-linux-gnu/asm/unistd_64.h`.
- Módulo 12 para la implementación en el kernel.

## Fuentes

- `syscall(2)`, `strace(1)`, `signal(7)`.
- Salidas capturadas con GCC 14.2.0 y strace 6.13 sobre `labs/calc/raw.c` y `./calc`.
