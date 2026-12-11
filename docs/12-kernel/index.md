# 12 — Avanzado: kernel en Windows y Linux

**Nivel:** avanzado · **Duración:** 28 h · **Prerrequisitos:** 10 y 11.1–11.3

En ring 0 no hay sandbox. Un fallo no mata un proceso: mata la máquina. Por eso el análisis de kernel exige método, dos VMs y la disciplina de no ejecutar nada que no entiendas. A cambio, es donde vive la parte del anti-cheat que de verdad ve el sistema.

## Objetivos

1. Configurar depuración de kernel con dos VMs.
2. Analizar un driver WDM: `DriverEntry`, IRP, IOCTL, device objects.
3. Explicar el equivalente Linux: LKM, `file_operations`, `ioctl`.
4. Usar ftrace, kprobes y eBPF para observar sin módulo.
5. Automatizar con Ghidra headless y emulación.

## 1. Depuración de kernel

```
Host: WinDbg (SDK)
VM objetivo: bcdedit /debug on
             bcdedit /dbgsettings net hostip:192.168.56.1 port:50000 key:1.2.3.4
```

Comandos:

```text
!analyze -v      crash
lm               módulos
!drvobj Nombre 3 tabla de dispatch
!devobj          device object
!irp             petición en curso
bp / ba          breakpoint / acceso a memoria
```

Linux, alternativa completa: QEMU con `-s -S` y `gdb` sobre `vmlinux`, o `kgdb`.

## 2. Anatomía de un driver WDM

```c
NTSTATUS DriverEntry(PDRIVER_OBJECT drv, PUNICODE_STRING reg) {
    IoCreateDevice(drv, 0, &name, FILE_DEVICE_UNKNOWN, 0, FALSE, &dev);
    IoCreateSymbolicLink(&link, &name);
    drv->MajorFunction[IRP_MJ_CREATE] = DispatchCreate;
    drv->MajorFunction[IRP_MJ_DEVICE_CONTROL] = DispatchIoctl;
    return STATUS_SUCCESS;
}
```

- `IRP_MJ_DEVICE_CONTROL` recibe los **IOCTL** en `Parameters.DeviceIoControl.IoControlCode`.
- El código se decodifica con `CTL_CODE(DeviceType, Function, Method, Access)`.
- `METHOD_NEITHER` pasa punteros de usuario sin validar: el clásico «escribe donde yo diga».

## 3. El otro ring 0: LKM

```c
static long mi_ioctl(struct file *f, unsigned int cmd, unsigned long arg) { ... }
static const struct file_operations fops = { .unlocked_ioctl = mi_ioctl };
module_init(...); module_exit(...);
```

Se carga con `insmod`, se ve en `dmesg`, se descarga con `rmmod`. Observabilidad: `ftrace`, `kprobes`, `bpftrace`, `bpftool prog list`.

**eBPF** permite observar (y ocultar) sin módulo; un rootkit eBPF es hoy más común que un LKM malicioso, y Secure Boot no lo detiene. Se estudia cómo se detecta: programas cargados, mapas, y comparación con el estado esperado.

## 4. Firma y Secure Boot

- Windows: WHQL/EV; Linux: `module.sig_enforce` + MOK.
- La firma acredita **origen**, no calidad. Un driver firmado y vulnerable sigue siendo una escalada.

## 5. Automatización

- **Ghidra headless** para listar dispatch handlers y constantes IOCTL.
- **Unicorn** para emular una rutina de validación y extraer el valor esperado.
- **angr** para exploración simbólica básica; coste alto, úsese con criterio.

## Laboratorio guiado

1. Configura las dos VMs y verifica con `break` en `nt!DbgBreakPoint`.
2. Carga un driver de ejemplo (Echo) y localiza `DriverEntry` con `!drvobj`.
3. Breakpoint en `IRP_MJ_DEVICE_CONTROL`, envía un IOCTL desde un programa propio, inspecciona `!irp` y el buffer.
4. Desensambla el driver en Ghidra: switch de IOCTL y `CTL_CODE` de cada uno.
5. Comprueba si valida `SystemBuffer` y qué implica si no (sin explotarlo).
6. Script headless que liste handlers IOCTL y sus constantes.
7. Emula una función de descifrado en Unicorn con entradas controladas.
8. **Linux**: compila un `hola.ko`, cárgalo, y luego un LKM con `ioctl` vulnerable propio; depúralo con QEMU `-s -S` + gdb.
9. `bpftool prog list` y explicación de qué podría ocultar cada programa.
10. Informe de 4–6 páginas.

## Ejercicios

1. Decodifica un `IoControlCode` en sus cuatro campos.
2. ¿Por qué `METHOD_NEITHER` es peligroso?
3. Escribe un script que detecte drivers sin `IRP_MJ_CREATE`.
4. ¿Qué ventaja tiene Unicorn frente a ejecutar el binario?
5. Enumera tres límites de la ejecución simbólica.

### Soluciones

1. DeviceType (16 bits), Access (2), Function (12), Method (2).
2. Pasa punteros de usuario sin capturar ni validar el buffer.
3. Recorrer `MajorFunction` y comprobar el puntero nulo.
4. No ejecuta código nativo: emula instrucciones de forma controlada.
5. Explosión de rutas, llamadas al sistema, bucles infinitos.

## Autoevaluación

1. **¿Qué estructura recibe los IOCTL?** → `IRP` con `Parameters.DeviceIoControl`.
2. **¿Qué hace `IoCreateSymbolicLink`?** → Expone el device al usuario con un nombre.
3. **¿Qué es un BSOD provocado por un driver?** → Fallo no controlado en ring 0.
4. **¿Qué permite `!drvobj Nombre 3`?** → Ver el driver y su tabla de dispatch.
5. **¿Por qué automatizar con headless?** → Análisis por lotes y reproducibilidad.
6. **¿Qué diferencia hay entre LKM y eBPF?** → Módulo cargado frente a programas verificados por el kernel.

## Checklist de dominio

- **Puedo explicar**: carga de driver, IRP, IOCTL, LKM y eBPF.
- **Puedo hacer**: depurar kernel en dos VMs y analizar un driver.
- **Puedo demostrar**: script de automatización con su salida.

**Criterio de avance:** informe de driver aprobado + script reproducible.

## Tiempo estimado

| Tarea | Horas |
|---|---|
| Depuración y WDM | 8 |
| Linux: LKM y eBPF | 6 |
| Análisis y automatización | 8 |
| Laboratorio e informe | 6 |

## Fuentes

- Microsoft Learn: WDK, depuración de kernel (CC BY 4.0).
- `microsoft/Windows-driver-samples` — **licencia PENDIENTE DE VERIFICAR**.
- OpenSecurityTraining2 — **licencia por curso PENDIENTE DE VERIFICAR**.
- Documentación del kernel de Linux: ftrace, kprobes, eBPF.
- Contenido original bajo CC BY-NC-SA 4.0.
