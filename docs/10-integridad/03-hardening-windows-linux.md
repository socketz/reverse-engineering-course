# Hardening en Windows y Linux: opciones de montaje, seccomp y mitigaciones del PE

**Nivel:** avanzado · **Duración:** 4 h · **Prerrequisitos:** 10/01, 04/05, 01/06

```text
$ grep -E " /tmp " /proc/mounts
tmpfs /tmp tmpfs rw,nosuid,nodev,noexec,relatime,size=524288k,inode64 0 0
$ ./seccomp; echo "exit=$?"
seccomp activo
Bad system call (core dumped)
exit=159
$ x86_64-w64-mingw32-objdump -p win_demo.exe | grep -A3 DllCharacteristics
DllCharacteristics	00000160
				HIGH_ENTROPY_VA
				DYNAMIC_BASE
				NX_COMPAT
```

El hardening consiste en reducir todo lo que un proceso comprometido puede llegar a hacer en el sistema en que corre ahora mismo ya. En Linux se hace con opciones de montaje, Yama, seccomp y capacidades; en Windows, con mitigaciones que el enlazador marca en el PE y con privilegios que se quitan. Esta página prueba las primeras en el contenedor y lee las segundas en un PE compilado con MinGW.

## Qué vas a saber hacer

- Leer las opciones de montaje de `/tmp` y explicar `noexec`, `nosuid` y `nodev`.
- Comprobar el alcance de `ptrace` con Yama y `hidepid`.
- Instalar un filtro seccomp que mate el proceso ante una syscall concreta.
- Leer las `DllCharacteristics` de un PE y qué mitigación es cada bit.
- Distinguir lo verificado en el contenedor de lo que necesita una VM Windows.

## Paso 1 — Opciones de montaje

```bash
grep -E " /tmp | /dev/shm " /proc/mounts
```

**Antes de ejecutarlo.** `/tmp` es un tmpfs. ¿Qué opciones de montaje tiene?

**Qué deberías ver.**

```text
shm /dev/shm tmpfs rw,nosuid,nodev,noexec,relatime,size=1048576k,inode64 0 0
tmpfs /tmp tmpfs rw,nosuid,nodev,noexec,relatime,size=524288k,inode64 0 0
```

`nosuid`: los bits setuid/setgid se ignoran en ese sistema de ficheros. `nodev`: no se interpretan dispositivos especiales. `noexec`: no se puede ejecutar nada desde ahí. `relatime`: actualiza el tiempo de acceso con criterio.

Esas tres opciones son hardening barato: si un atacante deja un binario en `/tmp`, no puede ejecutarlo directamente; si deja un script con setuid, no le sirve. Y como `/tmp` es tmpfs, tampoco sobrevive a un reinicio.

Ese montaje de `/tmp` es justo el que trae Docker por defecto, y es un buen ejemplo de hardening aplicado sin que el usuario lo note: el contenedor no puede ejecutar desde `/tmp` aunque quiera. En un sistema de escritorio, en cambio, `/tmp` suele montarse sin `noexec`, y ahí es donde aparecen los binarios que se ejecutan desde ahí.

Ese `relatime` es una optimización de rendimiento: no actualiza el tiempo de acceso en cada lectura, solo cuando es anterior al de modificación. No es hardening, pero aparece en la misma línea y conviene saber qué significa.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué impide cada una de las opciones `nosuid`, `nodev` y `noexec`?</summary>

<code>nosuid</code> ignora setuid/setgid; <code>nodev</code> ignora dispositivos; <code>noexec</code> impide ejecutar.

</details>
## Paso 2 — Yama y `hidepid`

```bash
cat /proc/sys/kernel/yama/ptrace_scope
grep -c hidepid /proc/mounts
```

**Antes de ejecutarlo.** `ptrace_scope` ya se vio en 04/05. ¿Qué valor tiene y está `hidepid` activo?

**Qué deberías ver.**

```text
1
0
```

`ptrace_scope = 1`: solo se puede trazar a los descendientes. Es lo que obligó al trainer de 09/03 a hacer `fork`. Y `hidepid` no aparece en `/proc/mounts` (0 coincidencias): cualquier proceso puede listar los procesos de otros usuarios en `/proc`.

`hidepid=2` en el montaje de `/proc` oculta los procesos de otros usuarios. Es útil en un servidor multiusuario, pero rompe herramientas como `ps` para usuarios normales. En un contenedor de un solo usuario no aporta nada.

Ese `0` de `hidepid` es una decisión de diseño deliberada del contenedor: con un solo usuario, ocultar procesos no aporta seguridad y rompería `ps`. En un servidor compartido, en cambio, `hidepid=2` es una medida razonable contra el reconocimiento de procesos ajenos.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué hace `ptrace_scope = 1` y qué hace `hidepid=2`?</summary>

<code>ptrace_scope=1</code> solo permite trazar descendientes; <code>hidepid=2</code> oculta procesos de otros usuarios.

</details>
## Paso 3 — Un filtro seccomp

```bash
gcc -O0 -o seccomp seccomp.c
./seccomp; echo "exit=$?"
```

**Antes de ejecutarlo.** El programa instala un filtro que mata el proceso si llama a `getpid` (syscall 39). Después escribe un mensaje y llama a `getpid`. ¿Qué pasa?

**Qué deberías ver.**

```text
seccomp activo
Bad system call (core dumped)
exit=159
```

El mensaje `seccomp activo` sale porque `write` está permitida. Después `syscall(__NR_getpid)` dispara el filtro, que devuelve `SECCOMP_RET_KILL_PROCESS`: el kernel mata el proceso con `SIGSYS` (señal 31), y el shell informa `exit=159` (128 + 31).

Ese filtro es el mismo mecanismo que usan los contenedores y los navegadores para limitar syscalls. En un anti-cheat, seccomp puede impedir que el proceso del juego abra ficheros o use `ptrace`, a costa de romper funcionalidad legítima si el filtro es demasiado estricto.

Ese `SECCOMP_RET_KILL_PROCESS` es la respuesta más dura del filtro: no devuelve un error, mata. Otras respuestas posibles son `SECCOMP_RET_ERRNO` (devuelve `EPERM`) o `SECCOMP_RET_TRAP` (manda `SIGSYS` capturable). Elegir una u otra depende de si se quiere matar o solo denegar.

Ese filtro se puede hacer más fino: permitir solo las syscalls que el programa necesita y devolver `EPERM` en el resto. Es lo que hace un sandbox de navegador o un contenedor con perfil seccomp. El coste es que hay que mantener la lista de syscalls permitidas por arquitectura.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué señal mata el proceso y por qué el código de salida es 159?</summary>

<code>SIGSYS</code> (31); el código es 128 + 31 = 159.

</details>
## Paso 4 — Capacidades

```bash
grep CapEff /proc/self/status
```

**Antes de ejecutarlo.** ¿Qué capacidades tiene el proceso y cuáles faltan?

**Qué deberías ver.**

```text
CapEff:	00000000000000cb
```

`0xcb` = `CHOWN`, `DAC_OVERRIDE`, `FOWNER`, `SETGID`, `SETUID`. Faltan `CAP_SYS_PTRACE` (bit 19) y `CAP_SYS_MODULE` (bit 16). Es el conjunto mínimo que necesita un contenedor para funcionar como root sin poder trazar procesos ajenos ni cargar módulos.

El hardening de capacidades es quitar todo lo que no se necesita: un proceso que solo sirve páginas web no necesita `CAP_SYS_ADMIN`; un juego no necesita `CAP_NET_RAW` salvo que use raw sockets.

Ese conjunto `0xcb` es el que Docker concede por defecto a un contenedor root: suficiente para instalar paquetes y cambiar permisos, pero sin poder tocar el kernel ni trazar procesos ajenos. Es un buen ejemplo de mínimo privilegio aplicado por defecto.

Ese desglose se hace con `capsh --decode=0xcb` si está instalado, o a mano bit a bit. El resultado es la lista de lo que el proceso puede hacer; el hardening consiste en quitar de esa lista todo lo que no use.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué dos capacidades faltan en `0xcb` y qué impide cada una?</summary>

<code>CAP_SYS_PTRACE</code> (trazar procesos ajenos) y <code>CAP_SYS_MODULE</code> (cargar módulos).

</details>
## Paso 5 — Las mitigaciones del PE

```bash
x86_64-w64-mingw32-gcc -O2 -o win_demo.exe win_demo.c
x86_64-w64-mingw32-objdump -p win_demo.exe | grep -A3 DllCharacteristics
```

**Antes de ejecutarlo.** El PE tiene un campo `DllCharacteristics` con bits de mitigación. ¿Cuáles están activos?

**Qué deberías ver.**

```text
DllCharacteristics	00000160
				HIGH_ENTROPY_VA
				DYNAMIC_BASE
				NX_COMPAT
```

`0x160` = `HIGH_ENTROPY_VA` (`0x20`) + `DYNAMIC_BASE` (`0x40`) + `NX_COMPAT` (`0x100`). `DYNAMIC_BASE` es ASLR; `NX_COMPAT` es DEP (páginas no ejecutables); `HIGH_ENTROPY_VA` usa más bits de aleatoriedad en la base.

No está `GUARD_CF` (`0x4000`), que activa Control Flow Guard. Tampoco aparece `CETCOMPAT` (`0x8000`). Un binario compilado con MSVC y `/guard:cf` sí los tendría; MinGW no los pone por defecto.

Ese `0x160` es el conjunto que MinGW pone por defecto: ASLR, DEP y alta entropía. Un binario de MSVC con `/guard:cf` añadiría `0x4000` y con CET añadiría `0x8000`; leer el campo con `objdump -p` es la forma rápida de saber qué mitigaciones tiene un PE sin abrirlo en Windows.

Ese campo se lee siempre con `objdump -p` o con un editor de PE; no hace falta ejecutar el binario. Por eso sirve para clasificar muestras o para comprobar si un build tiene las mitigaciones que debería.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué mitigación es cada uno de los bits `0x20`, `0x40` y `0x100`?</summary>

<code>0x20</code> HIGH_ENTROPY_VA, <code>0x40</code> DYNAMIC_BASE (ASLR), <code>0x100</code> NX_COMPAT (DEP).

</details>
## Paso 6 — Lo que no se puede verificar aquí

```bash
python3 -c "print('sin VM Windows: Authenticode, SeDebugPrivilege y SetProcessMitigationPolicy quedan como pendientes de verificar')"
```

**Antes de ejecutarlo.** ¿Qué parte del hardening de Windows necesita una máquina real?

**Qué deberías ver.**

```text
sin VM Windows: Authenticode, SeDebugPrivilege y SetProcessMitigationPolicy quedan como pendientes de verificar
```

Sin VM Windows no se puede comprobar la firma Authenticode de un ejecutable (`Get-AuthenticodeSignature`), ni el privilegio `SeDebugPrivilege` de un proceso, ni una política de mitigación aplicada en tiempo de ejecución con `SetProcessMitigationPolicy`. Lo que sí se puede es leer los bits del PE, como en el paso 5, y explicar qué hace cada uno.

Esa distinción se declara siempre en voz alta: lo verificado en este contenedor es el montaje, Yama, seccomp, capacidades y los bits del PE; lo demás queda marcado como pendiente de verificar en una VM.

Esa lista de pendientes es también la lista de prácticas para quien tenga una VM Windows: firmar un ejecutable propio con un certificado de prueba y comprobar la firma con `Get-AuthenticodeSignature`; abrir un proceso con `SeDebugPrivilege` y ver qué cambia; y aplicar una mitigación con `SetProcessMitigationPolicy` y leerla de vuelta. Todo sobre binarios propios y en una VM aislada.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué tres cosas de Windows quedan pendientes sin VM?</summary>

Authenticode, &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;SeDebugPrivilege&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt; y &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;SetProcessMitigationPolicy&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;.

</details>
## Lo que acabas de aprender

El hardening de Linux se hace con opciones de montaje (`nosuid`, `nodev`, `noexec`), Yama (`ptrace_scope`), `hidepid`, seccomp y capacidades. El de Windows, con bits del PE (`DYNAMIC_BASE`, `NX_COMPAT`, `HIGH_ENTROPY_VA`, `GUARD_CF`) y con privilegios que se conceden con cuidado.

En ambos casos la idea de fondo es exactamente la misma: quitar lo que no se necesita y limitar lo que queda. Y declarar siempre qué se ha verificado y qué no.

## Cómo se corrige

El montaje se corrige mirando `/proc/mounts` y comprobando que las tres opciones están presentes; si no, se remonta o se elige otro directorio. Yama se corrige leyendo `/proc/sys/kernel/yama/ptrace_scope`; si es 0, cualquier proceso puede trazar a cualquiera.

El filtro seccomp se corrige comprobando que `PR_SET_NO_NEW_PRIVS` se llama antes (sin él, el filtro falla con `EACCES`) y que el número de syscall es el correcto para la arquitectura. Y el PE se corrige comparando el campo `DllCharacteristics` antes y después de enlazar con las opciones de mitigación.

## Ejercicios

1. Cambia el filtro seccomp para matar en `write` y comprueba que no sale ni el mensaje.
2. Compila `win_demo.exe` con `-Wl,--dynamicbase,--nxcompat` y compara el campo.
3. Desglosa `0xcb` bit a bit y escribe el nombre de cada capacidad.

## Para profundizar

- [User-mode frente a kernel-mode](01-user-vs-kernel.md) y [Telemetría](02-telemetria-heartbeat.md).
- [Un detector propio](04-detector-propio.md).
- `proc(5)`, `seccomp(2)`, `prctl(2)` y la documentación de PE de Microsoft.

## Fuentes

- Salidas capturadas con GCC 14.2.0, MinGW-w64, binutils y Python 3.13 sobre `labs/integridad/`.
- Contenido original del curso bajo CC BY-NC-SA 4.0.
