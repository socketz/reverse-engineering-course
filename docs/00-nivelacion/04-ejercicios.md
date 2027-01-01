# Ejercicios del módulo 00: cinco comprobaciones antes de empezar

**Nivel:** principiante · **Duración:** 1 h · **Prerrequisitos:** 00/01 a 00/03

```text
$ uname -r
6.8.0-155-generic
$ gcc --version | head -1
gcc (Debian 14.2.0-19) 14.2.0
$ grep CapEff /proc/self/status | cut -f2
00000000000000cb
$ sha256sum /bin/ls | cut -c1-16
833d6f9cf3ede222
$ grep -c 'PENDIENTE DE VERIFICAR' docs/anexos/auditoria-recursos.md
5
$ which qemu-riscv64 clang apktool | tr '\n' ' '
/usr/bin/qemu-riscv64 /usr/bin/clang /usr/bin/apktool
```

El módulo 00 no enseña reversing todavía: deja el sitio listo. Estos ejercicios comprueban en cinco órdenes que el laboratorio existe, que las herramientas están, que el aislamiento se entiende y que el permiso está documentado. Si las cinco pasan, el módulo 01 se puede empezar sin sorpresas y sin volver a montar nada.

## Antes de empezar

Los cinco ejercicios se pueden hacer en el contenedor donde se escribió el curso o en la VM del lector; las versiones cambian, las comprobaciones no. Lo único que hace falta es tener el repositorio a mano para leer `LICENSE`, `LICENSE-CODE` y la auditoría.

No hace falta instalar nada nuevo: si alguna orden falla, es que falta un paquete de los que se listan en [Toolchain](02-toolchain-verificar.md).

## Qué vas a saber hacer

- Comprobar kernel y compilador en una orden.
- Leer las capacidades del proceso y explicar qué falta.
- Detectar un byte cambiado con un hash.
- Contar los recursos cuya licencia sigue pendiente.
- Verificar que las cadenas cruzadas y el emulador están.

## Paso 1 — Kernel y compilador

```bash
uname -r
gcc --version | head -1
gdb --version | head -1
```

**Antes de ejecutarlo.** Son las tres versiones que acompañan a cualquier informe. ¿Cuáles hay?

**Qué deberías ver.**

```text
6.8.0-155-generic
gcc (Debian 14.2.0-19) 14.2.0
GNU gdb (Debian 16.3-1) 16.3
```

Kernel 6.8.0, GCC 14.2 y GDB 16.3. En tu VM serán otras; lo que se comprueba es que las tres respondan y que se anoten.

Esa línea de tres versiones es la primera de `lab/00/entorno.txt` y la que se cita cuando un resultado no se reproduce en otra máquina.

Esa línea de tres versiones es la que se copia al informe cuando algo no se reproduce: el kernel y el compilador explican más diferencias que el código de la página.

<details class="checkpoint">
<summary>Checkpoint: ¿Por qué se anota la versión del kernel y no solo la de GCC?</summary>

Porque el kernel determina qué llamadas y mitigaciones existen; un resultado puede depender de él.

</details>

Esa lectura de capacidades es la que explica, sin abrir un manual, por qué un contenedor puede compilar y analizar pero no cargar módulos ni adjuntarse a procesos que no ha creado él.

## Paso 2 — Las capacidades del proceso

```bash
grep CapEff /proc/self/status | cut -f2
python3 -c "
v = int('00000000000000cb', 16)
print('CAP_SYS_MODULE' if v & (1<<16) else 'sin CAP_SYS_MODULE')
print('CAP_SYS_PTRACE' if v & (1<<19) else 'sin CAP_SYS_PTRACE')"
```

**Antes de ejecutarlo.** `0xcb` es la máscara de capacidades efectivas. ¿Tiene este proceso permiso para cargar módulos o depurar procesos ajenos?

**Qué deberías ver.**

```text
00000000000000cb
sin CAP_SYS_MODULE
sin CAP_SYS_PTRACE
```

La máscara no tiene los bits 16 (`CAP_SYS_MODULE`) ni 19 (`CAP_SYS_PTRACE`). Aunque `id -u` diga 0, este proceso no puede cargar un módulo del kernel ni adjuntarse a un proceso que no sea suyo.

Esa es la razón exacta por la que el módulo 12 compila pero no carga en el contenedor, y por la que `gdb -p` falla con `ptrace: Operation not permitted`.

Esa máscara se lee con un simple `grep` y se interpreta con dos desplazamientos de bits; no hace falta ninguna herramienta de seguridad para saber qué puede y qué no puede hacer el proceso.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué dos cosas no puede hacer un proceso con <code>CapEff = 0xcb</code>?</summary>

Cargar módulos del kernel y depurar procesos ajenos.

</details>

## Paso 3 — Un byte y un hash

```bash
sha256sum /bin/ls | cut -c1-16
cp /bin/ls /workspace/tmp/ls_copia
printf 'X' >> /workspace/tmp/ls_copia
sha256sum /workspace/tmp/ls_copia | cut -c1-16
```

**Antes de ejecutarlo.** La copia es idéntica salvo por un byte al final. ¿Cambia el hash?

**Qué deberías ver.**

```text
833d6f9cf3ede222
7a5991adce0e08c4
```

El original da `833d6f9c…` y la copia modificada `7a5991ad…`. Un solo byte cambia el hash por completo: es la propiedad que hace útil la cadena de custodia.

Ese es el mismo cálculo que se pide en el capstone: `sha256sum` del binario antes de tocarlo y en cada paso.

Ese cambio de un byte es el ejemplo mínimo de manipulación: si el hash no cambiara, la cadena de custodia no serviría para nada.

<details class="checkpoint">
<summary>Checkpoint: ¿Por qué un cambio de un byte invalida el hash anterior?</summary>

Porque el hash depende de todos los bytes del fichero.

</details>

Esa lista de pendientes es corta y se revisa cada vez que se añade un recurso: el objetivo es que no crezca sin querer y que cada fila tenga una fecha de verificación.

## Paso 4 — Las licencias pendientes

```bash
grep -c 'PENDIENTE DE VERIFICAR' docs/anexos/auditoria-recursos.md
head -2 LICENSE
head -2 LICENSE-CODE
```

**Antes de ejecutarlo.** La auditoría marca con esa cadena los recursos cuya licencia no se ha confirmado. ¿Cuántos quedan?

**Qué deberías ver.**

```text
5
Attribution-NonCommercial-ShareAlike 4.0 International
MIT License
```

Cinco recursos pendientes y dos licencias: contenido CC BY-NC-SA 4.0 y código MIT. Los pendientes no se traducen ni se copian; solo se enlazan.

Esa cuenta se hace antes de añadir un recurso nuevo: si su licencia no está confirmada en la fuente, entra como pendiente y no como material traducido.

Esa cuenta de cinco pendientes se hace siempre antes de añadir material nuevo: si la licencia no está confirmada en la fuente original, el recurso entra como pendiente y no como traducción.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué se puede hacer con un recurso marcado «PENDIENTE DE VERIFICAR»?</summary>

Enlazarlo y resumirlo; no traducirlo ni copiarlo.

</details>

## Paso 5 — Cadenas cruzadas y emulador

```bash
which qemu-riscv64 clang apktool | tr '\n' ' '
x86_64-w64-mingw32-gcc --version | head -1
```

**Antes de ejecutarlo.** Los módulos 03, 06, 08.1 y 13 usan herramientas cruzadas. ¿Están las tres rutas?

**Qué deberías ver.**

```text
/usr/bin/qemu-riscv64 /usr/bin/clang /usr/bin/apktool
x86_64-w64-mingw32-gcc (GCC) 14-win32
```

QEMU para RISC-V, clang para BPF, apktool para APK y MinGW para PE. Con esas cuatro se pueden hacer los laboratorios de los módulos citados sin salir de Linux.

Si falta alguna, se instala con `scripts/dev-env.sh` o con el gestor de paquetes antes de empezar el módulo que la necesita.

Esas cuatro herramientas son las que permiten los laboratorios de arquitecturas y formatos sin salir de Linux; si falta una, se instala antes de empezar el módulo que la pide.

<details class="checkpoint">
<summary>Checkpoint: ¿Para qué módulo se usa <code>x86_64-w64-mingw32-gcc</code>?</summary>

Para generar ejecutables PE de Windows desde Linux (módulos 01 y 06).

</details>

Ese cierre es tan importante como el montaje: un laboratorio sin registro es un laboratorio que no se puede auditar ni repetir seis meses después.

## Paso 6 — El registro de lo hecho

```bash
python3 -c "
print('lab/00/entorno.txt  -> versiones')
print('lab/00/ls.sha256    -> hash del binario de prueba')
print('lab/00/snapshot.txt -> nombre y fecha del snapshot base')"
```

**Antes de ejecutarlo.** El módulo 00 deja tres ficheros de registro. ¿Qué guarda cada uno?

**Qué deberías ver.**

```text
lab/00/entorno.txt  -> versiones
lab/00/ls.sha256    -> hash del binario de prueba
lab/00/snapshot.txt -> nombre y fecha del snapshot base
```

Tres registros: versiones de las herramientas, hash del binario de prueba y el snapshot base con su fecha y su nombre. Con ellos, cualquier análisis posterior se puede reproducir y fechar.

No hace falta absolutamente nada más para cerrar el módulo: el laboratorio está montado, verificado y documentado.

Esos tres registros son la memoria del laboratorio: sin ellos, dentro de un mes no se sabe con qué versión se hizo el análisis ni sobre qué snapshot.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué tres registros deja el módulo 00 en <code>lab/00/</code>?</summary>

Versiones de herramientas, hash del binario de prueba y snapshot base.

</details>

Esa costumbre de cerrar cada módulo con comprobaciones y registros se mantiene en todo el curso, aunque los módulos siguientes sean bastante más largos y con muchos más artefactos que verificar uno por uno.

## Lo que acabas de aprender

El módulo 00 se cierra con cinco comprobaciones: kernel y compilador, capacidades, hash de un byte, licencias pendientes y cadenas cruzadas. Ninguna requiere privilegios y todas dejan una salida que se puede pegar en el informe.

Con eso, el módulo 01 puede empezar con un binario propio y un laboratorio que no se rompe ni se contamina.

## Cómo se corrige

Cada prueba tiene una salida literal: `6.8.0-155-generic`, `00000000000000cb`, `833d6f9cf3ede222`, `5`, las tres rutas de herramientas y las tres líneas de registro.

Si una salida no coincide, casi siempre es porque se ejecutó en otra máquina o con otro usuario; las versiones cambian, la forma de la comprobación no.

## Ejercicios propuestos

1. Repite las cinco comprobaciones en tu VM y guarda la salida en `lab/00/entorno.txt`.
2. Añade a la máscara de capacidades la comprobación de `CAP_BPF` (bit 39) y explica el resultado.
3. Cambia dos bytes en la copia de `/bin/ls` y comprueba que el hash cambia otra vez.

## Soluciones

1. Las salidas cambian de versión, no de forma; se guardan igual.
2. `0xcb` no tiene el bit 39: sin `CAP_BPF` no se cargan programas BPF con `bpftool`.
3. Cualquier cambio cambia el hash; lo que importa es que el original no cambia.

Esa costumbre de cerrar cada módulo con comprobaciones y registros se mantiene en todo el curso, aunque los módulos siguientes sean bastante más largos y con muchos más artefactos que verificar uno por uno.

## Lo que acabas de aprender

Las cinco comprobaciones del módulo 00 son las que separan un laboratorio listo de uno que falla a mitad: kernel y compilador anotados, capacidades leídas, hash que detecta un byte, licencias contadas y herramientas cruzadas presentes.

Con los tres registros en `lab/00/` se puede empezar el módulo 01 sin volver atrás.

## Para profundizar

- [El laboratorio](01-laboratorio-dos-vm.md), [toolchain](02-toolchain-verificar.md) y [permiso y licencia](03-permiso-licencia-custodia.md).
- [Cómo usar el curso](../como-usar.md).

## Fuentes

- Salidas capturadas en un contenedor Debian 13 con kernel 6.8.0-155-generic, GCC 14.2.0, GDB 16.3, clang 19.1.7 y QEMU 10.0.
- Contenido original del curso bajo CC BY-NC-SA 4.0.
