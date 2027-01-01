# Procesos: `fork`, `exec` y lo que hay en `/proc`

**Nivel:** básico · **Duración:** 3 h · **Prerrequisitos:** 01/01, 01/07

```text
padre antes: pid=6088
--- hijo (pid=6089 ppid=6088)
Name:   proc
State:  R (running)
Pid:    6089
PPid:   6088
Threads: 1
```

Un proceso no es un programa: es un programa en ejecución con su propio PID, su memoria y su estado. El programa `proc` se ha dividido en dos: el padre conserva `6088` y el hijo recibe `6089`, con `PPid` apuntando al padre. Esta página construye esa relación con `fork`, la reemplaza con `exec` y la observa desde `/proc`.

## Qué vas a saber hacer

- Explicar qué comparten padre e hijo después de `fork`.
- Leer los campos de `/proc/<pid>/status` que importan en reversing.
- Distinguir `exec` de `fork` por el PID.
- Reconocer un zombi y saber por qué existe.
- Dibujar un árbol de procesos y matar uno con señales.

## El artefacto

`labs/calc/proc.c` imprime su PID, crea un hijo con `fork`, y ambos leen su propio `/proc/self/status`.

```bash
cd labs/calc
gcc -O0 -g -no-pie -fno-pie -Wall proc.c -o proc
./proc
```

Salida:

```text
padre antes: pid=6088
--- hijo (pid=6089 ppid=6088)
Name:   proc
State:  R (running)
Pid:    6089
PPid:   6088
Threads: 1
el hijo 6089 termino con estado 0
--- padre (pid=6088 ppid=6076)
Name:   proc
State:  R (running)
Pid:    6088
PPid:   6076
Threads: 1
```

El fuente completo está en [assets/codigo/proc.c](../assets/codigo/proc.c), junto con `exec.c` y `zombie.c`.

## Paso 1 — `fork` duplica el proceso

```bash
./proc | head -3
```

**Antes de ejecutarlo.** Después de `fork`, ¿cuántos procesos existen y quién tiene qué PID?

**Qué deberías ver.**

```text
padre antes: pid=6088
--- hijo (pid=6089 ppid=6088)
Name:   proc
```

Existen dos. El padre conserva su PID y `fork` le devuelve el PID del hijo; el hijo recibe un PID nuevo y `fork` le devuelve 0. Por eso el código puede distinguirlos con `if (hijo == 0)`.

El hijo hereda una copia de la memoria del padre, pero no la comparte: escribir en una variable en el hijo no cambia la del padre (*copy-on-write*). También hereda los descriptores de fichero abiertos, lo que explica por qué un `printf` pendiente puede aparecer dos veces si no se vacía el búfer antes del `fork`.

Ese detalle del búfer es la causa de un fallo clásico: si el padre imprime sin `fflush` y luego hace `fork`, el búfer duplicado se vacía dos veces y el mensaje sale repetido. En el programa de ejemplo hay un `fflush(stdout)` justo antes del `fork` por esa razón.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué devuelve `fork` en el padre y qué devuelve en el hijo?</summary>

El PID del hijo; el hijo recibe 0.

</details>

## Paso 2 — `/proc/<pid>/status`

```bash
./proc | sed -n '3,8p'
```

**Antes de ejecutarlo.** ¿Qué información esperas encontrar de un proceso en el sistema de ficheros virtual?

**Qué deberías ver.**

```text
Name:   proc
State:  R (running)
Pid:    6089
PPid:   6088
Threads: 1
```

`/proc` no es un disco: es una vista del kernel que se genera al vuelo, y por eso su contenido cambia entre dos lecturas del mismo fichero aunque nada se haya escrito. Cada proceso tiene un directorio con su nombre, y dentro hay ficheros que se generan al leerlos. El enlace `/proc/self` apunta siempre al proceso que hace la lectura, que es lo que usa el programa para no tener que buscar su propio PID. `status` es el resumen legible; `maps`, el mapa de memoria (01/01); `cmdline`, los argumentos; `exe`, un enlace al binario.

`State` puede ser `R` (ejecutando), `S` (dormido), `D` (esperando E/S), `Z` (zombi) o `T` (detenido). `Threads` cuenta los hilos: 1 aquí, porque `fork` no crea hilos nuevos.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué diferencia hay entre `S` y `D` en el campo `State`?</summary>

<code>S</code> es suspensión interrumpible (espera una señal o un evento); <code>D</code> es espera no interrumpible (E/S), y un proceso en <code>D</code> no responde ni a <code>SIGKILL</code> hasta que termina la operación.

</details>

## Paso 3 — `exec` cambia el programa, no el PID

```bash
gcc -O0 -g -no-pie -fno-pie -Wall exec.c -o exec
./exec
```

**Antes de ejecutarlo.** Si un proceso llama a `exec`, ¿conserva su PID?

**Qué deberías ver.**

```text
hola desde exec
padre pid=6145
hijo 6146 termino con 0
```

El hijo sigue siendo el mismo proceso (mismo PID, misma entrada en `/proc`), pero su imagen se ha sustituido por `/bin/echo`. `exec` no crea un proceso: reemplaza el código, los datos y la pila. Si falla, no vuelve: por eso el código pone `_exit(127)` después.

Esa es la base de la línea de comandos: un shell hace `fork`, y el hijo hace `exec` del programa; si el `exec` falla, el hijo sigue vivo y debe salir con un código de error, que es lo que hace el `_exit(127)` del ejemplo. La combinación `fork` + `exec` es el `CreateProcess` de Windows en dos pasos.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué ocurre con los descriptores de fichero abiertos tras un `exec`?</summary>

Los descriptores siguen abiertos salvo que se marquen como &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;close-on-exec&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;.

</details>

## Paso 4 — El zombi

```bash
gcc -O0 -g -no-pie -fno-pie -Wall zombie.c -o zombie
./zombie
```

**Antes de ejecutarlo.** Si un hijo termina y el padre no llama a `wait`, ¿qué queda?

**Qué deberías ver.**

```text
Name:   zombie
State:  Z (zombie)
padre: hijo 6176 sigue sin recolectar
```

El proceso ha terminado pero su entrada sigue en la tabla de procesos: el padre aún puede consultar su código de salida. Ese es el zombi. No consume memoria ni CPU, pero sí una entrada; si el padre no lo recolecta nunca, se acumulan y agotan la tabla.

Cuando el padre muere, los hijos huérfanos pasan a `init` (o al subreaper) y se recolectan solos. Por eso un zombi persistente suele indicar un proceso padre que no está haciendo su trabajo.

<details class="checkpoint">
<summary>Checkpoint: ¿Por qué un zombi no se puede matar con `kill -9`?</summary>

Porque ya está muerto: solo queda su entrada para que el padre lea el estado; hay que recolectarlo con &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;wait&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;.

</details>

## Paso 5 — El árbol de procesos

```bash
ps -o pid,ppid,stat,comm -p $$
```

**Antes de ejecutarlo.** La shell actual tiene un PID y un PPID. ¿A quién apunta el PPID?

**Qué deberías ver.**

```text
PID    PPID STAT COMMAND
   6182       0 Ss   bash
```

`PPID 0` indica que ese proceso no tiene padre visible: es el primero de su espacio de nombres. En un sistema normal, el PPID de la shell apunta a `systemd`, `sshd` o al terminal que la lanzó.

`STAT` combina estado y banderas: `S` dormido, `s` líder de sesión, `+` en primer plano, `Z` zombi. Con `ps -ef --forest` se ve el árbol completo con la jerarquía dibujada, y con `pstree -p` se obtiene la misma información en formato compacto con los PID entre paréntesis.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué proceso es el padre de todos los procesos en un sistema Linux típico?</summary>

<code>systemd</code> (PID 1) o <code>init</code> en sistemas sin systemd.

</details>

## Paso 6 — Señales y código de salida

```bash
bash -c 'sleep 5 & p=$!; kill -TERM $p; wait $p; echo "exit=$?"'
```

**Antes de ejecutarlo.** `kill -TERM` envía la señal 15. ¿Qué código de salida deja?

**Qué deberías ver.**

```text
exit=143
```

143 = 128 + 15: el proceso terminó por la señal 15, no por un `return`. Esa convención permite al padre distinguir una salida normal de una terminación forzada con `WIFSIGNALED`.

`SIGKILL` (9) no se puede capturar ni ignorar; `SIGTERM` sí. Por eso un proceso que quiere guardar estado antes de morir captura `SIGTERM` y no `SIGKILL`. Y por eso un anti-cheat que recibe `SIGTERM` puede intentar terminar ordenadamente, mientras que un `kill -9` no le da oportunidad de reaccionar.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué código de salida deja un proceso terminado con `kill -9`?</summary>

137 = 128 + 9.

</details>

## El equivalente en Windows

En Windows no existe `fork`. `CreateProcess` recibe el ejecutable, los argumentos y las banderas, y crea el proceso ya con su imagen cargada. No hay un momento en que dos procesos compartan memoria copiada; hay un proceso nuevo desde el principio.

La estructura que lo representa es el **EPROCESS** en el kernel, con el **PEB** en espacio de usuario. El PEB contiene, entre otras cosas, la lista de módulos cargados (de la que habla el módulo 06 al buscar funciones), los parámetros de línea de comandos y el heap del proceso. No hay un `/proc` equivalente: se consulta con `NtQueryInformationProcess`, con WMI o con herramientas como Process Explorer.

Los identificadores también cambian: un proceso tiene un PID y un **handle** para cada operación. Un handle es una referencia con permisos; abrir un proceso con `OpenProcess` y `PROCESS_VM_READ` permite leer su memoria, y con `PROCESS_VM_WRITE` escribirla. Esa es la base de los cheats y de los anti-cheats del módulo 10: no se ataca «el proceso», se ataca un handle con permisos concretos.

Para el análisis, la consecuencia práctica es que en Linux se mira `/proc/<pid>/maps` y en Windows se mira la lista de módulos del PEB o un volcado con `Process Hacker`. El concepto —regiones con permisos, módulos cargados, hilos— es el mismo; las herramientas y los nombres, no.

## Lo que acabas de aprender

Un proceso es un programa con identidad (PID, PPID), memoria y estado. `fork` lo duplica, `exec` sustituye su imagen y `wait` recoge su salida; sin `wait`, el hijo queda como zombi. `/proc` expone todo eso como ficheros, y `ps` lo resume.

En Windows el modelo es distinto: no hay `fork`, sino `CreateProcess`, que crea el proceso y carga la imagen de una vez. El equivalente a `/proc` es el PEB y las herramientas de Sysinternals; el equivalente a `ps` es `Process Explorer` o `wmic process`. La idea —identidad, memoria, estado— es la misma.

Queda un detalle que aparece en cualquier análisis de malware: los procesos pueden ocultarse o inyectarse. En Linux se ve con `ps` y con `/proc`, pero un proceso puede cambiar su nombre (`prctl(PR_SET_NAME)`) y un binario puede borrarse del disco y seguir ejecutándose desde memoria. En Windows, la inyección en otro proceso es la técnica habitual. Saber qué es un proceso y cómo se representa es el requisito para detectar esas manipulaciones.

## Ejercicios

1. Lanza un proceso que ignore `SIGTERM` y comprueba que `kill -9` sí lo termina.
2. Crea un zombi y elimínalo matando al padre.
3. Compara `State` de un proceso que duerme con `sleep` y otro que espera en `read`.

## Para profundizar

- `man 2 fork`, `man 2 execve`, `man 2 wait`, `man 5 proc`, `man 7 signal`.
- Recorrido por `/proc/<pid>/maps` en [01/01](../01-binarios/01-memoria.md).
- `ps -ef --forest` y `pstree`.

## Fuentes

- `proc(5)`, `fork(2)`, `execve(2)`, `wait(2)`, `signal(7)`.
- Microsoft Learn, «Processes and Threads» y «PEB».
- Salidas capturadas con GCC 14.2.0 sobre `labs/calc/proc.c`, `exec.c` y `zombie.c`.
