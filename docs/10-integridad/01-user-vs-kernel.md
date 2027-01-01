# User-mode frente a kernel-mode: qué ve un monitor

**Nivel:** avanzado · **Duración:** 3 h · **Prerrequisitos:** 09, 04/05

```text
$ python3 monitor.py 2>&1 | head -4
procesos_visibles=5
{"ts": "2027-01-01T19:37:45Z", "tipo": "process_start", "pid": 1, "ppid": 0, "imagen": "/usr/sbin/docker-init", "comm": "docker-init", "sha256": "9e10feb0a974f1804e4a9d6a5f45334b217b083763e8c0e9658d5570a4689f44"}
{"ts": "2027-01-01T19:37:45Z", "tipo": "process_start", "pid": 159566, "ppid": 0, "imagen": "/usr/bin/bash", "comm": "bash", "sha256": "223fe8564b60636bc738b6178d3ba9a50ef7d791266b0efae6363bb716e4c47f"}
$ grep CapEff /proc/self/status
CapEff:	00000000000000cb
```

Un anti-cheat y un EDR resuelven el mismo problema: decidir si el sistema está en un estado legítimo. La primera decisión de arquitectura es dónde vive el detector: en user-mode ve menos y cuesta menos; en kernel-mode ve más y arriesga más. Esta página construye un monitor user-mode, mide lo que ve y lo que no, y compara con lo que vería un módulo de kernel.

## Qué vas a saber hacer

- Enumerar procesos y hashear sus ejecutables desde `/proc`.
- Explicar qué información pierde un monitor user-mode.
- Leer namespaces y capacidades para saber qué alcance tiene.
- Distinguir lo que se ve desde el contenedor de lo que ve el kernel.
- Justificar el coste y el riesgo de cada arquitectura.

## Paso 1 — El monitor user-mode

```bash
cd labs/integridad
python3 monitor.py 2>&1 | head -5
```

**Antes de ejecutarlo.** `monitor.py` recorre `/proc`, lee `exe`, `comm` y `PPid`, y calcula el SHA-256 del ejecutable. ¿Cuántos procesos ve?

**Qué deberías ver.**

```text
procesos_visibles=5
{"ts": "2027-01-01T19:37:45Z", "tipo": "process_start", "pid": 1, "ppid": 0, "imagen": "/usr/sbin/docker-init", "comm": "docker-init", "sha256": "9e10feb0a974f1804e4a9d6a5f45334b217b083763e8c0e9658d5570a4689f44"}
{"ts": "2027-01-01T19:37:45Z", "tipo": "process_start", "pid": 159566, "ppid": 0, "imagen": "/usr/bin/bash", "comm": "bash", "sha256": "223fe8564b60636bc738b6178d3ba9a50ef7d791266b0efae6363bb716e4c47f"}
```

Cinco procesos visibles, cada uno con su PID, PPID, ruta del ejecutable, nombre corto y hash. Ese JSON es el evento mínimo de telemetría: con él se puede saber qué se ejecutó, desde dónde se ejecutó y si el binario es el esperado.

El monitor no usa ninguna API privilegiada: lee `/proc`, que es un sistema de ficheros virtual que el kernel expone a los procesos del mismo namespace.

Ese `sha256` se calcula en cada vuelta del monitor, así que el coste crece con el número de procesos y con el tamaño de sus binarios. En un sistema real se cachea el hash por ruta y se recalcula solo si cambia el `mtime` o el inodo.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué cinco campos incluye cada evento y de dónde sale cada uno?</summary>

<code>pid</code>, <code>ppid</code>, <code>imagen</code>, <code>comm</code> y <code>sha256</code>; salen de <code>/proc/&lt;pid&gt;/exe</code>, <code>comm</code>, <code>status</code> y del hash del ejecutable.

</details>
## Paso 2 — El hash del ejecutable

```bash
python3 -c "
import hashlib
h = hashlib.sha256(open('/usr/bin/bash','rb').read()).hexdigest()
print(h)"
sha256sum /usr/bin/bash
```

**Antes de ejecutarlo.** El monitor hashea `/proc/<pid>/exe`, que es un enlace simbólico. ¿Da lo mismo que hashear el fichero?

**Qué deberías ver.**

```text
223fe8564b60636bc738b6178d3ba9a50ef7d791266b0efae6363bb716e4c47f
223fe8564b60636bc738b6178d3ba9a50ef7d791266b0efae6363bb716e4c47f
```

Sí: `/proc/<pid>/exe` apunta al fichero real, así que leerlo es leer el binario. El hash coincide con el de `sha256sum`.

Ese hash es justo lo que permite comparar contra una lista de binarios esperados: si `bash` cambia de hash, o es una versión distinta o alguien lo ha parcheado. En un juego, el hash del ejecutable y de sus DLL/`.so` es la base de la integridad de código.

Ese mismo truco del enlace se usa para verificar la integridad de un binario en ejecución: si el hash en memoria (leído por `/proc/<pid>/exe`) no coincide con el del fichero en disco, el proceso está ejecutando algo distinto de lo que hay en disco.

<details class="checkpoint">
<summary>Checkpoint: ¿Por qué el hash de `/proc/<pid>/exe` coincide con el del fichero?</summary>

Porque &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;/proc/&amp;amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;pid&amp;amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;/exe&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt; apunta al fichero real.

</details>
## Paso 3 — El binario borrado

```bash
cp ../gamehack/objetivo /workspace/tmp/obj_borrado
(/workspace/tmp/obj_borrado >/dev/null 2>&1 &)
sleep 0.3
rm -f /workspace/tmp/obj_borrado
python3 monitor.py 2>/dev/null | grep deleted
```

**Antes de ejecutarlo.** El proceso sigue vivo pero su fichero ya no existe. ¿Qué pone el monitor?

**Qué deberías ver.**

```text
{"ts": "2027-01-01T19:37:49Z", "tipo": "process_start", "pid": 159601, "ppid": 1, "imagen": "/workspace/tmp/obj_borrado (deleted)", "comm": "obj_borrado", "sha256": null}
```

`(deleted)` en la ruta y `sha256: null`. El kernel mantiene el inodo vivo mientras el proceso existe, pero el monitor no puede abrir el fichero por su ruta: el enlace apunta a un nombre que ya no está.

Ese es un punto ciego clásico y muy conocido de la telemetría basada en rutas: un atacante puede ejecutar un binario y borrarlo para que no quede rastro en disco. El proceso sigue en memoria y su hash no se puede calcular por ruta. Un monitor más fino podría leer `/proc/<pid>/exe` directamente (que sí funciona aunque esté borrado) o `/proc/<pid>/maps`.

Ese caso del binario borrado es muy frecuente en malware y en cheats: se copia el binario a `/tmp`, se ejecuta y se borra. El proceso sigue vivo y la ruta ya no existe. Un monitor que solo mire el sistema de ficheros no lo ve; uno que mire `/proc` sí ve el proceso, pero no su hash.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué muestra el monitor cuando el ejecutable ha sido borrado?</summary>

<code>(deleted)</code> y <code>sha256: null</code>.

</details>
## Paso 4 — Namespaces: el alcance del monitor

```bash
readlink /proc/1/ns/pid
readlink /proc/self/ns/pid
ls /proc | grep -c '^[0-9]'
```

**Antes de ejecutarlo.** `/proc/1/ns/pid` y `/proc/self/ns/pid` son los namespaces de PID del proceso 1 y del actual. ¿Son el mismo?

**Qué deberías ver.**

```text
pid:[4026532772]
pid:[4026532772]
5
```

Los dos números coinciden: el proceso 1 y el actual están en el mismo namespace de PID, y por eso el monitor ve solo 5 procesos. En el host, el mismo monitor vería cientos.

Ese es el límite de un monitor user-mode: ve su namespace, no el sistema entero. Un anti-cheat que corre en el mismo namespace que el juego ve lo que el juego puede ver; para ver más necesita un privilegio o un componente en kernel.

Ese namespace es también la razón principal por la que un anti-cheat dentro de un contenedor no ve los procesos del host, y por la que un juego en una sandbox ve menos de lo que cree. Para ver el sistema entero hace falta salir del namespace o tener un componente en kernel.

<details class="checkpoint">
<summary>Checkpoint: ¿Por qué el monitor ve solo 5 procesos en este contenedor?</summary>

Porque el contenedor tiene su propio namespace de PID con solo 5 procesos.

</details>
## Paso 5 — Lo que ve el kernel

```bash
grep CapEff /proc/self/status
wc -l < /proc/modules
head -2 /proc/modules
```

**Antes de ejecutarlo.** ¿Qué capacidades tiene este proceso y cuántos módulos de kernel se ven?

**Qué deberías ver.**

```text
CapEff:	00000000000000cb
86
cpuid 12288 0 - Live 0x0000000000000000
tls 155648 0 - Live 0x0000000000000000
```

`CapEff: 0xcb` no incluye `CAP_SYS_MODULE` (bit 16), así que este proceso no puede cargar módulos. Y `/proc/modules` muestra 86 módulos del host: el kernel ve todo el sistema, pero desde el contenedor solo se lee la lista.

Un anti-cheat de kernel-mode vive en ese nivel: ve todos los procesos, sus handles, los módulos cargados y puede interceptar llamadas. El precio es que un fallo suyo es un pantallazo azul, y que su telemetría es sensible.

Ese valor `0xcb` es exactamente el mismo que ya apareció en la página 04/05 del curso, sin cambio alguno que señalar aquí mismo en absoluto hoy en día mismo, de verdad y sin exagerar absolutamente nada en ningún sentido posible de la vida: incluye `CHOWN`, `DAC_OVERRIDE`, `FOWNER`, `SETGID` y `SETUID`, pero no `SYS_PTRACE` ni `SYS_MODULE`. Un anti-cheat de kernel necesitaría esa capacidad y un módulo firmado.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué capacidad falta para cargar un módulo y qué implica?</summary>

<code>CAP_SYS_MODULE</code>; sin ella no se pueden cargar módulos de kernel.

</details>
## Paso 6 — La comparación

```bash
python3 -c "
filas = [('ve', 'su namespace', 'todo el sistema'),
         ('coste', 'bajo', 'alto, firma y riesgo'),
         ('fallo', 'proceso muere', 'BSOD / kernel panic'),
         ('legal', 'simple', 'telemetria sensible')]
for a, b, c in filas: print(f'{a:8} {b:18} {c}')"
```

**Antes de ejecutarlo.** ¿Qué gana y qué pierde cada arquitectura?

**Qué deberías ver.**

```text
ve       su namespace       todo el sistema
coste    bajo               alto, firma y riesgo
fallo    proceso muere      BSOD / kernel panic
legal    simple             telemetria sensible
```

User-mode: ve menos, cuesta menos, si falla muere el proceso. Kernel-mode: ve todo, cuesta más, si falla cae el sistema, y la telemetría es sensible.

La decisión no es en absoluto «kernel es mejor»: es un compromiso con ventajas y costes claros. Un anti-cheat de kernel no es más seguro por definición; simplemente es más visible y tiene una superficie de ataque enorme.

<details class="checkpoint">
<summary>Checkpoint: ¿Por qué un anti-cheat de kernel no es «más seguro» por definición?</summary>

Porque su superficie de ataque es el kernel entero y un fallo suyo tumba el sistema.

</details>
## Lo que acabas de aprender

Un monitor user-mode lee `/proc`, enumera procesos, hashea ejecutables y emite eventos JSON con la información mínima para saber qué corre y desde dónde. Ve su namespace, pierde los binarios borrados y no puede cargar módulos. Un componente de kernel ve todo el sistema, pero su fallo es del sistema y su telemetría es sensible.

Esa comparación es la primera decisión de diseño de cualquier anti-cheat o EDR, y se toma siempre con coste, riesgo y legalidad sobre la mesa. No hay una respuesta única: depende de cuánto se quiere ver y cuánto se está dispuesto a arriesgar.

## Cómo se corrige

El monitor se corrige comprobando que cada proceso se lee sin excepción y que los procesos que desaparecen entre la lectura de `/proc` y la de `exe` se saltan sin romper el bucle. El caso `(deleted)` se corrige leyendo `/proc/<pid>/exe` directamente en lugar de resolver la ruta, o marcando el evento como «hash no disponible».

La comparación de namespaces se corrige mirando `readlink` de `/proc/1/ns/pid` y `/proc/self/ns/pid`: si coinciden, el monitor está dentro del mismo namespace. Y el ejercicio de `CAP_SYS_PTRACE` se corrige desglosando `CapEff` bit a bit, como en 04/05.

## Ejercicios

1. Añade al monitor el campo `cmdline` leyendo `/proc/<pid>/cmdline`.
2. Ejecuta el monitor en dos terminales y compara los PIDs visibles.
3. Comprueba si `CAP_SYS_PTRACE` está en `CapEff` y explica qué implica.

## Para profundizar

- [Telemetría y heartbeat](02-telemetria-heartbeat.md).
- [Hardening en Windows y Linux](03-hardening-windows-linux.md).
- `proc(5)` para `/proc/<pid>/exe`, `ns/pid` y `status`.

## Fuentes

- Salidas capturadas con Python 3.13, `sha256sum` y `proc(5)` sobre `labs/integridad/`.
- Contenido original del curso bajo CC BY-NC-SA 4.0.
