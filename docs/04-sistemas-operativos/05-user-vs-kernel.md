# Usuario y kernel: la frontera que no se cruza por accidente

**Nivel:** intermedio · **Duración:** 3 h · **Prerrequisitos:** 04/04, 02/04

```text
$1 = 0x33
$2 = 0x3
$3 = 0x2b
```

El segmento de código `cs` vale `0x33`. Sus dos bits bajos son 3: el proceso corre en el **anillo 3**, el menos privilegiado. El kernel corre en el anillo 0, y desde código de usuario no hay instrucción que lleve allí salvo una llamada al sistema. Esta página mide esa frontera: qué instrucciones fallan, qué privilegios faltan y cómo se detecta a un depurador que la cruza por el otro lado.

## Qué vas a saber hacer

- Explicar los anillos de privilegio y leer el CPL en `cs`.
- Distinguir `int 0x80` de `syscall` en un binario de 64 bits.
- Detectarse un trazado con `ptrace(PTRACE_TRACEME)`.
- Reconocer las operaciones que exigen privilegios que el usuario no tiene.
- Saber qué es una capacidad (`CapEff`) y qué no es.

## Los artefactos

`labs/calc/int80.c` llama a `getpid` por la interrupción antigua y por `syscall`. `ptrace_detect.c` pide ser trazado. `boundary.c` intenta cuatro operaciones privilegiadas y muestra el error.

```bash
cd labs/calc
gcc -O0 -g -no-pie -fno-pie -Wall int80.c -o int80
gcc -O0 -g -no-pie -fno-pie -Wall ptrace_detect.c -o ptrace_detect
gcc -O0 -g -no-pie -fno-pie -Wall boundary.c -o boundary
```

Los tres fuentes están en [assets/codigo/int80.c](../assets/codigo/int80.c), [ptrace_detect.c](../assets/codigo/ptrace_detect.c) y [boundary.c](../assets/codigo/boundary.c), y se compilan con el Makefile.

## Paso 1 — El CPL en el registro `cs`

```bash
gdb -q -batch -ex start -ex "p/x \$cs" -ex "p/x \$cs & 3" -ex "p/x \$ss" ./calc 2>&1 | tail -3
```

**Antes de ejecutarlo.** En x86-64 hay cuatro anillos. ¿En cuál corre un programa normal?

**Qué deberías ver.**

```text
$1 = 0x33
$2 = 0x3
$3 = 0x2b
```

`0x33` en binario termina en `11`: el campo de privilegio (CPL) es 3. El kernel, cuando atiende una syscall, cambia a un selector con CPL 0 (`0x10` en el GDT de Linux). No es un contador de privilegios: es un campo de dos bits en un descriptor de segmento.

Los anillos 1 y 2 existen en el manual de Intel pero Linux no los usa: solo hay usuario (3) y kernel (0), y esa simplificación también la heredan otros Unix y Windows. Eso simplifica el modelo: o se está en un lado o en el otro, y el paso del usuario al kernel ocurre solo en puntos controlados.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué vale `cs & 3` dentro de una rutina del kernel?</summary>

0: el kernel corre en el anillo 0.

</details>

## Paso 2 — `int 0x80` frente a `syscall`

```bash
./int80
```

**Antes de ejecutarlo.** `int 0x80` es la forma de llamar al kernel en 32 bits. ¿Funciona en un binario de 64 bits?

**Qué deberías ver.**

```text
int80=14331 syscall=14331 getpid()=14331
```

Funciona: el kernel mantiene la entrada por software y trata la llamada como si viniera de un proceso i386. Pero hay una trampa: en `int 0x80` desde código de 64 bits, los punteros se truncan a 32 bits. Si se pasara una dirección por encima de `0xffffffff`, el kernel leería otra. Por eso el código moderno usa `syscall` y el `int 0x80` solo aparece en binarios antiguos, en shells de 32 bits o en trucos de exploits.

La interrupción también guarda menos estado y tiene un coste distinto. En reversing, ver `int 0x80` en un binario de 64 bits es una señal: es código compilado para 32 bits, o alguien está forzando la ABI antigua por una razón.

El punto al que salta `syscall` lo configura el kernel escribiendo en el registro `MSR_LSTAR` durante el arranque; en `int 0x80`, la dirección sale de la tabla de interrupciones (IDT). Ambas rutas acaban en el mismo manejador de llamadas, pero entran con registros distintos: `syscall` guarda `rcx` y `r11`, e `int 0x80` guarda la pila de usuario en la pila del kernel. Por eso la elección cambia lo que queda en los registros al volver.

<details class="checkpoint">
<summary>Checkpoint: ¿Por qué los punteros de una llamada por `int 0x80` deben caber en 32 bits?</summary>

Porque &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;int 0x80&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt; usa la convención i386, donde los punteros son de 32 bits: el kernel los trunca al leerlos.

</details>

## Paso 3 — Que te tracen se nota

```bash
./ptrace_detect
strace -o /dev/null ./ptrace_detect
```

**Antes de ejecutarlo.** `PTRACE_TRACEME` pide al kernel que el proceso sea trazado por su padre. Si ya hay un `strace` encima, ¿qué devuelve?

**Qué deberías ver.**

```text
libre: TRACEME concedido
trazado: errno=1 (Operation not permitted)
```

Sin trazador, el kernel marca el proceso para su padre. Con `strace`, ya hay un trazador y la petición falla con `EPERM`. Es la comprobación anti-depuración más clásica, y por eso los binarios protegidos la hacen al arrancar y cambian de comportamiento si falla.

Los depuradores y herramientas de análisis reciben este tipo de comprobación de frente: `PTRACE_TRACEME`, `IsDebuggerPresent`, el campo `BeingDebugged` del PEB, o medir tiempos para ver si alguna instrucción tarda más de lo normal. Ninguna es infalible, y todas tienen el mismo problema de fondo: el programa se está analizando a sí mismo, en un entorno que el analista controla. La contramedida habitual es parchear la comprobación, no intentar engañarla.

La protección moderna usa además `/proc/sys/kernel/yama/ptrace_scope`: con valor 1, solo el padre puede trazar a un hijo; con 0, cualquier proceso con los mismos UID. En un contenedor suele estar en 1. Eso no impide `strace` lanzado como padre, pero sí impide a un proceso ajeno engancharse a uno que ya corre.

<details class="checkpoint">
<summary>Checkpoint: ¿Por qué `ptrace_scope=1` no impide `strace ./programa` pero sí impide engancharse a un proceso en marcha?</summary>

Porque &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;strace&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt; es el padre del proceso y cae dentro de la regla; un proceso ya en marcha tiene otro padre.

</details>

## Paso 4 — Operaciones que el usuario no puede hacer

```bash
./boundary | cat
```

**Antes de ejecutarlo.** `iopl(3)` permite tocar los puertos de E/S. `ioctl` cambia configuración de un dispositivo. ¿Qué esperas de cada una?

**Qué deberías ver.**

```text
iopl(3)                      -> -1 (Operation not permitted)
ioctl(1, TIOCGWINSZ)         -> -1 (Inappropriate ioctl for device)
open(/dev/mem, O_RDONLY)     -> -1 (No such file or directory)
open(/proc/kcore, O_RDONLY)  -> -1 (Permission denied)
```

`iopl(3)` falla con `EPERM`: el acceso directo a puertos requiere `CAP_SYS_RAWIO`, que un proceso normal no tiene. `ioctl` sobre stdout falla con `ENOTTY` si stdout es una tubería (`| cat`), porque no hay terminal que preguntar: el error depende del dispositivo, no de los permisos.

`/proc/kcore` es la vista de la memoria del kernel como ELF. Existe pero está protegido: `EACCES`. Ahí se ve la frontera en su forma más literal: un fichero que representa el kernel y que el usuario no puede abrir.

Por encima de todo eso hay una capa que un proceso se puede poner a sí mismo: el filtro **seccomp**. Un proceso puede declarar que solo usarán ciertas syscalls y que las demás serán rechazadas con `EPERM` o matarán al proceso. Eso es lo que protege a un sandbox: aunque un atacante consiga ejecutar código, no puede llamar a `execve` ni a `open` si el filtro no lo permite.

<details class="checkpoint">
<summary>Checkpoint: ¿Por qué `ioctl(1, TIOCGWINSZ)` devuelve `ENOTTY` en vez de `EPERM`?</summary>

Porque el descriptor no es un terminal: es un error de tipo de dispositivo, no de permisos.

</details>

## Paso 5 — Capacidades, no anillos

```bash
grep CapEff /proc/self/status
```

**Antes de ejecutarlo.** En Linux los privilegios están partidos en capacidades. ¿Cuáles tiene este proceso?

**Qué deberías ver.**

```text
CapEff:	00000000000000cb
```

`0xcb` = bits 0, 1, 3, 6 y 7: `CAP_CHOWN`, `CAP_DAC_OVERRIDE`, `CAP_FOWNER`, `CAP_SETGID` y `CAP_SETUID`. Es lo que suele tener un contenedor sin privilegios: puede cambiar permisos y usuarios, pero no montar, cargar módulos ni tocar el kernel.

Las capacidades son una capa más fina que el anillo: permiten dar una sola operación privilegiada sin dar todo el anillo 0. Un binario con `setcap cap_net_raw+ep` puede abrir sockets crudos sin ser root, y esa es la forma correcta de dar un privilegio concreto a una herramienta en vez de ejecutarla como root entero. Para el análisis de un proceso, `CapEff` y `CapPrm` dicen más que el UID: `CapPrm` es el máximo permitido y `CapEff` el que está activo en este momento, y un proceso puede soltar capacidades a propósito para quedar más aislado.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué capacidad le falta a este proceso para que `iopl(3)` funcione?</summary>

<code>CAP_SYS_RAWIO</code>.

</details>

## Paso 6 — El límite de `ptrace`

```bash
cat /proc/sys/kernel/yama/ptrace_scope
```

**Antes de ejecutarlo.** ¿Qué política aplica el sistema a `ptrace`?

**Qué deberías ver.**

```text
1
```

Con 1, solo el padre puede trazar al hijo. Un proceso que quiere analizar a otro lanzado por él mismo (como `strace` o `gdb`) funciona; uno que quiere engancharse a un proceso ajeno, no, salvo que tenga `CAP_SYS_PTRACE`.

En Windows no existe Yama, pero el equivalente de esta frontera se llama **KPTI**, separación de tablas de páginas: el kernel no está mapeado en el espacio de usuario mientras se ejecuta código de usuario, salvo una pequeña zona de entrada. Eso hace que un exploit que salta a código del kernel no pueda leer sus datos sin un paso intermedio, lo que encarece los ataques de tipo Spectre y Meltdown.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué proceso puede trazar a otro con `ptrace_scope=1`?</summary>

El proceso padre (o alguien con &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;CAP_SYS_PTRACE&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;).

</details>

## Lo que acabas de aprender

El usuario corre en el anillo 3 y el kernel en el 0; la frontera se cruza solo con `syscall`, con `int 0x80` o con una excepción, y todo lo demás es rechazo. Esa frontera se ve en `cs`, en `EPERM` de `iopl`, en `EACCES` de `/proc/kcore` y en `EPERM` de `PTRACE_TRACEME`.

Las capacidades reparten los privilegios en permisos concretos, y las políticas como Yama y seccomp limitan quién puede inspeccionar a quién y qué se puede pedir al kernel. Todo eso es la base para entender el análisis del kernel, donde se pasa al otro lado: drivers que corren en anillo 0 y las protecciones que impiden tocarlos.

## Ejercicios

1. Muestra con `gdb` el valor de `cs` antes y después de entrar en el kernel (por ejemplo, con un breakpoint en `syscall`).
2. Añade una comprobación de `PTRACE_TRACEME` a un binario y haz que cambie su salida bajo `strace`.
3. Lista las capacidades de `cat /proc/1/status` (PID 1 del contenedor) y compara con las tuyas.

## Para profundizar

- `man 2 ptrace`, `man 2 iopl`, `man 7 capabilities`, `man 2 ioctl`.
- Documentación de Yama: https://docs.kernel.org/admin-guide/LSM/Yama.html
- [Llamadas al sistema](04-syscalls.md) para la instrucción que cruza la frontera.

## Fuentes

- `ptrace(2)`, `capabilities(7)`, `iopl(2)`.
- Salidas capturadas con GCC 14.2.0, GDB 16.3 y strace 6.13 en `labs/calc`.
