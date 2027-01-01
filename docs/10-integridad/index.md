# 10 — Integridad de sistemas y anti-cheat

**Nivel:** avanzado · **Duración:** 24 h · **Prerrequisitos:** 09

Un anti-cheat de producción y un EDR resuelven el mismo problema: decidir si el sistema está en un estado legítimo, con telemetría incompleta y sin molestar al usuario. Este módulo construye un detector propio, mide sus falsos positivos y estudia las evasiones **para detectarlas**.

## Páginas del módulo

- [01 · User-mode frente a kernel-mode](01-user-vs-kernel.md) — **disponible**: qué ve un monitor.
- [02 · Telemetría y heartbeat](02-telemetria-heartbeat.md) — **disponible**: secuencia, replay, hueco y timeout.
- [03 · Hardening en Windows y Linux](03-hardening-windows-linux.md) — **disponible**: montaje, seccomp y PE.
- [04 · Un detector propio](04-detector-propio.md) — **disponible**: reglas, alertas y línea base.
- [05 · Evasiones y detección](05-evasiones-y-deteccion.md) — **disponible**: nombre, `memfd` y silencio.
- [06 · Evaluación y privacidad](06-evaluacion-privacidad.md) — **disponible**: cobertura, FP y presupuesto de privacidad.
- [07 · Ejercicios](07-ejercicios.md) — **disponible**: cinco cuentas sobre el detector.

## Objetivos

1. Comparar arquitecturas user-mode y kernel-mode con sus compromisos.
2. Diseñar un pipeline de telemetría con heartbeat y correlación.
3. Describir mecanismos de hardening en Windows y en Linux.
4. Construir un detector propio, ético y medible.
5. Evaluar un anti-cheat con criterios de eficacia, falsos positivos y privacidad.

## 1. User-mode frente a kernel-mode

| | User-mode | Kernel-mode |
|---|---|---|
| Ve | su proceso, sus módulos, handles que abre | todo el sistema |
| Coste | bajo, sin BSOD | alto, firma y riesgo |
| Ataque | inyección, unhooking, ocultación | un bug suyo es escalada |
| Legal | simple | telemetría sensible |
| Ejemplos | VAC (parte), AC de juego con servicio | EAC, BattlEye, AC de kernel |

Un AC de kernel no es «más seguro» por definición: es más **visible**. Su superficie de ataque es enorme y su fallo es un pantallazo azul en el peor momento.

## 2. Telemetría: qué se recoge y cómo

Un evento mínimo:

```json
{
  "ts": "2026-12-11T10:00:00.123Z",
  "tipo": "process_start",
  "pid": 4242,
  "ppid": 1234,
  "imagen": "C:\\ruta\\juego.exe",
  "sha256": "…",
  "firma": "válida",
  "usuario": "S-1-5-21-…"
}
```

Diseño del pipeline:

1. **Captura**: ETW/Sysmon en Windows; eBPF/auditd en Linux.
2. **Normalización**: esquema común, timestamps UTC, IDs estables.
3. **Lotes**: envío cada N segundos o M eventos.
4. **Heartbeat**: si no llega en X, se marca `timeout` (cliente caído o manipulado).
5. **Correlación**: reglas en servidor sobre ventanas temporales.
6. **Retención**: lo mínimo necesario, con base legal.

### Por qué el heartbeat importa

Un atacante puede **silenciar** la telemetría. Si el servidor espera latidos y deja de recibirlos, la ausencia es la señal. Diseña el heartbeat con secuencia creciente y ACK para que un replay no sirva.

## 3. Windows: mecanismos reales

### Objetos y handles

Todo recurso es un objeto del *Object Manager*. Un handle lleva permisos: `PROCESS_VM_READ`, `PROCESS_VM_WRITE`, `THREAD_SUSPEND_RESUME`, `PROCESS_CREATE_THREAD`. Un AC vigila quién abre handles de escritura sobre el proceso del juego.

```c
// esquema, no código completo
OB_OPERATION_REGISTRATION reg = {
  .ObjectType = PsProcessType,
  .Operations = OB_OPERATION_HANDLE_CREATE | OB_OPERATION_HANDLE_DUPLICATE,
  .PreOperation = MiPreCall
};
ObRegisterCallbacks(&cb, &reg);
```

En `MiPreCall` se recorta `DesiredAccess` para procesos protegidos. Es la técnica de los AC de kernel en Windows.

### Notificaciones

| Rutina | Evento |
|---|---|
| `PsSetCreateProcessNotifyRoutineEx` | creación/terminación de proceso |
| `PsSetCreateThreadNotifyRoutine` | hilos |
| `PsSetLoadImageNotifyRoutine` | carga de imágenes |

### Integridad

- Hash de secciones ejecutables y comparación con la imagen en disco.
- Comprobación de páginas **RWX** (`VirtualQueryEx`).
- Detección de **hilos ocultos**: comparar la lista de `EPROCESS`/`ETHREAD` con lo que devuelven las APIs.
- `PROCESS_PROTECTION_LEVEL` para protección ligera (no sustituye a un driver).

### ETW y Sysmon

Proveedores útiles: `Microsoft-Windows-Kernel-Process`, `…-Kernel-Image`, `…-Kernel-File`, `…-DNS-Client`. Sysmon los empaqueta con configuración propia (procesos, red, imágenes, hashes).

## 4. Linux: el equivalente

| Pieza | Qué hace | Cómo se configura |
|---|---|---|
| **seccomp-bpf** | filtra syscalls por proceso | programa BPF con allowlist |
| **Yama** | limita `ptrace` | `/proc/sys/kernel/yama/ptrace_scope` |
| **IMA** | integridad de archivos medida | política + appraisal |
| **Firma de módulos** | solo módulos firmados | `module.sig_enforce=1` + MOK |
| **eBPF LSM** | políticas en runtime | programas LSM |
| **fanotify** | eventos de fichero | permisos y notificaciones |

Ejemplo de seccomp (esquema):

```c
scmp_filter_ctx ctx = seccomp_init(SCMP_ACT_KILL);
seccomp_rule_add(ctx, SCMP_ACT_ALLOW, SCMP_SYS(read), 0);
seccomp_rule_add(ctx, SCMP_ACT_ALLOW, SCMP_SYS(write), 0);
seccomp_rule_add(ctx, SCMP_ACT_ALLOW, SCMP_SYS(exit_group), 0);
seccomp_load(ctx);
```

Un AC en Linux se construye con estas piezas, no con un driver. Y en Steam Deck, con Proton de por medio, el modelo cambia otra vez.

## 5. Evaluar un anti-cheat

| Criterio | Métrica | Cómo se mide |
|---|---|---|
| Cobertura | técnicas detectadas / conocidas | matriz de técnicas |
| Falsos positivos | FP por 1000 sesiones | piloto con usuarios reales |
| Sensibilidad | TP / (TP+FN) | pruebas con muestras etiquetadas |
| Coste | ms de CPU por minuto | perfilado en hardware objetivo |
| Superficie | CVEs del propio AC | auditoría y bug bounty |
| Privacidad | datos personales recogidos | revisión legal |

**Umbral práctico:** un AC con 2 FP por 1000 sesiones y 60 % de cobertura suele ser más útil que uno con 0,2 FP y 30 %, porque el coste de expulsar a un inocente es altísimo.

## 6. Modelo de amenaza

| Atacante | Capacidad | Qué le frena |
|---|---|---|
| Curioso | trainer, Cheat Engine | integridad y validación servidor |
| Intermedio | inyección, hooks | detección de handles/hilos |
| Avanzado | driver propio, DMA | kernel AC, atestación, server-side |
| Organizado | hardware externo | límites físicos y economía |

No existe defensa perfecta; existe **coste creciente**.

## 7. Ética

Se construye **detección**, no evasión. Publicar cómo se detecta algo es legítimo; publicar cómo evitarlo, no. La matriz de evasiones se documenta y **no se implementa**: piensas como atacante, entregas como defensor.

## Laboratorio guiado (procesos propios)

1. `victima.exe`: bucle en C++ que expone un valor en memoria.
2. `detector.exe` sobre procesos propios:
   - `IsDebuggerPresent` y `CheckRemoteDebuggerPresent`;
   - `EnumProcessModules` + SHA-256 por módulo;
   - páginas RWX con `VirtualQueryEx`;
   - log JSON con timestamp y `schema_version`.
3. Heartbeat local: sin escritura en 5 s, el registro marca `timeout`.
4. Prueba con debugger adjuntado a **tu** binario y mide eventos.
5. Mide falsos positivos ejecutando software legítimo (navegador, Office, tu IDE).
6. Documenta **cinco evasiones sin implementarlas**, cada una con su mitigación y su coste de detección.
7. Lee el código de R05 (AGPL): identifica tres técnicas y su propósito; cita licencia.
8. Informe de 3 páginas: matriz de amenazas, métricas y privacidad.

## Laboratorio 2 — Medir falsos positivos

1. Ejecuta tu `detector.exe` sobre 20 binarios legítimos del sistema (notepad, explorer, tu navegador, tu IDE, `dotnet`, `python`).
2. Registra: cuántos generan eventos, cuántos serían bloqueados y por qué.
3. Calcula la tasa: `FP / 1000 ejecuciones` y compárala con el umbral práctico (2 por 1000).
4. Ajusta una regla que dispare en exceso y vuelve a medir. Documenta el antes/después.
5. **Variante Linux**: comprueba `cat /proc/sys/kernel/yama/ptrace_scope`, intenta `ptrace` sobre un proceso ajeno y explica el resultado; luego añade `seccomp` a un programa propio y verifica qué syscall se bloquea.

**Entregable:** tabla de 20 binarios con eventos y FP, más el ajuste de una regla y la evidencia de Yama/seccomp.

## Ejercicios

1. ¿Por qué `IsDebuggerPresent` es trivial de evadir y aun así se usa?
2. Diseña un heartbeat que resista pérdida de paquetes y replay.
3. ¿Qué riesgo introduce un IOCTL sin validar en un AC de kernel?
4. Calcula el coste de un escaneo de 3 ms cada 30 s en 10 000 sesiones.
5. Propón tres métricas de falsos positivos.
6. ¿Qué diferencia hay entre ocultar un hilo y no listarlo?

### Soluciones

1. Es gratis y detecta lo trivial; sube el coste del atacante.
2. Secuencia creciente, ACK, ventana de tolerancia y nonce por sesión.
3. Escritura arbitraria en kernel: escalada y ejecución.
4. 0,1 ms/s por sesión; 10 000 sesiones ≈ 1 s/s agregado.
5. FP por 1000 sesiones, apelaciones por 1000, tiempo medio de resolución.
6. Ocultarlo requiere manipular estructuras; no listarlo puede ser un fallo de la API.

## Autoevaluación

1. **¿Qué permite `ObRegisterCallbacks`?** → Interceptar la concesión de acceso a handles.
2. **¿Por qué la firma de driver no basta?** → Acredita origen, no calidad ni ausencia de vulnerabilidades.
3. **¿Qué es un hilo oculto?** → Hilo no listado por las APIs; se detecta comparando estructuras.
4. **¿Qué es RWX y por qué es sospechoso?** → Página escribible y ejecutable: patrón de shellcode.
5. **¿Detección vs atribución?** → Detectar el hecho; atribuirlo con evidencia.
6. **¿Qué aporta eBPF en Linux?** → Observabilidad y políticas sin módulo.
7. **¿Por qué el heartbeat detecta manipulación?** → Porque la ausencia de latidos es una señal.

## Checklist de dominio

- **Puedo explicar**: arquitecturas, telemetría, hardening y criterios de evaluación.
- **Puedo hacer**: detector propio con log estructurado y métricas.
- **Puedo demostrar**: matriz de amenazas y cinco evasiones con su mitigación, sin implementar.

**Criterio de avance:** evaluación aprobada con sección de privacidad y falsos positivos cuantificados.

## Tiempo estimado

| Tarea | Horas |
|---|---|
| Arquitecturas y telemetría | 6 |
| Hardening Windows | 5 |
| Hardening Linux | 4 |
| Detector propio | 6 |
| Evaluación e informe | 3 |

## Fuentes

- [R05 UltimateAntiCheat](https://github.com/AlSch092/UltimateAntiCheat) (AGPL-3.0): lectura; el código no se incorpora.
- Microsoft Learn: `ObRegisterCallbacks`, protección de proceso, ETW (CC BY 4.0; **verificar página**).
- Documentación del kernel de Linux: seccomp, Yama, IMA, eBPF LSM.
- [Plataformas de práctica: sección Windows](../anexos/plataformas-practica.md) — incluido un reto de anti-cheat en kernel.
- Contenido original bajo CC BY-NC-SA 4.0.
