# Evasiones y cómo detectarlas: nombre, `memfd` y silencio

**Nivel:** avanzado · **Duración:** 4 h · **Prerrequisitos:** 10/04, 04/06

```text
$ cp ../gamehack/objetivo /workspace/tmp/bash
$ python3 detector.py /workspace/tmp/ev.jsonl
ALERTA R1 pid=166671 ejecutable borrado: /memfd:oculto (deleted)
ALERTA R3 pid=166671 hash no disponible: /memfd:oculto (deleted)
ALERTA R4 pid=166700 binario fuera de lista blanca: /workspace/tmp/bash
eventos=6 alertas=3
$ python3 detector_hash.py /workspace/tmp/ev.jsonl
ALERTA hash desconocido pid=166671: /memfd:oculto (deleted)
ALERTA hash desconocido pid=166700: /workspace/tmp/bash
eventos=6 alertas=2
```

Toda detección se puede intentar esquivar de una forma u otra, y por eso precisamente se prueban las evasiones contra el propio detector antes de darlo por bueno en un entorno de producción real y con usuarios de verdad usándolo a diario sin descanso ninguno de ningún tipo. Esta página prueba tres evasiones contra el detector de 10/04 —renombrar el binario, ejecutarlo desde memoria sin fichero en disco y silenciar el monitor— y muestra qué detección las cubre: el hash en lugar del nombre, la marca `(deleted)` y el heartbeat.

## Qué vas a saber hacer

- Explicar por qué un detector por nombre se evade renombrando.
- Ejecutar un binario desde `memfd` sin dejarlo en disco.
- Leer lo que el monitor ve de un proceso `memfd`.
- Explicar cómo el hash y el heartbeat cubren esas evasiones.
- Distinguir lo demostrado en el contenedor de lo que queda como concepto.

## Paso 1 — Evasión por nombre

```bash
cp ../gamehack/objetivo /workspace/tmp/bash
(/workspace/tmp/bash >/dev/null 2>&1 &)
sleep 0.3
python3 monitor.py > /workspace/tmp/ev.jsonl 2>/dev/null
python3 - <<'EOF'
import json, os
NOMBRES = {"bash", "python3", "docker-init", "sleep", "head", "cat"}
for l in open("/workspace/tmp/ev.jsonl"):
    e = json.loads(l)
    if os.path.basename(e["imagen"]) not in NOMBRES:
        print(e["pid"], e["imagen"])
EOF
```

**Antes de ejecutarlo.** Se copia `objetivo` con el nombre `bash`. Un detector que mire solo el nombre del ejecutable, ¿lo detecta?

**Qué deberías ver.**

```text
166671 /memfd:oculto (deleted)
166702 /usr/local/bin/python3.13
```

El binario renombrado `/workspace/tmp/bash` no aparece: su nombre base es `bash`, que está en la lista. El detector por nombre se ha evadido con un `cp`.

Y de paso marca dos cosas que no debería: el proceso `memfd` (que sí es sospechoso) y `python3.13`, que es legítimo pero su nombre base no es `python3`. Un detector por nombre tiene falsos positivos y falsos negativos a la vez.

Ese `cp` es la evasión más barata que existe: no requiere privilegios, no toca el binario y funciona contra cualquier lista blanca basada en nombres. Por eso un detector serio nunca usa el nombre como identidad.

<details class="checkpoint">
<summary>Checkpoint: ¿Por qué el detector por nombre no ve `/workspace/tmp/bash`?</summary>

Porque su nombre base es &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;bash&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;, que está en la lista blanca de nombres.

</details>
## Paso 2 — La detección por ruta y por hash

```bash
python3 detector.py /workspace/tmp/ev.jsonl
python3 detector_hash.py /workspace/tmp/ev.jsonl
```

**Antes de ejecutarlo.** El detector de 10/04 mira la ruta completa; `detector_hash.py` mira el SHA-256. ¿Cuál detecta el binario renombrado?

**Qué deberías ver.**

```text
ALERTA R1 pid=166671 ejecutable borrado: /memfd:oculto (deleted)
ALERTA R3 pid=166671 hash no disponible: /memfd:oculto (deleted)
ALERTA R4 pid=166700 binario fuera de lista blanca: /workspace/tmp/bash
eventos=6 alertas=3
ALERTA hash desconocido pid=166671: /memfd:oculto (deleted)
ALERTA hash desconocido pid=166700: /workspace/tmp/bash
eventos=6 alertas=2
```

Los dos detectan el renombrado: el de ruta porque `/workspace/tmp/bash` no está en la lista blanca, y el de hash porque el SHA-256 de `objetivo` no está en la lista de hashes conocidos.

La lección es que el nombre no es identidad. La ruta es mejor que el nombre, y el hash es mejor que la ruta: un atacante puede copiar el binario a otra ruta, pero no puede cambiar su contenido sin cambiar el hash.

Ese `detector_hash.py` tiene el mismo problema de fondo que la lista de nombres, pero a otro nivel: si el atacante recompila el binario con un cambio mínimo, el hash cambia y vuelve a ser desconocido. La lista de hashes es una lista de lo conocido, no una prueba de legitimidad.

<details class="checkpoint">
<summary>Checkpoint: ¿Por qué el hash es mejor identidad que la ruta?</summary>

Porque el contenido no cambia al copiar; el hash identifica el binario, no su ubicación.

</details>
## Paso 3 — Ejecutar desde memoria con `memfd`

```bash
gcc -O2 -o memfd_evade memfd_evade.c
(./memfd_evade /workspace/tmp/x >/dev/null 2>&1 &)
sleep 0.4
python3 monitor.py 2>/dev/null | grep memfd
```

**Antes de ejecutarlo.** `memfd_evade.c` crea un fichero anónimo en memoria (`memfd_create`), copia el binario dentro y lo ejecuta con `fexecve`. ¿Qué ve el monitor?

**Qué deberías ver.**

```text
{"ts": "2027-01-01T19:51:00Z", "tipo": "process_start", "pid": 166671, "ppid": 1, "imagen": "/memfd:oculto (deleted)", "comm": "memfd:oculto", "sha256": null}
```

El proceso existe, pero su `imagen` es `/memfd:oculto (deleted)` y no hay hash: el binario nunca estuvo en disco con un nombre. Es la evasión clásica de «fileless»: el código se ejecuta desde memoria y no deja fichero que hashear.

El monitor user-mode lo ve como proceso (está en `/proc`), pero no puede hashearlo ni seguirlo por ruta. Las reglas R1 y R3 de 10/04 lo marcan precisamente por eso.

Ese `memfd_create` está disponible en Linux desde la versión 3.17 y lo usan también los navegadores y los runtimes para cargar código sin fichero. En un anti-cheat, ver `/memfd:` en la ruta de un proceso es una señal fuerte, aunque no siempre sea maliciosa.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué muestra el monitor para un proceso ejecutado desde `memfd`?</summary>

<code>imagen</code> <code>/memfd:oculto (deleted)</code> y <code>sha256: null</code>.

</details>
## Paso 4 — El silencio del monitor

```bash
rm -f /workspace/tmp/telemetria.jsonl
python3 emisor.py /workspace/tmp/telemetria.jsonl 2
python3 servidor.py /workspace/tmp/telemetria.jsonl | tail -1
sleep 2
python3 servidor.py /workspace/tmp/telemetria.jsonl | tail -1
```

**Antes de ejecutarlo.** Si el monitor deja de enviar latidos, ¿qué ve el servidor?

**Qué deberías ver.**

```text
ultimo_seq=2 silencio=0.2s
ultimo_seq=2 silencio=2.2s
```

El silencio sube de 0,2 s a 2,2 s sin que llegue nada nuevo. Si el umbral es 1 s, el servidor marca `timeout`: el monitor ha dejado de hablar. Esa es la detección de la evasión «matar el monitor»: no se detecta el cadáver, se detecta la ausencia.

Por eso el heartbeat no es opcional: sin él, un atacante que mata el monitor no deja rastro en los eventos, porque no hay eventos.

Ese `silencio=2.2s` es la única evidencia: no hay evento de «monitor muerto», hay ausencia de eventos. Por eso el servidor necesita saber cuándo esperaba el siguiente latido y comparar con la hora actual.

<details class="checkpoint">
<summary>Checkpoint: ¿Cómo se detecta que el monitor ha sido silenciado?</summary>

Por el tiempo de silencio desde el último latido: si supera el umbral, &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;timeout&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;.

</details>
## Paso 5 — Lo que no se puede demostrar aquí

```bash
python3 -c "
print('sin kernel ni VM: unhooking, rootkits, BYOVD y parcheo en memoria quedan como concepto')"
```

**Antes de ejecutarlo.** ¿Qué evasiones requieren kernel o una VM?

**Qué deberías ver.**

```text
sin kernel ni VM: unhooking, rootkits, BYOVD y parcheo en memoria quedan como concepto
```

Sin `CAP_SYS_MODULE` ni VM no se puede demostrar un rootkit, un driver vulnerable usado para matar el anti-cheat (BYOVD), el unhooking de una API ni el parcheo de la memoria de un proceso. Esas evasiones se explican como concepto y se marcan como pendientes de verificar en un laboratorio con kernel.

Lo que sí se ha demostrado aquí: renombrar evade un detector por nombre, `memfd` evade el hash por ruta, y matar el monitor se detecta por timeout.

Esa lista de pendientes es también la lista de lo que un atacante con kernel puede hacer y un monitor user-mode no puede ver: ocultar procesos, interceptar syscalls, parchear la memoria de otro proceso. Contra eso solo funciona la defensa en profundidad: servidor, integridad y correlación.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué tres evasiones se han demostrado y cuáles quedan como concepto?</summary>

Demostradas: renombrar, &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;memfd&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt; y silenciar el monitor. Como concepto: unhooking, rootkits, BYOVD y parcheo en memoria.

</details>
## Paso 6 — La tabla de evasión y detección

```bash
python3 -c "
filas = [('renombrar', 'hash en vez de nombre'),
         ('memfd', 'marca (deleted) y hash nulo'),
         ('matar monitor', 'heartbeat y timeout'),
         ('parchear memoria', 'integridad en memoria (concepto)')]
for e, d in filas: print(f'{e:18} -> {d}')"
```

**Antes de ejecutarlo.** ¿Qué detección cubre cada evasión?

**Qué deberías ver.**

```text
renombrar          -> hash en vez de nombre
memfd              -> marca (deleted) y hash nulo
matar monitor      -> heartbeat y timeout
parchear memoria   -> integridad en memoria (concepto)
```

Cada evasión tiene su contramedida, y cada contramedida tiene su coste: el hash cuesta calcularlo, el heartbeat cuesta mantener una conexión, la integridad en memoria cuesta leer `/proc/<pid>/mem` y comparar.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué contramedida corresponde a cada una de las tres evasiones demostradas?</summary>

Renombrar → hash; &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;memfd&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt; → &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;(deleted)&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt; y hash nulo; silencio → heartbeat y timeout.

</details>
## Lo que acabas de aprender

El nombre no es identidad: un `cp` evade un detector por nombre. La ruta es mejor, y el hash es mejor que la ruta. Un binario ejecutado desde `memfd` no tiene fichero que hashear, y el monitor lo marca por `(deleted)` y por hash nulo. Y si el monitor se silencia, el heartbeat lo detecta por timeout.

Las evasiones que necesitan kernel o una VM quedan como concepto, declaradas como tales y pendientes de verificar en un laboratorio adecuado.

## Cómo se corrige

La evasión por nombre se corrige cambiando la identidad: usar la ruta completa o, mejor, el hash. La de `memfd` se corrige marcando las rutas que empiezan por `/memfd:` y tratando el hash nulo como sospechoso. La del silencio se corrige con el heartbeat y un umbral de timeout.

Cada corrección tiene un coste: hashear todos los procesos cada segundo es caro; mantener un latido por cliente es infraestructura; marcar todo `memfd` da falsos positivos con navegadores. El equilibrio se decide con datos.

## Ejercicios

1. Copia `objetivo` a `/workspace/tmp/python3` y comprueba que el detector por nombre tampoco lo ve.
2. Añade a `detector.py` una regla R5 que marque cualquier ruta que empiece por `/memfd:`.
3. Cambia el umbral de silencio a 1 s y comprueba en qué momento salta el timeout.

## Para profundizar

- [Un detector propio](04-detector-propio.md) y [Telemetría](02-telemetria-heartbeat.md).
- [Hardening en Windows y Linux](03-hardening-windows-linux.md).
- `memfd_create(2)`, `fexecve(3)` y `proc(5)`.

## Fuentes

- Salidas capturadas con GCC 14.2.0, Python 3.13 y binutils sobre `labs/integridad/`.
- Contenido original del curso bajo CC BY-NC-SA 4.0.
