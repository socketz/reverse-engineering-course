# Telemetría y heartbeat: la ausencia también es señal

**Nivel:** avanzado · **Duración:** 3 h · **Prerrequisitos:** 10/01

```text
$ python3 emisor.py /workspace/tmp/telemetria.jsonl 3
emitidos=3 en /workspace/tmp/telemetria.jsonl
$ python3 servidor.py /workspace/tmp/telemetria.jsonl
ACK seq=1
ACK seq=2
ACK seq=3
ultimo_seq=3 silencio=0.3s
$ python3 servidor.py /workspace/tmp/telemetria.jsonl
REPLAY rechazado: seq=2 (ultimo=3)
HUECO: esperaba 4, llego 6
ACK seq=6
ultimo_seq=6 silencio=2.1s
```

Un detector que solo mira eventos puede ser engañado silenciando la telemetría. Por eso el diseño incluye un latido: si el cliente deja de enviar, el servidor lo sabe. Esta página construye el emisor y el validador, y comprueba tres casos: latido normal, replay y hueco.

## Qué vas a saber hacer

- Definir el evento mínimo de telemetría.
- Emitir latidos con secuencia creciente.
- Detectar un replay por secuencia repetida.
- Detectar un hueco y un timeout.
- Diseñar el pipeline completo con retención mínima.

## Paso 1 — El evento mínimo

```bash
python3 monitor.py 2>&1 | head -3
```

**Antes de ejecutarlo.** ¿Qué campos lleva cada evento de proceso?

**Qué deberías ver.**

```text
procesos_visibles=5
{"ts": "2027-01-01T19:37:45Z", "tipo": "process_start", "pid": 1, "ppid": 0, "imagen": "/usr/sbin/docker-init", "comm": "docker-init", "sha256": "9e10feb0a974f1804e4a9d6a5f45334b217b083763e8c0e9658d5570a4689f44"}
{"ts": "2027-01-01T19:37:45Z", "tipo": "process_start", "pid": 159566, "ppid": 0, "imagen": "/usr/bin/bash", "comm": "bash", "sha256": "223fe8564b60636bc738b6178d3ba9a50ef7d791266b0efae6363bb716e4c47f"}
```

El evento mínimo tiene marca de tiempo en UTC, tipo, PID, PPID, ruta de la imagen, nombre corto y hash. Con eso se puede saber qué se ejecutó, desde dónde y si el binario es el esperado.

En un sistema real se añaden firma del binario, usuario y un identificador de sesión. Cuantos más campos, más contexto; también más datos personales que proteger.

Ese esquema es el mismo que usa un EDR o un anti-cheat de servidor: un evento por línea, campos fijos y valores normalizados. Cuanto más estable es el esquema, más fácil es escribir reglas de correlación encima.

Ese evento mínimo es deliberadamente pequeño: si se añaden campos, hay que justificar cada uno por su utilidad para la detección y por su coste en privacidad. La regla es la misma que en cualquier sistema de telemetría: recoger lo mínimo que permita decidir.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué campos lleva el evento mínimo y para qué sirve cada uno?</summary>

Tiempo, tipo, PID, PPID, imagen, nombre y hash; sirven para saber qué se ejecutó, desde dónde y si es el esperado.

</details>

## Paso 2 — El latido con secuencia

```bash
rm -f /workspace/tmp/telemetria.jsonl
python3 emisor.py /workspace/tmp/telemetria.jsonl 3
cat /workspace/tmp/telemetria.jsonl
```

**Antes de ejecutarlo.** `emisor.py` escribe tres líneas JSONL con `seq` 1, 2 y 3. ¿Qué contiene cada línea?

**Qué deberías ver.**

```text
emitidos=3 en /workspace/tmp/telemetria.jsonl
{"seq": 1, "ts": 1767296265.1, "tipo": "heartbeat"}
{"seq": 2, "ts": 1767296265.3, "tipo": "heartbeat"}
{"seq": 3, "ts": 1767296265.5, "tipo": "heartbeat"}
```

Cada latido lleva un número de secuencia creciente y una marca de tiempo. El emisor duerme 200 ms entre latidos para simular un intervalo real.

Esa secuencia es lo que permite distinguir un latido nuevo de uno repetido: si el servidor ya vio el 3, un 2 que llegue después es un replay.

Ese `ts` en segundos con decimales es una marca de tiempo local; en un sistema real se usa UTC en ISO 8601 para que no haya ambigüedad entre zonas horarias. El `seq` es lo que da orden: sin él, dos latidos con el mismo `ts` serían indistinguibles.

<details class="checkpoint">
<summary>Checkpoint: ¿Para qué sirve el campo <code>seq</code> en el latido?</summary>

Para distinguir un latido nuevo de uno repetido.

</details>

## Paso 3 — El servidor valida la secuencia

```bash
python3 servidor.py /workspace/tmp/telemetria.jsonl
```

**Antes de ejecutarlo.** El servidor recorre las líneas y compara cada `seq` con el último visto. ¿Qué imprime?

**Qué deberías ver.**

```text
ACK seq=1
ACK seq=2
ACK seq=3
ultimo_seq=3 silencio=0.3s
```

Tres `ACK`, uno por latido, y el último `seq` con el tiempo de silencio desde el último latido (0,3 s). El servidor confirma cada latido y mide cuánto hace que no llega nada.

Ese `ACK` es lo que permite al emisor saber que el servidor está vivo; y el `silencio` es lo que permite al servidor saber si el emisor ha dejado de hablar.

Ese `silencio` se calcula con la marca de tiempo del último latido recibido, no con la hora del servidor: así se mide lo que el cliente dice que ha tardado, no lo que el servidor cree.

Ese `ACK seq=1` es también exactamente lo que permitiría al emisor reintentar si no lo recibe a tiempo: un latido sin ACK se reenvía con la misma secuencia, y el servidor lo trata como replay si ya lo había visto. Así se tolera una pérdida sin duplicar eventos.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué dos cosas confirma el servidor con cada latido?</summary>

Que el latido es nuevo y cuánto hace que no llega nada.

</details>

## Paso 4 — Replay y hueco

```bash
python3 - <<'EOF'
import json, time
with open("/workspace/tmp/telemetria.jsonl", "a") as f:
    f.write(json.dumps({"seq": 2, "ts": time.time(), "tipo": "heartbeat"}) + "\n")
    f.write(json.dumps({"seq": 6, "ts": time.time(), "tipo": "heartbeat"}) + "\n")
EOF
python3 servidor.py /workspace/tmp/telemetria.jsonl
```

**Antes de ejecutarlo.** Se añaden un `seq` 2 repetido y un `seq` 6 saltándose el 4 y el 5. ¿Qué hace el servidor?

**Qué deberías ver.**

```text
ACK seq=1
ACK seq=2
ACK seq=3
REPLAY rechazado: seq=2 (ultimo=3)
HUECO: esperaba 4, llego 6
ACK seq=6
ultimo_seq=6 silencio=0.1s
```

El `seq` 2 se rechaza porque ya se había visto (replay). El `seq` 6 se acepta pero se marca el hueco: faltan el 4 y el 5. El servidor no puede saber si se perdieron o si se suprimieron a propósito, pero el hueco queda registrado.

Esa es la diferencia entre un ataque y un fallo de red: un hueco aislado puede ser pérdida de paquetes; huecos repetidos o sistemáticos apuntan a supresión deliberada.

Ese `HUECO` es una alerta, no un rechazo: el servidor acepta el 6 porque es nuevo, pero anota que faltan el 4 y el 5. Un anti-cheat real contaría los huecos por sesión y actuaría si son muchos.

Ese par de líneas —`REPLAY rechazado` y `HUECO`— es exactamente lo que se busca en un análisis forense de telemetría real de un cliente concreto y determinado de la red local del laboratorio actual de pruebas reales: una secuencia repetida indica captura y reenvío; una saltada indica pérdida o supresión. Las dos juntas apuntan a manipulación deliberada.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué diferencia hay entre un replay y un hueco?</summary>

El replay repite una secuencia ya vista; el hueco salta una secuencia que no llegó.

</details>

## Paso 5 — El timeout

```bash
sleep 2
python3 servidor.py /workspace/tmp/telemetria.jsonl | tail -1
```

**Antes de ejecutarlo.** Pasan dos segundos sin latidos nuevos. ¿Qué dice la última línea?

**Qué deberías ver.**

```text
ultimo_seq=6 silencio=2.1s
```

El silencio ha subido a 2,1 s. Si el umbral es, por ejemplo, 1 s, el servidor marca `timeout`: el cliente ha dejado de enviar latidos. Puede ser que el juego se haya cerrado, que la red se haya caído o que alguien haya silenciado la telemetría.

Esa es la idea central del heartbeat: la ausencia de señal es también una señal. Un atacante que mata el proceso de telemetría no pasa desapercibido, porque el servidor nota el silencio.

Ese umbral de 1 s es una decisión de diseño: demasiado bajo da falsos positivos por latencia; demasiado alto deja tiempo al atacante para actuar. Se elige con datos de latencia real y se ajusta por región.

<details class="checkpoint">
<summary>Checkpoint: ¿Por qué el silencio es una señal de manipulación?</summary>

Porque el servidor espera latidos y deja de recibirlos: la ausencia indica cliente caído o silenciado.

</details>

## Paso 6 — El pipeline completo

```bash
python3 -c "
etapas = ['captura', 'normalizacion', 'lotes', 'heartbeat', 'correlacion', 'retencion']
for i, e in enumerate(etapas, 1): print(i, e)"
```

**Antes de ejecutarlo.** ¿Qué etapas tiene un pipeline de telemetría?

**Qué deberías ver.**

```text
1 captura
2 normalizacion
3 lotes
4 heartbeat
5 correlacion
6 retencion
```

Seis etapas bien definidas: captura (leer `/proc`, ETW o eBPF), normalización (esquema común, timestamps UTC), lotes (envío cada N segundos o M eventos), heartbeat (latido con secuencia y ACK), correlación (reglas en servidor sobre ventanas temporales) y retención (lo mínimo necesario, con base legal).

La retención es la etapa que más se olvida: guardar todos los eventos de todos los jugadores durante meses es un problema de privacidad y de coste. Lo sensato es guardar lo justo para detectar y borrar el resto.

Esa etapa de retención se diseña con la ley en la mano: qué datos se guardan, durante cuánto tiempo, con qué finalidad y quién puede consultarlos. Un anti-cheat que guarda todo durante meses acumula un riesgo que no compensa la detección que aporta.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué hace la etapa de retención y por qué importa?</summary>

Guardar lo mínimo necesario con base legal; sin ella el detector acumula datos personales.

</details>

## Lo que acabas de aprender

La telemetría mínima es un evento JSON con tiempo, tipo, proceso, ruta y hash. El heartbeat añade una secuencia creciente que permite detectar replays y huecos, y un tiempo de silencio que permite detectar timeouts. La ausencia de señal es una señal.

El pipeline tiene seis etapas y la retención es tan importante como la captura: sin ella, el detector se convierte en un problema de privacidad y de coste.

## Cómo se corrige

El emisor se corrige comprobando que cada línea es JSON válido y que `seq` empieza en 1 y sube de uno en uno. El servidor se corrige validando que `seq` es entero positivo y que la marca de tiempo es razonable; si una línea está corrupta, se salta y se registra en lugar de romper el bucle.

El replay se corrige con la comparación `s <= ultimo`; el hueco, con `s != ultimo + 1`; el timeout, con la diferencia entre la hora actual y el último `ts`. Los tres casos se prueban a mano añadiendo líneas al fichero, como en el paso 4.

## Ejercicios

1. Añade al emisor un campo `sesion` y comprueba que el servidor lo ignora sin romperse.
2. Cambia el umbral de silencio a 0,5 s y mira cuándo salta el timeout.
3. Emite un `seq` 0 y comprueba cómo lo trata el servidor.

## Para profundizar

- [User-mode frente a kernel-mode](01-user-vs-kernel.md).
- [Hardening en Windows y Linux](03-hardening-windows-linux.md).
- [Un detector propio](04-detector-propio.md).

## Fuentes

- Salidas capturadas con Python 3.13 sobre `labs/integridad/`.
- Contenido original del curso bajo CC BY-NC-SA 4.0.
