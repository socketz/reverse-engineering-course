# Observabilidad: mirar un proceso desde fuera

**Nivel:** intermedio · **Duración:** 3 h · **Prerrequisitos:** 04/01, 04/03, 04/04

```text
lr-x------ 1 root root 64 Jan  1 16:17 0 -> /dev/null
lr-x------ 1 root root 64 Jan  1 16:17 3 -> /etc/hostname
l-wx------ 1 root root 64 Jan  1 16:17 4 -> /tmp/obs.log
lr-x------ 1 root root 64 Jan  1 16:17 5 -> pipe:[10006887]
lrwx------ 1 root root 64 Jan  1 16:17 7 -> socket:[10003371]
```

Cada línea es un descriptor abierto de un proceso que no es el nuestro. El kernel los expone en `/proc/<pid>/fd` como enlaces simbólicos: el nombre es el número de descriptor y el destino, el fichero, la tubería o el socket. Esta página recorre lo que se puede ver de un proceso ajeno sin depurarlo, y lo que no.

## Qué vas a saber hacer

- Leer `cmdline`, `environ`, `fd`, `maps` e `io` de un proceso en marcha.
- Interpretar `wchan` y los tiempos de `stat` para saber qué hace.
- Cruzar `/proc` con `lsof` y `ss` para ver ficheros y sockets.
- Distinguir lo que se ve desde fuera de lo que hace falta un depurador.

## El artefacto

`labs/calc/obs.c` abre dos ficheros, una tubería, un socket en escucha y un `mmap`; imprime su PID y duerme veinte segundos para que haya tiempo de mirarlo.

```bash
cd labs/calc
gcc -O0 -g -no-pie -fno-pie -Wall obs.c -o obs
./obs &
P=$(pgrep -n obs)
```

Salida del programa:

```text
escuchando en 127.0.0.1:56705
pid=19875 fds abiertos: 3 4 5 6 7, mmap=0x736daad69000
```

El fuente completo del laboratorio está en [assets/codigo/obs.c](../assets/codigo/obs.c). Los pasos siguientes se ejecutan en otra terminal mientras `obs` duerme durante veinte segundos completos y la consola queda libre.

## Paso 1 — Nombre, argumentos y entorno

```bash
tr '\0' ' ' < /proc/$P/cmdline; echo
tr '\0' '\n' < /proc/$P/environ | grep -m2 -E "^(PATH|HOME)="
```

**Antes de ejecutarlo.** `/proc/<pid>/cmdline` no es texto normal: los argumentos están separados por bytes nulos. ¿Qué hace falta para leerlo?

**Qué deberías ver.**

```text
./obs 
HOME=/root
PATH=/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin
```

`tr` cambia los nulos por espacios o saltos de línea. `cmdline` es la línea de comandos con la que se lanzó; `environ` es el entorno heredado. Los dos son legibles para el mismo usuario (o para root), y por eso un proceso que guarda un secreto en una variable de entorno lo está exponiendo a cualquiera que pueda leer `/proc`.

`environ` refleja el entorno **inicial**: si el programa llama a `setenv` después, `/proc/<pid>/environ` no cambia. Para ver el valor actual habría que leer la memoria del proceso, y eso ya requiere `ptrace` o `/proc/<pid>/mem`.

<details class="checkpoint">
<summary>Checkpoint: ¿Por qué `cmdline` se lee con `tr` y no directamente con `cat`?</summary>

Porque los argumentos están separados por bytes nulos y &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;cat&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt; los imprimiría como caracteres invisibles; &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;tr&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt; los convierte en espacios.

</details>

## Paso 2 — La tabla de descriptores

```bash
ls -l /proc/$P/fd
```

**Antes de ejecutarlo.** El programa abrió dos ficheros, una tubería y un socket. ¿Cuántos descriptores esperas y con qué números?

**Qué deberías ver.**

```text
lr-x------ 1 root root 64 Jan  1 16:17 0 -> /dev/null
l-wx------ 1 root root 64 Jan  1 16:17 1 -> /workspace/tmp/obs.out
l-wx------ 1 root root 64 Jan  1 16:17 2 -> /dev/null
lr-x------ 1 root root 64 Jan  1 16:17 3 -> /etc/hostname
l-wx------ 1 root root 64 Jan  1 16:17 4 -> /tmp/obs.log
lr-x------ 1 root root 64 Jan  1 16:17 5 -> pipe:[10006887]
l-wx------ 1 root root 64 Jan  1 16:17 6 -> pipe:[10006887]
lrwx------ 1 root root 64 Jan  1 16:17 7 -> socket:[10003371]
```

Los descriptores 0, 1 y 2 vienen heredados del shell: entrada, salida y error. El 3 y el 4 son los ficheros; el 5 y el 6 son los dos extremos de la misma tubería (mismo número de inodo, `10006887`); el 7 es el socket. Los permisos (`lr-x`, `l-wx`, `lrwx`) indican si es de lectura, escritura o ambas.

Un proceso que ha abierto un fichero y lo ha borrado sigue mostrando el nombre con la marca `(deleted)`: el inodo existe mientras el descriptor esté abierto, y el espacio en disco no se libera hasta que se cierra. Eso es lo que se busca cuando un disco se llena y no aparece el fichero.

<details class="checkpoint">
<summary>Checkpoint: ¿Por qué los descriptores 5 y 6 muestran el mismo número entre corchetes?</summary>

Porque son los dos extremos de la misma tubería: comparten inodo, y el número entre corchetes es ese inodo.

</details>

## Paso 3 — Qué está haciendo ahora

```bash
cat /proc/$P/wchan; echo
awk '{print "state="$3, "utime="$14, "stime="$15, "threads="$20}' /proc/$P/stat
```

**Antes de ejecutarlo.** El proceso está en `sleep`. ¿Qué función del kernel espera y cuánta CPU ha gastado?

**Qué deberías ver.**

```text
hrtimer_nanosleep
state=S utime=0 stime=0 threads=1
```

`wchan` dice en qué función del kernel está bloqueado: `hrtimer_nanosleep` es el temporizador de alta resolución que usa `sleep` para despertarse. Si estuviera esperando un socket, aparecería algo como `sk_wait_data`; si estuviera en un mutex, `futex_wait`. Es la forma más rápida de saber por qué un proceso no avanza.

`stat` da el estado (`S` dormido), los tiempos de usuario y sistema en *ticks* (normalmente 100 por segundo) y el número de hilos. `utime=0` porque el proceso no ha hecho más que arrancar. Con `top` o `pidstat` se ve lo mismo en tiempo real, pero `stat` es la fuente.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué significa `wchan` vacío o `0`?</summary>

Que el proceso está ejecutando código de usuario en ese instante, no bloqueado en el kernel.

</details>

## Paso 4 — Cuánto ha leído y escrito

```bash
head -4 /proc/$P/io
```

**Antes de ejecutarlo.** El proceso ha abierto `/etc/hostname` pero no lo ha leído. ¿Qué esperas en `rchar`?

**Qué deberías ver.**

```text
rchar: 4148
wchar: 85
syscr: 8
syscw: 1
```

`rchar` y `wchar` cuentan bytes que pasaron por `read` y `write`, incluidos los de libc y los de la carga inicial; `syscr` y `syscw` cuentan las llamadas. Aquí hay 4148 bytes leídos aunque el programa no lea `/etc/hostname`: son los del cargador y la libc al arrancar.

Estos contadores son la forma de distinguir un proceso que «no hace nada» de uno que lee mucho sin escribir. Si `rchar` crece y `wchar` no, está leyendo; si `syscr` es enorme y `rchar` pequeño, está haciendo muchas lecturas de poco tamaño.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué diferencia hay entre `rchar` y `read_bytes` en `/proc/<pid>/io`?</summary>

<code>rchar</code> cuenta bytes pasados por <code>read</code>, aunque vengan de caché; <code>read_bytes</code> cuenta los que se leyeron del disco.

</details>

## Paso 5 — La memoria, resumida

```bash
grep -E "^(Rss|Pss|Anonymous)" /proc/$P/smaps_rollup
```

**Antes de ejecutarlo.** El proceso reservó 1 MB con `mmap` y escribió un byte. ¿Cuánto ocupa de verdad?

**Qué deberías ver.**

```text
Rss:                1724 kB
Pss:                 485 kB
Anonymous:           108 kB
```

`smaps_rollup` es la suma de todos los mapeos en una sola página. `Rss` 1724 kB incluye código, libc y datos; `Anonymous` 108 kB es la memoria privada del proceso, que incluye las páginas tocadas del `mmap`. `Pss` reparte lo compartido con otros procesos, como se vio en 04/03.

El `mmap` de 1 MB solo aparece en `Anonymous` por las páginas tocadas: una página de 4 kB, más algo de la pila y el montón. El resto sigue sin asignar.

<details class="checkpoint">
<summary>Checkpoint: ¿Por qué `Anonymous` es mucho menor que el `mmap` pedido?</summary>

Porque solo se asignan páginas físicas de las que se tocan; el resto del &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;mmap&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt; sigue reservado sin memoria detrás.

</details>

## Paso 6 — Cruzar con `lsof` y `ss`

```bash
lsof -p $P | head -5
ss -ltnp | grep obs
```

**Antes de ejecutarlo.** `lsof` lee `/proc/<pid>/fd` y lo presenta con nombres. `ss` mira los sockets. ¿Qué aporta cada uno que no esté ya en `/proc`?

**Qué deberías ver.**

```text
COMMAND   PID USER  FD   TYPE DEVICE SIZE/OFF     NODE NAME
obs     19821 root cwd    DIR  252,0     4096 11818736 /workspace/reverse-engineering-course/labs/calc
obs     19821 root rtd    DIR   0,51     4096  5787727 /
obs     19821 root txt    REG    252,0    20504 11820362 /workspace/reverse-engineering-course/labs/calc/obs
obs     19821 root mem    REG    0,51  1995216 11431548 /usr/lib/x86_64-linux-gnu/libc.so.6
LISTEN 0      4          127.0.0.1:56705      0.0.0.0:*    users:(("obs",pid=19821,fd=7))
```

`lsof` añade el directorio de trabajo (`cwd`), la raíz (`rtd`), el ejecutable (`txt`) y las bibliotecas mapeadas (`mem`), que en `/proc` están repartidos entre `cwd`, `root`, `exe` y `maps`. `ss` traduce el socket del descriptor 7 a una dirección y puerto en escucha, con el PID y el descriptor al lado.

Esa última línea es la que se usa a diario para responder «¿qué proceso está escuchando en este puerto?» sin adivinar entre todos los procesos del sistema. Sin `ss`, se vería el inodo del socket en `/proc/<pid>/fd` y habría que cruzarlo con `/proc/net/tcp`.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué fichero de `/proc` habría que consultar para encontrar el socket sin usar `ss`?</summary>

<code>/proc/net/tcp</code> (y <code>/proc/net/unix</code> para sockets locales), cruzando el inodo con <code>/proc/&lt;pid&gt;/fd</code>.

</details>

## Lo que acabas de aprender

Un proceso se puede observar desde fuera con `/proc`: nombre, entorno, descriptores, estado, contadores de E/S y memoria. `lsof` y `ss` son vistas cómodas de los mismos datos. Todo eso está disponible para el mismo usuario sin depurar nada.

Lo que no se ve desde ahí es el contenido de las variables y el flujo de ejecución: para eso hace falta `ptrace`, que es lo que usan `gdb` y `strace`, y que deja rastro (04/05). En Windows el equivalente es el Administrador de tareas, Process Explorer, `Get-Process`, ETW y Process Monitor, que leen estructuras del kernel en lugar de ficheros virtuales; y las protecciones anti-trazado de los juegos atacan justo esa vía de observación, porque quien puede leer `/proc` o abrir un handle puede saber qué está haciendo el proceso.

## Ejercicios

1. Abre un fichero, bórralo y comprueba que `/proc/<pid>/fd` lo muestra con `(deleted)`.
2. Lanza `obs` en una terminal y mata el proceso con `kill -STOP`; mira `state` y `wchan` en `/proc`.
3. Compara `rchar` de `obs` con el de `calc` recién arrancado.

## Para profundizar

- `man 5 proc`, `man 1 lsof`, `man 8 ss`.
- [Memoria virtual](03-memoria-virtual.md) para `smaps` y `Pss`.
- [Procesos](01-procesos.md) para el resto de campos de `status`.

## Fuentes

- `proc(5)`, `lsof(8)`, `ss(8)`.
- Salidas capturadas con GCC 14.2.0, lsof 4.99.4 y iproute2 sobre `labs/calc/obs`.
