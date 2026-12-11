# T4 — El cargador: `mmap`, `mprotect` y el salto

**Nivel:** intermedio · **Duración:** 3 h

El cargador son quince líneas de C. Lo difícil no es escribirlas: es saber por qué cada una está ahí y qué error produce si falta. Esta página construye el cargador mínimo y lo rompe a propósito de tres maneras.

## El código completo

`labs/payload/loader.c`:

```c
typedef void (*payload_fn)(void);

void *mem = mmap(NULL, sizeof(payload_bin), PROT_READ | PROT_WRITE,
                 MAP_PRIVATE | MAP_ANONYMOUS, -1, 0);
memcpy(mem, payload_bin, sizeof(payload_bin));
mprotect(mem, sizeof(payload_bin), PROT_READ | PROT_EXEC);

payload_fn fn = (payload_fn)mem;
fn();
```

Cuatro pasos y una llamada. Cada uno responde a una pregunta distinta.

## Paso 1 — Reservar memoria que no es del montón

```bash
cd labs/payload
make
./loader mmap
```

**Antes de ejecutarlo.** ¿Por qué no vale `malloc` y un `memcpy`?

**Qué deberías ver.**

```text
payload en 0x7d0509d41000 (36 bytes, modo mmap)
hola

[loader] el payload devolvió el control
```

`malloc` devuelve memoria del heap, y el heap no es ejecutable en un sistema con NX. `mmap` permite pedir una región anónima —sin fichero detrás— con los permisos que se elijan, y esa región no pertenece a ninguna asignación del programa.

Los tres primeros argumentos son: dirección (NULL, que elija el kernel), tamaño (el del payload) y permisos. `MAP_PRIVATE | MAP_ANONYMOUS` significa «copia privada, sin fichero». El `-1` es el descriptor y el `0` el desplazamiento, irrelevantes en este caso.

## Paso 2 — Copiar los bytes

`memcpy` es una copia normal: no importa que el destino vaya a ser código, porque en ese momento la región solo tiene permisos de lectura y escritura.

```c
memcpy(mem, payload_bin, sizeof(payload_bin));
```

El array `payload_bin` lo genera `xxd -i payload.bin` y se incluye como cabecera. Ahí no hay nada especial: son 36 `unsigned char`.

## Paso 3 — Cambiar los permisos

```c
mprotect(mem, sizeof(payload_bin), PROT_READ | PROT_EXEC);
```

Esta es la línea que casi nunca se explica. `mmap` dio la región como **RW** (lectura y escritura); para ejecutarla hay que pedir **RX** (lectura y ejecución). El cambio se hace después de copiar, no antes: así la región nunca es escribible y ejecutable a la vez, que es lo que impone la política **W^X**.

Si se omite, el procesador intenta ejecutar una página sin permiso de ejecución y el proceso muere:

```bash
./loader rw
```

**Qué deberías ver.**

```text
payload en 0x75113d4a2000 (36 bytes, modo rw)
Segmentation fault (core dumped)
```

## Paso 4 — Por qué no se puede ejecutar la pila

```bash
./loader stack
```

**Qué deberías ver.**

```text
buffer en pila: 0x7fffbec85f90
Segmentation fault (core dumped)
```

El buffer está en la pila del proceso y la pila tiene permisos RW, no RX. Copiar ahí y saltar es el escenario clásico que NX/DEP bloquea desde hace veinte años. Un exploit moderno necesita ROP o un cargador como este, no un `jmp rsp`.

## Paso 5 — Ver el payload ya cargado

Antes del salto, el puntero apunta a memoria que contiene exactamente los bytes del fichero. Se puede comprobar con `gdb`:

```bash
gdb -q -batch ./loader -ex "b 44" -ex "run mmap" -ex "p/x fn" -ex "x/7i fn"
```

**Qué deberías ver.**

```text
$1 = 0x76a8f2f58000
   0x76a8f2f58000: mov    $0x1,%rax
   0x76a8f2f58007: mov    $0x1,%rdi
   0x76a8f2f5800e: lea    0xa(%rip),%rsi        # 0x76a8f2f5801f
   0x76a8f2f58015: mov    $0x5,%rdx
   0x76a8f2f5801c: syscall
   0x76a8f2f5801e: ret
   0x76a8f2f5801f: push   $0xa616c6f
```

Las seis primeras instrucciones son el payload. La séptima, `push $0xa616c6f`, no es una instrucción: `gdb` está desensamblando los bytes del texto `hola\n` porque están dentro del mismo bloque. Ese es el aspecto que tiene un payload en memoria: código y datos mezclados, sin frontera.

Las direcciones cambian en cada ejecución (ASLR); el contenido no.

> **Aviso — el payload se desalinea y `movaps` revienta.** Al llamar a `fn()` la pila debe estar alineada a 16 bytes, igual que en cualquier llamada. Si el payload usa SSE o llama a libc, un desalineado produce `SIGSEGV` dentro de una instrucción que no aparece en el código. Se detecta mirando `rsp` en el breakpoint: debe terminar en `0`.

## Paso 6 — El modo `rwx`

```bash
./loader rwx
```

**Qué deberías ver.**

```text
payload en 0x7d2d2dbdf000 (36 bytes, modo rwx)
hola

[loader] el payload devolvió el control
```

Linux permite, por defecto, una región RWX si el proceso la pide. No es universal: SELinux, PaX, las políticas de Android y los sistemas con W^X estricto lo bloquean. Por eso un cargador portátil separa los permisos: primero RW, después RX. No es paranoia, es lo que funciona en más sitios.

## Lo que acabas de aprender

Un payload es un bloque de bytes sin formato. Para ejecutarlo hacen falta cuatro cosas: memoria que no sea del heap, una copia, permisos de ejecución y un puntero con la firma correcta. La pila no sirve porque no es ejecutable; el heap tampoco. `mmap` + `mprotect` es el camino que usan los cargadores reales, incluidos los de malware.

## Checkpoint

1. ¿Por qué se copia antes de `mprotect` y no después?
2. ¿Qué permisos tiene la región en el momento exacto del `fn()`?
3. ¿Qué diferencia hay entre `rwx` y `mmap`+`mprotect` en cuanto a seguridad?

## Respuestas

1. Porque con RX ya no se puede escribir; el orden RW → copia → RX mantiene la región no ejecutable mientras es escribible.
2. Lectura y ejecución; sin escritura.
3. `rwx` deja una página escribible y ejecutable a la vez, lo que permite que un fallo de corrupción se convierta en ejecución; la secuencia RW→RX evita esa ventana.
