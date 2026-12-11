# 10 — Integridad de sistemas y anti-cheat

**Nivel:** avanzado · **Duración:** 24 h · **Prerrequisitos:** 09

Un anti-cheat de producción y un EDR resuelven el mismo problema: decidir si el sistema está en un estado legítimo, con telemetría incompleta y sin molestar al usuario. Este módulo construye un detector propio, mide sus falsos positivos y estudia las evasiones **para detectarlas**.

## Objetivos

1. Comparar arquitecturas user-mode y kernel-mode con sus compromisos.
2. Explicar telemetría, heartbeat y correlación cliente-servidor.
3. Describir mecanismos de hardening en Windows y en Linux.
4. Construir un detector propio, ético y documentado.
5. Evaluar un anti-cheat con criterios de eficacia, falsos positivos y privacidad.

## 1. User-mode frente a kernel-mode

| | User-mode | Kernel-mode |
|---|---|---|
| Ve | su proceso, módulos, handles que abre | todo el sistema |
| Coste | bajo, sin BSOD | alto, firma y riesgo |
| Ataque | se le puede inyectar u ocultar | un bug suyo es escalada de privilegios |
| Legal | simple | telemetría sensible |

Un AC de kernel no es «más seguro» por definición: es más **visible**. Su superficie de ataque es enorme y su fallo es un pantallazo azul.

## 2. Telemetría y heartbeat

- Eventos con timestamp: proceso, imagen, hilo, handle, integridad.
- Se envían por lotes; el **heartbeat** detecta silencios (cliente manipulado o caído).
- La **correlación en servidor** convierte señales débiles en evidencia: un evento raro no prueba nada, veinte en un minuto sí.

## 3. Windows: mecanismos reales

| Mecanismo | Para qué |
|---|---|
| `ObRegisterCallbacks` | quitar permisos al abrir handles a procesos protegidos |
| `PsSetCreateProcessNotifyRoutineEx` | aviso de creación de procesos |
| `PsSetLoadImageNotifyRoutine` | aviso de carga de imágenes |
| `PROCESS_PROTECTION_LEVEL` | protección de proceso ligera |
| Hashes de secciones | integridad del código |
| Detección de RWX | páginas escribibles y ejecutables |
| Detección de hilos ocultos | comparar listas del kernel |

## 4. Linux: el equivalente

- **seccomp-bpf**: filtra syscalls por proceso.
- **Yama** (`ptrace_scope`): limita quién puede depurar a quién.
- **IMA**: integridad de archivos medida.
- **Firma de módulos** + Secure Boot: solo carga módulos firmados.
- **eBPF LSM**: políticas en runtime.
- **fanotify**: eventos de fichero.

Un AC en Linux se construye con estas piezas, no con un driver.

## 5. Evaluar un anti-cheat

| Criterio | Pregunta |
|---|---|
| Cobertura | ¿qué técnicas detecta y cuáles no? |
| Falsos positivos | ¿cuántos por 1000 sesiones? |
| Coste | CPU, memoria, latencia |
| Superficie de ataque | ¿qué pasa si el AC tiene un bug? |
| Privacidad | ¿qué datos recoge y con qué base legal? |
| Mantenimiento | ¿cuánto cuesta actualizarlo cada mes? |

## 6. Ética

Se construye **detección**, no evasión. Publicar cómo se detecta algo es legítimo; publicar cómo evitarlo, no. La matriz de evasiones de este módulo se documenta y **no se implementa**: piensas como atacante, entregas como defensor.

## Laboratorio guiado (procesos propios)

1. `victima.exe`: programa en C++ que hace un bucle y expone un valor en memoria.
2. `detector.exe`, sobre procesos propios:
   - `IsDebuggerPresent` y `CheckRemoteDebuggerPresent`;
   - `EnumProcessModules` + hash de módulos;
   - páginas RWX con `VirtualQueryEx`;
   - log JSON con timestamp.
3. Añade **heartbeat local**: si no escribe en 5 s, el registro marca `timeout`.
4. Prueba con un debugger adjuntado a **tu** binario y mide eventos y falsos positivos con software legítimo (navegador, Office).
5. Documenta **cinco evasiones sin implementarlas**, cada una con su mitigación.
6. Lee el código de R05 (AGPL): identifica tres técnicas y su propósito; cita la licencia.
7. Informe de 3 páginas: matriz de amenazas, métricas y privacidad.

## Ejercicios

1. ¿Por qué `IsDebuggerPresent` es trivial de evadir y aun así se usa?
2. Diseña un heartbeat que resista pérdida de paquetes.
3. ¿Qué riesgo introduce un IOCTL sin validar en un AC de kernel?
4. Calcula el coste de un escaneo de 3 ms cada 30 s en 10 000 sesiones.
5. Propón tres métricas de falsos positivos.

### Soluciones

1. Es gratis y detecta lo trivial; sube el coste del atacante.
2. Secuencia creciente, ACK y ventana de tolerancia.
3. Escritura arbitraria en kernel: escalada y ejecución.
4. 0,1 ms/s por sesión; en 10 000, ~1 s/s agregado.
5. Tasa por 1000 sesiones, apelaciones por 1000 y tiempo medio de resolución.

## Autoevaluación

1. **¿Qué permite `ObRegisterCallbacks`?** → Interceptar la concesión de acceso a handles.
2. **¿Por qué la firma de driver no basta?** → Acredita origen, no calidad ni ausencia de vulnerabilidades.
3. **¿Qué es un hilo oculto?** → Hilo no listado por las APIs; se detecta comparando estructuras.
4. **¿Qué es RWX y por qué es sospechoso?** → Página escribible y ejecutable: patrón de shellcode.
5. **¿Detección vs atribución?** → Detectar el hecho; atribuirlo a un jugador con evidencia.
6. **¿Qué aporta eBPF en Linux?** → Observabilidad y políticas sin módulo.

## Checklist de dominio

- **Puedo explicar**: arquitecturas, telemetría, hardening y criterios de evaluación.
- **Puedo hacer**: detector propio con log estructurado y métricas.
- **Puedo demostrar**: matriz de amenazas y cinco evasiones con su mitigación, sin implementar.

**Criterio de avance:** evaluación aprobada con sección de privacidad y falsos positivos cuantificados.

## Tiempo estimado

| Tarea | Horas |
|---|---|
| Arquitecturas y telemetría | 6 |
| Hardening Windows y Linux | 6 |
| Detector propio | 8 |
| Evaluación e informe | 4 |

## Fuentes

- [R05 UltimateAntiCheat](https://github.com/AlSch092/UltimateAntiCheat) (AGPL-3.0): lectura; el código no se incorpora.
- Microsoft Learn: `ObRegisterCallbacks`, protección de proceso, ETW (CC BY 4.0; **verificar página**).
- Documentación del kernel de Linux: seccomp, Yama, IMA, eBPF.
- Contenido original bajo CC BY-NC-SA 4.0.
