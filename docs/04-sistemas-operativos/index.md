# 04 — Internals de sistemas operativos: Windows y Linux

**Nivel:** intermedio · **Duración:** 18 h · **Prerrequisitos:** 02, 03

Un binario no flota en el vacío: pide memoria, abre archivos, crea hilos y habla con el kernel. Sin entender esa capa, un `call` a `ReadFile` es una caja negra, y un anti-cheat que enumera handles parece brujería. Este módulo abre la caja en las dos plataformas que te vas a encontrar.

## Objetivos

1. Distinguir proceso, hilo y sus estructuras internas en Windows y Linux.
2. Explicar la memoria virtual, la paginación y el fallo de página.
3. Describir el paso de modo usuario a modo núcleo en una syscall.
4. Explicar cómo el cargador resuelve imports, reubicaciones y TLS en PE y en ELF.
5. Leer la actividad de un proceso con herramientas de sistema en ambas plataformas.

## 1. Proceso e hilo

| | Windows | Linux |
|---|---|---|
| Proceso | `EPROCESS` | `task_struct` (+ `mm_struct`) |
| Hilo | `ETHREAD` | `task_struct` (comparte `mm`) |
| Datos por proceso | PEB | `mm_struct`, `files_struct` |
| Datos por hilo | TEB | `task_struct` (pila, TLS) |
| Identificador | PID / TID (handles) | PID / TID (enteros) |
| Creación | `CreateProcess` | `fork` + `execve` (o `clone`) |

Un proceso es el **contenedor**: espacio de direcciones, handles, token de seguridad. Un hilo es la **unidad de ejecución**: pila propia, contexto de registros, TLS.

Linux no distingue tanto: un hilo es un `task_struct` que comparte `mm_struct` con otros. Por eso `clone()` con flags permite desde un proceso casi independiente hasta un hilo con memoria compartida.

## 2. Memoria virtual

Cada proceso tiene su espacio de direcciones, dividido en páginas (4 KiB en x86-64). La traducción la hace la MMU con tablas multinivel:

```
x86-64, 4 niveles:
CR3 → PML4 (512 entradas) → PDPT → PD → PT → página de 4 KiB
                                      └→ 2 MiB si se para en PD
                          └→ 1 GiB si se para en PDPT
```

Cuando accedes a una página no presente, se produce un **page fault**. El SO decide: cargar del disco, asignar cero, copiar al escribir (COW) o matar el proceso. En Windows se ve como `0xC0000005` (access violation); en Linux, como `SIGSEGV`.

Herramientas para verlo:

```bash
cat /proc/self/maps          # regiones mapeadas del proceso
pmap -x <pid>                # resumen con RSS
```

En Windows: `VirtualQueryEx`, la pestaña *Memory* de Process Explorer o `!vad` en WinDbg (kernel).

## 3. Modo usuario y modo núcleo

- **Ring 3**: tu código. No puede ejecutar instrucciones privilegiadas ni tocar memoria del kernel.
- **Ring 0**: kernel. Todo.

Para pedir algo, **syscall**:

| | Linux x86-64 | Windows x64 |
|---|---|---|
| Número | `rax` | `eax` |
| Instrucción | `syscall` | `syscall` |
| Argumentos | `rdi, rsi, rdx, r10, r8, r9` | `rcx, rdx, r8, r9` (+ pila) |
| Retorno | `rax` (negativo = error) | `rax` (`NTSTATUS`) |
| Tabla | `sys_call_table` | **SSDT** |

Detalles que desconciertan al principiante:

- **WOW64**: un proceso de 32 bits en Windows 64 no llama al kernel directamente; pasa por `wow64cpu.dll` y una transición distinta. Verás dos `ntdll` en el mapa.
- **vDSO** (Linux): algunas llamadas (`gettimeofday`, `clock_gettime`) se resuelven en espacio de usuario sin entrar al kernel. Si no ves la syscall en `strace`, puede ser esto.
- **Syscalls directas**: malware y cheats llaman a `syscall` sin pasar por `ntdll` para evitar hooks. Es una técnica que se detecta comparando el flujo de llamadas.

## 4. Cargadores

### PE (Windows)

1. Lee cabeceras DOS/NT, mapea secciones en memoria.
2. Aplica **reubicaciones** si ASLR está activo.
3. Resuelve la **IAT** recorriendo la tabla de imports (por nombre o por ordinal).
4. Ejecuta los **TLS callbacks** (código antes de `main`, muy usado en ofuscación).
5. Ejecuta `DllMain` de las DLLs cargadas y salta al entrypoint.

### ELF (Linux)

1. `ld.so` mapea los segmentos `PT_LOAD`.
2. Procesa `.dynamic`: dependencias, símbolos, `RELRO`.
3. Rellena la **GOT** con las direcciones resueltas (lazy o eager con `BIND_NOW`).
4. Ejecuta `.init_array` (constructores de C++).
5. Salta a `_start`, que llama a `__libc_start_main`, que llama a `main`.

**Consecuencia práctica:** un `call` a `printf` en el listado suele ir a la PLT, no al código de libc. La primera vez salta al resolutor dinámico; después, la GOT ya tiene la dirección real.

## 5. Objetos, handles y permisos

- **Windows**: todo recurso es un objeto del *Object Manager* (proceso, hilo, archivo, clave, mutex). Un **handle** es un índice a la tabla del proceso, con permisos concretos (`PROCESS_VM_READ`, `THREAD_SUSPEND_RESUME`…). Los anti-cheats interceptan la apertura de handles con `ObRegisterCallbacks`.
- **Linux**: todo es un archivo (`/proc`, `/dev`, sockets). Los permisos vienen de `uid/gid`, capabilities y `seccomp`. `ptrace` permite leer memoria de otro proceso, pero Yama (`/proc/sys/kernel/yama/ptrace_scope`) lo restringe.

## 6. Servicios, arranque y persistencia

| | Windows | Linux |
|---|---|---|
| Servicio | SCM (`services.msc`, `sc.exe`) | unidad systemd |
| Arranque | registro + servicios + tareas | systemd + init scripts |
| Logs | Event Log, ETW | journald, `dmesg` |
| Config | Registro (hives) | `/etc`, unidades `.service` |

Esta tabla vuelve en el módulo 13: la persistencia de malware es la misma idea con distinto formato (`Run` vs unit, tarea programada vs `cron`).

## 7. Telemetría

- **Windows**: **ETW** (Event Tracing for Windows). Proveedores como `Microsoft-Windows-Kernel-Process` dan eventos de proceso, imagen y red. Sysmon los empaqueta.
- **Linux**: **eBPF** con `bpftrace` o `perf`. Se engancha a tracepoints y kprobes sin módulo.

Un EDR y un anti-cheat viven de esto. Sin telemetría no hay detección, solo firmas.

## Laboratorio guiado

**Linux (VM-A)**

1. Traza un binario propio:

   ```bash
   strace -f -e trace=openat,mmap,read,write ./m_arm 2>&1 | head -30
   ```

2. Mapa de memoria de tu propio proceso:

   ```bash
   cat /proc/self/maps | head -20
   ```

3. Escribe un programa que haga `mmap` de 1 MiB, escriba y cambie a `PROT_EXEC` con `mprotect`; traza con `strace` y localiza las tres llamadas.

4. Aislamiento: `unshare -pf --mount-proc bash` y comprueba que dentro eres PID 1. Crea un cgroup v2 y limita la CPU de un proceso propio.

5. Servicio: escribe una unidad de usuario que ejecute tu binario, arráncala con `systemctl --user start` y lee `journalctl --user -u`.

6. Telemetría: `sudo bpftrace -e 'tracepoint:syscalls:sys_enter_openat { printf("%s %s\n", comm, str(args->filename)); }'` mientras abres un archivo.

**Windows (VM-B)**

7. Process Explorer sobre `notepad.exe`: pestañas *Performance*, *Threads*, *TCP/IP*. Anota handles e hilos.

8. `listdlls notepad.exe` y `handle -p notepad.exe` (Sysinternals). Identifica qué DLLs carga y qué handles tiene abiertos.

9. Con Python y `psutil`, lista procesos, hilos y RSS; exporta a CSV.

10. En PE-bear, abre un `.exe` propio y localiza la IAT: qué funciones, en qué orden, qué DLL.

11. Dibuja el recorrido de `ReadFile`: `kernel32!ReadFile` → `ntdll!NtReadFile` → `syscall` → kernel. Anota en qué punto un hook de user-mode podría interceptar.

## Ejercicios

1. ¿Cuántas entradas tiene una tabla de páginas de 4 niveles para cubrir 1 GiB?
2. ¿Qué diferencia hay entre un handle heredado y uno duplicado?
3. ¿Por qué un TLS callback se ejecuta antes de `main`?
4. ¿Qué ve un anti-cheat de kernel que no ve uno de user mode?
5. ¿Por qué `strace` no muestra `clock_gettime` en algunos programas?

### Soluciones

1. 512³ entradas de 4 KiB, o una sola entrada de 1 GiB en el nivel PDPT.
2. El heredado se comparte al crear el proceso hijo; el duplicado se crea explícitamente y puede tener otros permisos.
3. Porque el cargador los invoca durante la inicialización del proceso, antes de transferir el control al entrypoint.
4. Handles abiertos por otros procesos, hilos ocultos, páginas con permisos anómalos, drivers cargados y manipulaciones de estructuras del kernel.
5. Porque el kernel expone esa función en la **vDSO** y se resuelve sin syscall.

## Autoevaluación

1. **¿Qué estructura representa un proceso en Windows?** → `EPROCESS`.
2. **¿Qué es un page fault?** → Excepción por acceso a una página no presente; el SO la resuelve o termina el proceso.
3. **¿Qué registro lleva el número de syscall en Linux x86-64?** → `rax`.
4. **¿Qué es la SSDT?** → Tabla de descriptores de servicio del kernel de Windows.
5. **¿Por qué WOW64 confunde al analizar?** → Procesos de 32 bits con transiciones propias y dos `ntdll`.
6. **¿Qué tabla rellena el cargador ELF para las funciones externas?** → La GOT (con ayuda de la PLT).

## Checklist de dominio

- **Puedo explicar**: proceso/hilo, paginación, syscall, carga de PE y ELF, handles.
- **Puedo hacer**: trazar syscalls, mapear memoria y enumerar handles de un proceso propio.
- **Puedo demostrar**: diagrama usuario→kernel de una llamada concreta, con evidencia de `strace` y Process Explorer.

**Criterio de avance:** explicar sin notas qué ocurre desde `fopen` hasta el `read` del kernel, y desde `CreateFile` hasta `NtCreateFile`.

## Tiempo estimado

| Tarea | Horas |
|---|---|
| Procesos, memoria y syscalls | 6 |
| Cargadores y objetos | 4 |
| Laboratorio Linux | 4 |
| Laboratorio Windows | 3 |
| Ejercicios y autoevaluación | 1 |

## Fuentes

- [R09 Cisco NetAcad: OS Basics](https://www.netacad.com/courses/os-it/ndg-os-basics) — propietario; solo enlace.
- [R10 Stallings, *Operating Systems*](https://archive.org/details/operatingsystems0007stal) — copyright; referencia de capítulos 3, 8 y 9.
- Microsoft Learn: ETW, objetos del kernel, WOW64 (CC BY 4.0; **verificar página concreta**).
- Documentación del kernel de Linux (`man 7 namespaces`, `man 5 proc`, `man 2 ptrace`).
- [R06 · La pila del proceso](../traducciones/r06-x86-64/pila-de-proceso.md) — base para entender marcos de llamada e hilos.
- Contenido original del curso bajo CC BY-NC-SA 4.0.

## Mapa del módulo

- [01 · Procesos](01-procesos.md) — **disponible**: `fork`, `exec`, zombis y `/proc`.
- [02 · Hilos y sincronización](02-hilos.md) — **disponible**: pthreads, carreras, mutex y TSan.
- [03 · Memoria virtual](03-memoria-virtual.md) — **disponible**: paginación, COW y `smaps`.
- [04 · Llamadas al sistema](04-syscalls.md) — **disponible**: `strace`, `syscall()` y asm.
- [05 · Usuario y kernel](05-user-vs-kernel.md) — **disponible**: anillos, `ptrace` y capacidades.
- [06 · Carga de binarios](06-carga-de-binarios.md) — **disponible**: cargador, `LD_PRELOAD` y RELRO.
- [07 · Observabilidad](07-observabilidad.md) — **disponible**: `/proc`, `lsof` y `ss`.
- [08 · Protecciones](08-protecciones.md) — **disponible**: ASLR, PIE, NX, canario y Fortify.
