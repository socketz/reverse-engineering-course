# Toolchain: verificar que está lo que se necesita

**Nivel:** principiante · **Duración:** 2 h · **Prerrequisitos:** 00/01

```text
$ gcc --version | head -1
gcc (Debian 14.2.0-19) 14.2.0
$ gdb --version | head -1
GNU gdb (Debian 16.3-1) 16.3
$ /usr/bin/python3 -c "import pefile, capstone; print('pefile', pefile.__version__, 'capstone', capstone.__version__)"
pefile 2024.8.26 capstone 5.0.7
$ x86_64-w64-mingw32-gcc --version | head -1
x86_64-w64-mingw32-gcc (GCC) 14-win32
$ radare2 5.9.8 0 @ linux-x86-64
```

Un curso de reversing se rompe en la primera página si falta una herramienta y no se sabe hasta el módulo 07. Esta página verifica la toolchain por bloques —compilador, inspección, Python, multiplataforma— y guarda la salida en `lab/00/entorno.txt`. Las versiones son las que hay en un Debian 13 con todos los paquetes de `scripts/dev-env.sh`; en tu VM serán otras y el **formato** de la comprobación es lo que importa.

## Qué vas a saber hacer

- Comprobar compilador y depurador con una orden.
- Distinguir herramientas de binutils de otras de terceros.
- Instalar y verificar módulos de Python para PE y desensamblado.
- Comprobar las cadenas cruzadas (MinGW, RISC-V, clang).
- Guardar la salida como ficha de entorno.

## Paso 1 — Compilador y depurador

```bash
gcc --version | head -1
gdb --version | head -1
ld --version | head -1
```

**Antes de ejecutarlo.** Son las tres piezas básicas: traducir C a ensamblador, depurar y enlazar. ¿Qué versión tiene cada una?

**Qué deberías ver.**

```text
gcc (Debian 14.2.0-19) 14.2.0
GNU gdb (Debian 16.3-1) 16.3
GNU ld (GNU Binutils for Debian) 2.44
```

GCC en la versión 14.2, GDB 16.3 y ld 2.44. Lo que se busca es que las tres existan y que sean de la misma familia de binutils; no hace falta tener la última versión y sí hace falta que las tres funcionen de verdad dentro de la VM real de trabajo diario.

Si `gcc` no aparece, falta `build-essential`; si `gdb` no aparece, el paquete es `gdb`. En la VM de Windows, el equivalente es `cl` y no hay `ld` porque enlaza el enlazador de Microsoft.

Ese orden comprueba primero lo que se usa en todo el curso, en este mismo orden: compilar para obtener binarios propios y depurar para verlos por dentro. Si falla cualquiera de las tres, los módulos 01 y 02 no se pueden seguir.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué tres herramientas se comprueban y para qué sirve cada una?</summary>

<code>gcc</code> (compilar), <code>gdb</code> (depurar) y <code>ld</code> (enlazar).

</details>

## Paso 2 — Inspección: binutils y terceros

```bash
file /bin/ls
readelf -h /bin/ls | head -5
which objdump strace ltrace radare2 | tr '\n' ' '
```

**Antes de ejecutarlo.** `file` da el tipo de binario; `readelf` lee la cabecera ELF; `objdump`, `strace` y `ltrace` se usan más adelante. ¿Están todas?

**Qué deberías ver.**

```text
/bin/ls: ELF 64-bit LSB pie executable, x86-64, version 1 (SYSV), dynamically linked, interpreter /lib64/ld-linux-x86-64.so.2, BuildID[sha1]=0243f2a3ad64d635299a574bbc8ef951ddde9b21, for GNU/Linux 3.2.0, stripped
  Magic:   7f 45 4c 46 02 01 01 00 00 00 00 00 00 00 00 00
  Class:                             ELF64
  Data:                              2's complement, little endian
  Type:                              DYN (Position-Independent Executable file)
/usr/bin/objdump /usr/bin/strace /usr/bin/ltrace /usr/local/bin/radare2
```

`file` resume el binario en una línea: ELF de 64 bits, x86-64, PIE, enlazado dinámicamente, con intérprete, y *stripped* (sin tabla de símbolos). `readelf -h` confirma clase, endianness y tipo.

Las cuatro rutas responden. `radare2` está instalado por `dev-env.sh`; `objdump`, `strace` y `ltrace` vienen de binutils y de los paquetes `strace`/`ltrace`.

Ese `/bin/ls` sirve de sujeto de prueba porque está en todas las distribuciones Linux normales: si `file` y `readelf` lo leen bien, están instalados y saben de ELF.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué dice <code>file</code> sobre <code>/bin/ls</code> y qué significa «stripped»?</summary>

Es un ELF x86-64 PIE enlazado dinámicamente y sin tabla de símbolos.

</details>

## Paso 3 — Python: PE y desensamblado

```bash
/usr/bin/python3 -c "import pefile, capstone; print('pefile', pefile.__version__, 'capstone', capstone.__version__)"
python3 -c "import sys; print(sys.version.split()[0])"
```

**Antes de ejecutarlo.** `pefile` lee cabeceras PE y `capstone` desensambla. ¿Cuál de los dos intérpretes los tiene?

**Qué deberías ver.**

```text
pefile 2024.8.26 capstone 5.0.7
3.13.18
```

`/usr/bin/python3` (3.11 del sistema) tiene los dos módulos instalados por `apt` (`python3-pefile`, `python3-capstone`); `python3` a secas es 3.13 en `/usr/local/bin` y **no** los tiene. Esa diferencia de intérpretes es un clásico: el módulo está instalado, pero en otro Python.

El curso usa `/usr/bin/python3` para los scripts que importan `pefile`, `capstone` o `z3`, y `python3` para el resto. En tu VM, con `pip install --user`, basta con un intérprete.

Esa discrepancia entre intérpretes se resuelve nombrando la ruta en los comandos que importan módulos, como hace el curso; si no, el error es siempre `ModuleNotFoundError` y parece que el paquete no está.

<details class="checkpoint">
<summary>Checkpoint: ¿Por qué <code>python3</code> y <code>/usr/bin/python3</code> no ven los mismos módulos?</summary>

Porque son dos instalaciones distintas de Python; los módulos van por versión y por ruta.

</details>

## Paso 4 — Cadenas cruzadas y emulación

```bash
x86_64-w64-mingw32-gcc --version | head -1
riscv64-linux-gnu-gcc --version | head -1
qemu-riscv64 --version | head -1
clang --version | head -1
```

**Antes de ejecutarlo.** Para los módulos 01/06 (PE), 03 (ARM) y 13 (RISC-V) hacen falta compiladores cruzados y un emulador. ¿Qué hay?

**Qué deberías ver.**

```text
x86_64-w64-mingw32-gcc (GCC) 14-win32
riscv64-linux-gnu-gcc (Debian 14.2.0-19) 14.2.0
qemu-riscv64 version 10.0.13 (Debian 1:10.0.13+ds-0+deb13u1)
Debian clang version 19.1.7 (3+b1)
```

MinGW para generar PE desde Linux, GCC RISC-V para binarios de otra arquitectura, QEMU para ejecutarlos y clang 19 para compilar programas BPF (`-target bpf`). Con esas cuatro cadenas se pueden hacer los laboratorios de los módulos 03, 06, 13 y 12/04 sin salir de Linux.

Y para Windows, las herramientas equivalentes (x64dbg, WinDbg, PE-bear) viven en la VM-B y se comprueban con `winget list`.

Esas cadenas cruzadas son las que permiten los laboratorios de PE, ARM y RISC-V en un Linux sin ventanas: se compila para la otra arquitectura y se ejecuta con QEMU de usuario.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué cadena cruzada se usa para generar un <code>.exe</code> desde Linux?</summary>

<code>x86_64-w64-mingw32-gcc</code>.

</details>

## Paso 5 — Otros lenguajes y APK

```bash
go version; rustc --version; mono --version | head -1
which apktool dexdump | tr '\n' ' '; apktool --version | head -1
```

**Antes de ejecutarlo.** El módulo 05 usa Go, Rust y .NET/CIL; el 08.1 usa smali y `apktool`. ¿Qué hay instalado?

**Qué deberías ver.**

```text
go version go1.24.4 linux/amd64
rustc 1.85.1 (4eb161250 2025-03-15) (built from a source tarball)
Mono JIT compiler version 6.12.0.199 (tarball Thu Apr  3 15:13:01 UTC 2025)
/usr/bin/apktool /usr/bin/dexdump
2.7.0-dirty
```

Go 1.24, Rust 1.85, Mono (para ejecutar CIL en Linux) y `apktool` 2.7 para recompilar APKs. Sin esos, los laboratorios de 05 y 08.1 se quedan en leer el desensamblado.

`apktool --version` imprime `2.7.0-dirty`: la versión de Debian con parches del empaquetador, no un error.

Ese Mono vive en Linux y ejecuta CIL directamente, que es lo que hace falta para el módulo 05 sin abrir Windows en absoluto; para Windows de verdad está la VM-B.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué herramienta se usa para recompilar un APK y qué versión hay?</summary>

<code>apktool</code>, versión 2.7.0 en este entorno.

</details>

## Paso 6 — Guardar la ficha de entorno

```bash
mkdir -p lab/00
{ gcc --version | head -1; gdb --version | head -1;
  /usr/bin/python3 -c "import pefile, capstone; print('pefile', pefile.__version__, 'capstone', capstone.__version__)";
  x86_64-w64-mingw32-gcc --version | head -1; qemu-riscv64 --version | head -1; } > lab/00/entorno.txt
cat lab/00/entorno.txt
```

**Antes de ejecutarlo.** La ficha recoge en cinco líneas lo necesario para reproducir cualquier análisis. ¿Qué contiene?

**Qué deberías ver.**

```text
gcc (Debian 14.2.0-19) 14.2.0
GNU gdb (Debian 16.3-1) 16.3
pefile 2024.8.26 capstone 5.0.7
x86_64-w64-mingw32-gcc (GCC) 14-win32
qemu-riscv64 version 10.0.13 (Debian 1:10.0.13+ds-0+deb13u1)
```

Cinco líneas que acompañan al informe: compilador, depurador, módulos de Python, cadena MinGW y emulador. Si otro lector repite el análisis con otras versiones, ya sabe por dónde puede diferir.

Guardar esa salida cuesta segundos y evita la respuesta «en mi máquina funciona» cuando el análisis no se reproduce.

Esa ficha no sustituye al informe: lo acompaña. Va con las notas del módulo y se actualiza cuando cambia la plantilla de la VM.

<details class="checkpoint">
<summary>Checkpoint: ¿Para qué se guarda la ficha de entorno junto al informe?</summary>

Para saber con qué versiones exactas se verificó el análisis.

</details>

## Lo que acabas de aprender

La toolchain se verifica en cinco bloques independientes: compilador y depurador, inspección de binarios, módulos de Python, cadenas cruzadas con emulación y otros lenguajes. Cada bloque se comprueba con una orden y su salida se guarda en `lab/00/entorno.txt`.

Si algo falla, se arregla antes de empezar el módulo 01 y nunca a mitad de un análisis con prisa.

## Cómo se corrige

La verificación está bien si las cinco órdenes de la ficha imprimen versión o ruta y no un error. Un `ModuleNotFoundError` no es un fallo del curso: es que se ha llamado al intérprete equivocado. Un `command not found` sí es falta de paquete.

En Windows, la comprobación equivalente es `cl`, `python -c "import pefile"` y `x64dbg --version`; si `cl` no aparece, se abre la consola de Visual Studio y se repite.

## Ejercicios

1. Ejecuta las cinco comprobaciones en tu VM y compara las versiones con las de esta página.
2. Averigua qué intérprete de Python tiene `z3` en tu sistema.
3. Instala el toolchain RISC-V y ejecuta `rs` del módulo 13.

## Para profundizar

- [El laboratorio: dos VM](01-laboratorio-dos-vm.md) y [marco legal](../anexos/marco-legal.md).
- [Cómo usar el curso](../como-usar.md) y `scripts/dev-env.sh`.

## Fuentes

- Salidas capturadas en un contenedor Debian 13 con GCC 14.2.0, GDB 16.3, binutils 2.44, Python 3.13 y 3.11, clang 19.1.7 y QEMU 10.0.
- Contenido original del curso bajo CC BY-NC-SA 4.0.
