# Un detector propio: reglas, alertas y falsos positivos

**Nivel:** avanzado · **Duración:** 4 h · **Prerrequisitos:** 10/01, 10/02, 10/03

```text
$ python3 monitor.py > /workspace/tmp/eventos.jsonl 2>/dev/null
$ python3 detector.py /workspace/tmp/eventos.jsonl
eventos=4 alertas=0
$ python3 monitor.py > /workspace/tmp/eventos2.jsonl 2>/dev/null
$ python3 detector.py /workspace/tmp/eventos2.jsonl
ALERTA R4 pid=164641 binario fuera de lista blanca: /workspace/tmp/x
eventos=5 alertas=1
$ python3 detector.py /workspace/tmp/eventos3.jsonl
ALERTA R1 pid=164641 ejecutable borrado: /workspace/tmp/x (deleted)
ALERTA R3 pid=164641 hash no disponible: /workspace/tmp/x (deleted)
eventos=5 alertas=2
```

Un detector es un conjunto de reglas sobre eventos, con una lista blanca y una medida de falsos positivos bien hecha y documentada. Esta página escribe `detector.py`, lo ejecuta sobre los eventos del monitor en tres situaciones —estado normal, binario desconocido y binario borrado— y cuenta las alertas.

## Qué vas a saber hacer

- Escribir reglas sobre eventos JSONL.
- Distinguir una alerta de un aviso.
- Medir falsos positivos sobre el estado normal.
- Explicar qué regla no se puede disparar en este contenedor y por qué.
- Enumerar los límites del detector user-mode.

## Paso 1 — La línea base

```bash
cd labs/integridad
python3 monitor.py > /workspace/tmp/eventos.jsonl 2>/dev/null
python3 detector.py /workspace/tmp/eventos.jsonl
```

**Antes de ejecutarlo.** El detector aplica cuatro reglas a cada evento. En un sistema limpio, ¿cuántas alertas esperas?

**Qué deberías ver.**

```text
eventos=4 alertas=0
```

Cuatro eventos y cero alertas. Esa es la línea base: los procesos legítimos del contenedor (`docker-init`, `bash`, `python3`, `head`) están en la lista blanca y no tienen nada raro.

Medir la línea base es siempre el primer paso obligatorio de cualquier detector serio y bien diseñado desde el principio de todo el proyecto entero: si ya da alertas con el sistema limpio, los falsos positivos harán que nadie lo mire cuando dé una de verdad.

Esa línea base se guarda como referencia: si un día el mismo sistema da tres alertas sin que haya cambiado nada, algo se ha instalado o algo ha cambiado en la lista blanca. La comparación con la línea base es tan útil como la alerta misma.

<details class="checkpoint">
<summary>Checkpoint: ¿Cuántos eventos y cuántas alertas da la línea base?</summary>

Cuatro eventos y cero alertas.

</details>
## Paso 2 — Las cuatro reglas

```bash
sed -n '1,22p' detector.py
```

**Antes de ejecutarlo.** ¿Qué comprueba cada regla?

**Qué deberías ver.**

```text
BLANCA = {
    "/usr/bin/bash", "/usr/local/bin/python3.13", "/usr/sbin/docker-init",
    "/usr/bin/sleep", "/usr/bin/head", "/usr/bin/cat",
}

def reglas(e):
    img = e.get("imagen") or ""
    if "(deleted)" in img:
        yield "R1", "ejecutable borrado"
    if img.startswith("/tmp/") or img.startswith("/dev/shm/"):
        yield "R2", "ejecutable en directorio no ejecutable"
    if e.get("sha256") is None:
        yield "R3", "hash no disponible"
    elif img not in BLANCA:
        yield "R4", "binario fuera de lista blanca"
```

R1: el ejecutable está borrado. R2: está en `/tmp` o `/dev/shm`, que en este contenedor son `noexec`. R3: no hay hash. R4: la ruta no está en la lista blanca.

Las cuatro son reglas de grano grueso, deliberadamente simples: se pueden explicar en una frase y probar a mano. Un detector real tendría además correlación temporal, reputación de hashes y reglas sobre el árbol de procesos.

Ese `elif` de R4 es importante: solo se evalúa si hay hash, porque un binario sin hash ya lo ha marcado R3. Si se evaluara siempre, un binario borrado daría tres alertas en lugar de dos.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué detecta cada una de las cuatro reglas?</summary>

R1 borrado, R2 ruta no ejecutable, R3 sin hash, R4 fuera de lista blanca.

</details>
## Paso 3 — Un binario desconocido

```bash
cp ../gamehack/objetivo /workspace/tmp/x
(/workspace/tmp/x >/dev/null 2>&1 &)
sleep 0.3
python3 monitor.py > /workspace/tmp/eventos2.jsonl 2>/dev/null
python3 detector.py /workspace/tmp/eventos2.jsonl
```

**Antes de ejecutarlo.** Se ejecuta una copia de `objetivo` desde `/workspace/tmp/x`, que no está en la lista blanca. ¿Qué regla salta?

**Qué deberías ver.**

```text
ALERTA R4 pid=164641 binario fuera de lista blanca: /workspace/tmp/x
eventos=5 alertas=1
```

R4: binario fuera de lista blanca. La ruta es nueva para el detector, así que avisa. No es un ataque, es un binario legítimo ejecutado desde una ruta no habitual; pero el detector no lo sabe.

Ese es el compromiso de la lista blanca: detecta todo lo nuevo, incluido lo legítimo. Cuanto más estricta, más falsos positivos.

Ese `eventos=5` frente a `eventos=4` de la línea base es el proceso nuevo que aparece en `/proc`. El detector no distingue «nuevo» de «malo»: solo sabe que la ruta no estaba en la lista.

<details class="checkpoint">
<summary>Checkpoint: ¿Por qué salta R4 con un binario legítimo?</summary>

Porque la ruta no está en la lista blanca, aunque el binario sea legítimo.

</details>
## Paso 4 — El binario borrado

```bash
rm -f /workspace/tmp/x
sleep 0.2
python3 monitor.py > /workspace/tmp/eventos3.jsonl 2>/dev/null
python3 detector.py /workspace/tmp/eventos3.jsonl
```

**Antes de ejecutarlo.** El proceso sigue vivo pero el fichero ya no está. ¿Qué reglas saltan?

**Qué deberías ver.**

```text
ALERTA R1 pid=164641 ejecutable borrado: /workspace/tmp/x (deleted)
ALERTA R3 pid=164641 hash no disponible: /workspace/tmp/x (deleted)
eventos=5 alertas=2
```

R1 (ejecutable borrado) y R3 (hash no disponible). Dos alertas para el mismo proceso: la ruta lo delata y la falta de hash lo confirma.

Ese patrón —ejecutar y borrar— es típico de malware y de cheats que no quieren dejar rastro en disco. En el laboratorio es un proceso propio; en un sistema real sería una señal para investigar.

Ese `(deleted)` es la marca que pone el kernel en el enlace de `/proc/<pid>/exe` cuando el inodo ya no tiene nombre. El detector la busca como subcadena porque es la forma más barata de detectar el patrón.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué dos reglas saltan y por qué están relacionadas?</summary>

R1 y R3; el fichero borrado hace que la ruta lleve &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;(deleted)&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt; y que no se pueda calcular el hash.

</details>
## Paso 5 — Falsos positivos

```bash
python3 detector.py /workspace/tmp/eventos.jsonl
python3 -c "
print('linea base: 0 alertas')
print('binario nuevo legitimo: 1 alerta (R4)')
print('binario borrado: 2 alertas (R1+R3)')"
```

**Antes de ejecutarlo.** ¿Cuántas alertas son falsos positivos en cada caso?

**Qué deberías ver.**

```text
eventos=4 alertas=0
linea base: 0 alertas
binario nuevo legitimo: 1 alerta (R4)
binario borrado: 2 alertas (R1+R3)
```

En el caso del binario nuevo legítimo, la alerta es un falso positivo: el detector avisa de algo que no es malo. En el caso del binario borrado, la alerta es verdadera pero el proceso es propio.

La forma de reducir falsos positivos es mantener la lista blanca al día: cada binario legítimo que se instala hay que añadirlo. Y la forma de no perder detección es no meter en la lista blanca rutas genéricas como `/workspace/tmp`.

Ese cálculo de falsos positivos se hace sobre una muestra de uso normal, no sobre un caso ideal. Un detector con cero falsos positivos en laboratorio puede tener muchos en producción; la única forma de saberlo es medir con datos reales.

Ese equilibrio entre detección y falsos positivos es el problema central de cualquier anti-cheat: un detector que avisa de todo se ignora, y uno que no avisa de nada no sirve. La lista blanca es la herramienta para ajustarlo.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué es un falso positivo y cómo se reduce?</summary>

Una alerta sobre algo legítimo; se reduce manteniendo la lista blanca al día.

</details>
## Paso 6 — Los límites del detector

```bash
python3 -c "
limites = ['ve solo su namespace', 'no ve memoria', 'no ve hilos', 'se puede silenciar']
for l in limites: print('-', l)"
```

**Antes de ejecutarlo.** ¿Qué no puede ver este detector?

**Qué deberías ver.**

```text
- ve solo su namespace
- no ve memoria
- no ve hilos
- se puede silenciar
```

Cuatro límites. Ve solo su namespace, así que no ve procesos de otros contenedores. No ve memoria: no sabe si un proceso ha sido parcheado en caliente. No ve hilos: un hilo inyectado no aparece como proceso. Y se puede silenciar: si el atacante mata el monitor, no hay eventos.

Por eso mismo el detector se combina con el heartbeat de 10/02: si el monitor deja de enviar, el servidor lo nota. Y por eso un anti-cheat serio añade componentes en kernel o en el servidor.

Ese silenciamiento se puede hacer de varias formas: matar el proceso del monitor, cortar su salida o bloquear la red. En todos los casos el servidor deja de recibir latidos y lo nota. Esa es la razón por la que el heartbeat no es opcional en un detector que corre en el cliente.

<details class="checkpoint">
<summary>Checkpoint: ¿Por qué el heartbeat es necesario si el detector se puede silenciar?</summary>

Porque si el monitor se silencia, el servidor detecta la ausencia de latidos.

</details>
## Lo que acabas de aprender

Un detector son reglas sobre eventos, con una lista blanca y una línea base. R1 detecta ejecutables borrados, R2 rutas no ejecutables, R3 falta de hash y R4 binarios fuera de la lista blanca. La línea base da cero alertas; un binario nuevo legítimo da un falso positivo; un binario borrado da dos alertas verdaderas.

El detector user-mode tiene límites claros y conocidos: namespace, memoria, hilos y silenciamiento. El heartbeat y la validación en servidor cubren parte de esos huecos.

## Cómo se corrige

El detector se corrige comprobando que cada regla dispara con un caso construido a mano: R1 con un binario borrado, R2 con una ruta en `/tmp` (aunque no se pueda ejecutar, se puede inyectar el evento), R3 con un hash nulo y R4 con una ruta nueva. Si una regla no dispara, el fallo está en la condición o en el campo leído.

La línea base se corrige ejecutando el detector sobre el sistema limpio y revisando cada alerta una a una: si es legítima, se añade a la lista blanca; si no, se investiga. Y el ejercicio de R5 se corrige mirando el campo `ppid` de los eventos.

## Ejercicios

1. Añade una regla R5 que avise si el PPID es 0 y el proceso no es `docker-init`.
2. Añade `/workspace/tmp/x` a la lista blanca y comprueba que R4 deja de saltar.
3. Ejecuta el detector sobre los eventos de `eventos3.jsonl` y cuenta cuántas alertas son del mismo PID.

## Para profundizar

- [Telemetría y heartbeat](02-telemetria-heartbeat.md).
- [Hardening en Windows y Linux](03-hardening-windows-linux.md).
- [Evasiones y cómo detectarlas](05-evasiones-y-deteccion.md).

## Fuentes

- Salidas capturadas con Python 3.13 sobre `labs/integridad/`.
- Contenido original del curso bajo CC BY-NC-SA 4.0.
