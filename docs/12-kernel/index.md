# 12 — Avanzado: kernel en Windows y Linux

**Nivel:** avanzado · **Duración:** 28 h · **Prerrequisitos:** 10 y 11.1–11.3

En ring 0 no hay sandbox. Un fallo no mata un proceso: mata la máquina. Por eso el análisis de kernel exige método, dos VMs y la disciplina de no ejecutar nada que no entiendas. A cambio, es donde vive la parte del anti-cheat que de verdad ve el sistema.

## Objetivos

1. Configurar depuración de kernel con dos VMs.
2. Analizar un driver WDM: `DriverEntry`, IRP, IOCTL, device objects.
3. Explicar el equivalente Linux: LKM, `file_operations`, `ioctl`.
4. Usar ftrace, kprobes y eBPF para observar sin módulo.
5. Automatizar con Ghidra headless y emulación.

## 1. Entorno de depuración

**Windows (host + VM):**

```text
bcdedit /debug on
bcdedit /dbgsettings net hostip:192.168.56.1 port:50000 key:1.2.3.4
bcdedit /set testsigning on      # solo en la VM de pruebas
```

En el host: WinDbg → *Attach to kernel* → Net → puerto y clave. Verificación: `break` en `nt!DbgBreakPoint`.

**Linux (QEMU + gdb):**

```bash
qemu-system-x86_64 -kernel bzImage -append "console=ttyS0 nokaslr" \
  -drive file=rootfs.img,format=raw -s -S -nographic
gdb vmlinux -ex "target remote :1234"
```

`nokaslr` simplifica las direcciones; en producción se trabaja con KASLR activo y offsets.

## 2. WDM: flujo de una petición

```
usuario: DeviceIoControl(h, IOCTL_X, in, n, out, m, &ret, NULL)
   ↓
I/O Manager crea IRP (IRP_MJ_DEVICE_CONTROL)
   ↓
DriverEntry registró MajorFunction[IRP_MJ_DEVICE_CONTROL] = DispatchIoctl
   ↓
DispatchIoctl: valida, copia, responde, IoCompleteRequest
```

### Métodos de buffer

| Método | Quién copia | Riesgo |
|---|---|---|
| `METHOD_BUFFERED` | el I/O Manager | bajo, copia doble |
| `METHOD_IN_DIRECT` / `OUT_DIRECT` | MDL | medio |
| `METHOD_NEITHER` | el driver | **alto**: punteros de usuario sin validar |

`METHOD_NEITHER` es el clásico «escribe donde yo diga»: si el driver no usa `ProbeForWrite`, el usuario pasa cualquier dirección.

### Decodificar un IOCTL

```c
#define IOCTL_X CTL_CODE(FILE_DEVICE_UNKNOWN, 0x800, METHOD_BUFFERED, FILE_ANY_ACCESS)
```

`CTL_CODE` empaqueta:

| Bits | Campo |
|---|---|
| 16–31 | DeviceType |
| 14–15 | Access |
| 2–13 | Function |
| 0–1 | Method |

Con el valor en hexágono y esta tabla, se reconstruye el `switch` del driver sin ejecutarlo.

## 3. Protecciones del propio kernel

| Mecanismo | Qué impide |
|---|---|
| **PatchGuard (KPP)** | parchear estructuras del kernel |
| **HVCI / VBS** | código no firmado en ring 0 |
| **DSE** | cargar drivers sin firma |
| **CET** | ROP en kernel (parcial) |
| **KASLR** | direcciones fijas |

Un AC o un rootkit conviven con todo esto; por eso el análisis moderno mira **comportamiento** y **telemetría**, no solo estructuras.

## 4. Linux: LKM

```c
#include <linux/module.h>
#include <linux/fs.h>

static long mi_ioctl(struct file *f, unsigned int cmd, unsigned long arg) {
    if (cmd == 0x8001) { /* validar siempre */ }
    return 0;
}
static const struct file_operations fops = {
    .owner = THIS_MODULE, .unlocked_ioctl = mi_ioctl,
};
static int __init init(void) { return register_chrdev(240, "mio", &fops); }
static void __exit fini(void) { unregister_chrdev(240, "mio"); }
module_init(init); module_exit(fini);
MODULE_LICENSE("GPL");
```

- `insmod`, `dmesg`, `rmmod`.
- Depuración: QEMU con `-s -S`, o `kgdb`.
- Observabilidad: `ftrace`, `kprobes`, `bpftrace`.

## 5. eBPF

Programas verificados que se enganchan a eventos: tracepoints, kprobes, LSM, XDP, TC. Se cargan con `bpf()` y se inspeccionan con `bpftool prog list`, `bpftool map dump`.

- Ventaja: sin módulo, sin reinicio.
- Riesgo: un rootkit eBPF oculta información sin dejar módulo; se detecta comparando el estado real con el reportado.

## 6. Rootkits y detección

| Técnica | Cómo se detecta |
|---|---|
| Ocultar proceso (unlink de lista) | recorrer `EPROCESS`/`task_struct` por otra vía |
| Hook de syscall | comparar punteros con la tabla original |
| Hook de SSDT/IDT | verificar rangos de direcciones |
| Driver no firmado | `lm`, firma, catálogo |
| Módulo oculto | `/proc/modules` vs `sysfs` vs memoria |

La detección se basa en **inconsistencias entre vistas**, no en una firma.

## 7. Primitivas de explotación (concepto)

- **UAF**: objeto liberado y reutilizado; se controla el contenido.
- **Pool overflow**: desbordamiento en pool del kernel; adyacencia controlable.
- **IOCTL sin validar**: escritura arbitraria si el driver copia sin comprobar.

En el curso se demuestra en **drivers propios** y se parchea. Nada de terceros.

## 8. Automatización

- **Ghidra headless**: listar handlers de `IRP_MJ_DEVICE_CONTROL` y constantes `CTL_CODE`.
- **Unicorn**: emular una rutina de validación y extraer el valor esperado.
- **angr**: exploración simbólica básica; coste alto.

## Script de ejemplo

```python
# ioctls.py — Jython para Ghidra headless
from ghidra.program.model.symbol import RefType
fm = currentProgram.getFunctionManager()
for f in fm.getFunctions(True):
    name = f.getName().lower()
    if "devicecontrol" in name or "ioctl" in name:
        print("handler:", f.getName(), f.getEntryPoint())
```

Se ejecuta con `analyzeHeadless <proj> <name> -import driver.sys -postScript ioctls.py` y deja la lista de handlers para el informe.

## Laboratorio guiado (cuatro prácticas)

> Todo sobre VMs propias, drivers de ejemplo o drivers escritos por ti. Nada de drivers de terceros ni de sistemas en producción.

### 12.A — Montar y verificar la depuración (3 h)

1. Snapshot de la VM objetivo antes de tocar el arranque.
2. En la VM (PowerShell como administrador):

   ```text
   bcdedit /debug on
   bcdedit /dbgsettings net hostip:192.168.56.1 port:50000 key:1.2.3.4
   bcdedit /set testsigning on
   shutdown /r /t 0
   ```

3. En el host, WinDbg → *File → Attach to kernel → Net*, mismos puerto y clave.
4. Verifica la conexión:

   ```text
   break
   lm
   !drvobj \Driver\Null 3
   ```

   Debes ver la pausa y la lista de módulos. Si no conecta: firewall del host, clave distinta, o la VM arrancó sin `debug on`.
5. Documenta en `labs/12/12A.md`: versiones, clave usada (sin secretos reales), salida de `lm` y tiempo de conexión.

**Entregable:** captura de `lm` con el break activo y la tabla de troubleshooting.

| Síntoma | Causa probable |
|---|---|
| «Waiting to reconnect…» | firewall o IP del host |
| Conecta y no rompe | `debug on` no aplicado |
| Error de firma al cargar driver | `testsigning` off o Secure Boot activo |

### 12.B — Analizar un driver de ejemplo (6 h)

1. Compila el driver de ejemplo `Echo` (WDK) para x64 en modo test.
2. Cópialo a la VM, cárgalo con `sc create`/`sc start` o `devcon`.
3. Localiza su objeto:

   ```text
   !drvobj Echo 3
   !devobj <dirección>
   ```

4. Anota la tabla de dispatch: qué `IRP_MJ_*` implementa y cuáles son `NULL`.
5. Breakpoint en el handler de `IRP_MJ_DEVICE_CONTROL`:

   ```text
   bp <driver>!DispatchIoctl
   g
   ```

6. Desde un programa propio en C, envía un IOCTL con `DeviceIoControl`. En el breakpoint:

   ```text
   !irp @rcx
   dt nt!_IRP @rcx Parameters.DeviceIoControl
   db poi(@rcx+0x...)
   ```

7. Repite con tres IOCTL distintos y completa la tabla:

   | IOCTL | Function | Method | Buffer in | Buffer out | ¿Valida? |
   |---|---|---|---|---|---|

8. Abre el `.sys` en Ghidra, localiza el `switch` y contrasta con la tabla.
9. **No explotes nada**: si el driver no valida, documéntalo y explica el impacto.

**Entregable:** tabla de IOCTL + informe de 2 páginas con la comparación estático/dinámico.

### 12.C — Driver vulnerable propio y su parche (10 h)

1. Escribe un LKM (o un driver WDM) con un `ioctl` que copie datos de usuario a un buffer de 64 bytes **sin comprobar la longitud**. Alternativa en Windows: usa [HackSysExtremeVulnerableDriver](https://github.com/hacksysteam/HackSysExtremeVulnerableDriver) (**GPL-3.0**, driver deliberadamente vulnerable) en tu VM, sin copiar su código al repo.
2. Cárgalo en la VM desechable y envía 32, 64 y 256 bytes. Observa qué pasa con 256 (corrupción, `oops`, caída).
3. Depura con QEMU `-s -S` + gdb (Linux) o WinDbg (Windows): breakpoint en el handler, inspección del buffer y de la pila.
4. **Parchea**: `if (len > sizeof(buf)) return -EINVAL;` (o el equivalente en WDM con `ProbeForWrite`).
5. Recompila, recarga y demuestra que la entrada de 256 bytes ahora devuelve error y el sistema sigue vivo.
6. Documenta el diff y explica qué primitiva había (escritura fuera de límites en pila/pool).

**Entregable:** código vulnerable, parche, diff y evidencia de antes/después.

### 12.D — Detección: módulos y eBPF (5 h)

1. `lsmod`, `/proc/modules`, `sysfs` y `bpftool prog list`: anota qué ves en cada vista.
2. Escribe un script que compare las tres listas y marque discrepancias (módulo en una y no en otra).
3. Carga un módulo propio con nombre inocuo y comprueba que aparece en las tres.
4. Carga un programa eBPF de trazabilidad (`bpftrace -e 'tracepoint:syscalls:sys_enter_openat { printf("%s\n", comm); }'`) y explica por qué no deja módulo.
5. Redacta 5 formas de ocultar un módulo y **cómo se detectaría cada una** (sin implementarlas).

**Entregable:** script de comparación + tabla ocultación/detección.

### 12.E — Automatización e informe (4 h)

1. Ejecuta el script headless sobre el driver del 12.B y guarda la salida.
2. Compara la lista de handlers con la obtenida a mano: ¿coinciden?
3. Informe final de 4–6 páginas con: entorno, método, hallazgos, tabla de IOCTL, parche, limitaciones y declaración ética.

## Ejercicios

1. Decodifica un `IoControlCode` en sus cuatro campos.
2. ¿Por qué `METHOD_NEITHER` es peligroso?
3. Escribe un script que detecte drivers sin `IRP_MJ_CREATE`.
4. ¿Qué ventaja tiene Unicorn frente a ejecutar el binario?
5. Enumera tres límites de la ejecución simbólica.
6. ¿Qué diferencia hay entre PatchGuard y HVCI?

### Soluciones

1. DeviceType (16), Access (2), Function (12), Method (2).
2. Pasa punteros de usuario sin capturar ni validar.
3. Recorrer `MajorFunction` y comprobar punteros nulos.
4. No ejecuta código nativo: emula instrucciones de forma controlada.
5. Explosión de rutas, syscalls, bucles infinitos.
6. PatchGuard vigila estructuras; HVCI impide ejecutar código no firmado.

## Autoevaluación

1. **¿Qué estructura recibe los IOCTL?** → `IRP` con `Parameters.DeviceIoControl`.
2. **¿Qué hace `IoCreateSymbolicLink`?** → Expone el device al usuario.
3. **¿Qué es un BSOD provocado por un driver?** → Fallo no controlado en ring 0.
4. **¿Qué permite `!drvobj Nombre 3`?** → Ver driver y tabla de dispatch.
5. **¿Por qué automatizar con headless?** → Lotes y reproducibilidad.
6. **¿LKM vs eBPF?** → Módulo cargado frente a programas verificados.
7. **¿Cómo se detecta un hook de syscall?** → Comparando punteros con la tabla original.

## Checklist de dominio

- **Puedo explicar**: carga de driver, IRP, IOCTL, LKM y eBPF.
- **Puedo hacer**: depurar kernel en dos VMs y analizar un driver.
- **Puedo demostrar**: script de automatización con su salida.

**Criterio de avance:** informe de driver aprobado + script reproducible.

## Tiempo estimado

| Tarea | Horas |
|---|---|
| Entorno y WDM | 8 |
| Protecciones del kernel | 4 |
| Linux: LKM y eBPF | 6 |
| Análisis y automatización | 6 |
| Informe | 4 |

## Fuentes

- Microsoft Learn: WDK, depuración de kernel, `CTL_CODE` (CC BY 4.0).
- `microsoft/Windows-driver-samples` — **licencia PENDIENTE DE VERIFICAR**.
- [HackSysExtremeVulnerableDriver](https://github.com/hacksysteam/HackSysExtremeVulnerableDriver) — **GPL-3.0**; se usa como binario de práctica en VM, no se copia código.
- [Plataformas de práctica: sección Windows](../anexos/plataformas-practica.md) — Windows Internals CTF y retos de kernel.
- OpenSecurityTraining2 — **licencia por curso PENDIENTE DE VERIFICAR**.
- Documentación del kernel de Linux: ftrace, kprobes, eBPF.
- Contenido original bajo CC BY-NC-SA 4.0.
