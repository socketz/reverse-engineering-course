# El artefacto del curso: `calc`

Todo el curso analiza el mismo programa, o variantes suyas. Se llama `calc`, tiene 20 líneas y sirve para tres cosas: que el lector pueda compilarlo en su máquina, que el desensamblado sea corto y que cada módulo pueda añadirle una capa (símbolos, `strip`, parcheo, hook).

## Qué hace

```c
static int suma(int a, int b) { return a + b; }
static long resta(long a, long b) { return a - b; }
```

`main` lee un número por argumento, llama a las dos funciones e imprime el resultado. Dos tipos distintos a propósito: `suma` trabaja con `int` de 32 bits y `resta` con `long` de 64. Esa diferencia es la que permite ver, en el listado, cómo el compilador elige registros de 32 o de 64 bits según el tipo.

## Descargar sin salir de la web

Todos los ficheros del laboratorio están en el sitio, uno a uno:

- [calc.c](../assets/codigo/calc.c)
- [calc_long.c](../assets/codigo/calc_long.c)
- [suma.S](../assets/codigo/suma.S)
- [probe.c](../assets/codigo/probe.c)
- [insn.c](../assets/codigo/insn.c)
- [control.c](../assets/codigo/control.c)
- [args.c](../assets/codigo/args.c)
- [frame.c](../assets/codigo/frame.c)
- [patterns.c](../assets/codigo/patterns.c)
- [ejercicios.c](../assets/codigo/ejercicios.c)
- [conv.c](../assets/codigo/conv.c), [conv_win.c](../assets/codigo/conv_win.c), [conv_thiscall.cpp](../assets/codigo/conv_thiscall.cpp)
- [media.c](../assets/codigo/media.c)
- [Makefile](../assets/codigo/Makefile)
- [check.sh](../assets/codigo/check.sh) — comprueba las salidas del laboratorio
- [maps.c](../assets/codigo/maps.c) — imprime su propio mapa de memoria
- [stack.c](../assets/codigo/stack.c) — desbordamiento controlado
- [heap.c](../assets/codigo/heap.c) y [heap_overflow.c](../assets/codigo/heap_overflow.c) — chunks y corrupción
- [proc.c](../assets/codigo/proc.c), [exec.c](../assets/codigo/exec.c), [zombie.c](../assets/codigo/zombie.c) — procesos
- [threads.c](../assets/codigo/threads.c) — hilos, carreras y mutex
- [vmem.c](../assets/codigo/vmem.c) — memoria virtual, RSS y copy-on-write
- [raw.c](../assets/codigo/raw.c) — syscalls con `syscall()` y con la instrucción `syscall`
- [int80.c](../assets/codigo/int80.c), [ptrace_detect.c](../assets/codigo/ptrace_detect.c), [boundary.c](../assets/codigo/boundary.c) — frontera usuario/kernel
- [hook.c](../assets/codigo/hook.c), [hook_write.c](../assets/codigo/hook_write.c) — interposición con `LD_PRELOAD`
- [obs.c](../assets/codigo/obs.c) — proceso observable: ficheros, tubería, socket y `mmap`
- [protections.sh](../assets/codigo/protections.sh) — resumen de PIE, NX, canario, Fortify y RELRO
- [arm_args.c](../assets/codigo/arm_args.c) — argumentos en ARM64 (seis y nueve parámetros)
- [arm_flags.c](../assets/codigo/arm_flags.c) — comparaciones, `csel`/`cneg` y lectura de `nzcv`
- [arm_mem.c](../assets/codigo/arm_mem.c) — arrays, estructuras y direccionamiento ARM64
- [arm_frame.c](../assets/codigo/arm_frame.c) — marcos de pila ARM64, recursión y desbordamiento con canario
- [arm_abi.c](../assets/codigo/arm_abi.c) — estructuras por valor, retorno con `x8` y extensión de signo
- [arm32.c](../assets/codigo/arm32.c) — ARM32 y Thumb, con ejecución condicional e `it` blocks
- [arm_asm.c](../assets/codigo/arm_asm.c) y [arm_asm.S](../assets/codigo/arm_asm.S) — función ARM64 en ensamblador llamada desde C
- [cpp_demo.cpp](../assets/codigo/cpp_demo.cpp) — clases con métodos virtuales, vtable y RTTI
- [c_opt.c](../assets/codigo/c_opt.c) — comparación de `-O0`, `-O2` y `-Os` sobre el mismo C
- [cil_demo.cs](../assets/codigo/cil_demo.cs) — assembly .NET con método virtual para leer con `monodis`
- [JavaDemo.java](../assets/codigo/JavaDemo.java) — clases Java para leer bytecode con `javap`
- [rust_demo.rs](../assets/codigo/rust_demo.rs) y [go_demo.go](../assets/codigo/go_demo.go) — huellas de Rust y de Go en el binario
- [mate.c](../assets/codigo/mate.c) y [pinvoke.cs](../assets/codigo/pinvoke.cs) — biblioteca nativa y llamadas desde Python y C#

Si prefieres el repositorio completo: https://github.com/socketz/reverse-engineering-course (carpeta `labs/`).

## Cómo se compila

```bash
cd labs/calc
make
```

`make` compila `calc`, `calc_long`, `probe` e `insn`.

Las flags están fijadas en el `Makefile` y no son negociables si se quiere reproducir el texto del curso:

```text
-O0 -g -no-pie -fno-pie -Wall
```

- `-O0`: sin optimizar. El compilador genera código directo, con prólogo y epílogo visibles; es lo que se enseña primero.
- `-g`: información de depuración, para que `objdump` muestre nombres de función y línea.
- `-no-pie -fno-pie`: direcciones fijas. Sin esto, un binario PIE cambia de base en cada ejecución y las direcciones del curso no coinciden.

La versión usada para escribir el curso es **GCC 14.2.0** y **binutils 2.44** sobre Debian. Con otra versión cambian las direcciones y, a veces, el orden de las instrucciones: si algo no coincide, anota tu versión y sigue el razonamiento, no los offsets.

## Qué hay en el directorio

| Fichero | Para qué |
|---|---|
| `calc.c` | el programa principal |
| `calc_long.c` | variante con `suma` devolviendo `long`, para comparar |
| `suma.S` | dos implementaciones de la suma en ensamblador: una en 64 bits y otra en 32 |
| `probe.c` | programa de instrumentación: imprime registros y flags |
| `insn.c` | variables de varios tipos y funciones de una línea, para estudiar `mov`, `lea` y extensiones |
| `control.c` | `if`, `for`, `switch` y tabla de saltos |
| `args.c` | funciones de 6 y 8 argumentos, hoja y con muchas locales, para la ABI |
| `media.c` | dos `double` para ver los registros `xmm` |
| `frame.c` | ocho argumentos y cuatro locales, para dibujar el marco de pila |
| `patterns.c` | `if`, bucle, `struct` y puntero a función |
| `conv.c`, `conv_win.c`, `conv_thiscall.cpp` | convenciones de 32 bits: `cdecl`, `stdcall`, `fastcall`, `thiscall` |
| `ejercicios.c` | diez funciones cortas para reconstruir |
| `Makefile` | compila los tres binarios con las flags fijadas |

## Recorrido por el curso

- **01**: mapa de memoria del proceso y secciones del ELF.
- **02**: registros, flags, ABI y marcos de pila.
- **06**: el mismo binario sin símbolos (`strip`), dentro de Ghidra y de un depurador.
- **07**: parcheo de una comparación.
- **10**: un hook que intercepta `suma`.
- **11.1**: empaquetado y desempaquetado.

## Verificación

```bash
make clean all && ./calc 5
```

Salida esperada:

```text
8 -2
```

Si aparece otro número, el binario no es el del curso: revisa las flags y la versión del compilador.
