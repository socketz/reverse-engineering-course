# Ejercicios del módulo 09: cinco cuentas sobre el trainer

**Nivel:** intermedio · **Duración:** 2 h · **Prerrequisitos:** 09/01 a 09/04

```text
$ python3 -c "print(hex(0x4038 - 0x4000))"
0x38
$ python3 scan.py
hijo: pid=152993
candidatos=4
$ python3 integridad.py objetivo b28c439752ed88431d345f2292ed0b09f5fc602789d20904e9cbcdb98aff6fe6
.text offset=0x1090 size=0x1e0
sha256=b28c439752ed88431d345f2292ed0b09f5fc602789d20904e9cbcdb98aff6fe6
OK
```

Cerrar el módulo es hacer cuentas con lo que se ha construido en las cuatro páginas anteriores: el offset de `salud`, los candidatos del escaneo, el hash de `.text`, el rango que delata el 999 y el coste de la detección. Cinco cuentas, todas con salida real y reproducible en este mismo contenedor de pruebas actual de hoy en día mismo.

## Qué vas a saber hacer

- Calcular el offset de una variable desde la base de su región.
- Interpretar el número de candidatos de un escaneo.
- Comprobar un hash de sección y detectar un parche.
- Aplicar una validación de rango.
- Estimar el coste de una detección.

## Paso 1 — El offset de `salud`

```bash
python3 -c "print(hex(0x4038 - 0x4000))"
readelf -SW objetivo | grep " .text "
ls -l objetivo | awk '{print $5}'
```

**Antes de ejecutarlo.** `salud` está en `0x4038` dentro del fichero y la región mapeada empieza en `base + 0x4000`. ¿Qué offset da dentro de la región?

**Qué deberías ver.**

```text
0x38
  [14] .text             PROGBITS        0000000000001090 001090 0001e0 00  AX  0   0 16
19376
```

`0x38`: la región empieza en `base + 0x4000` y `salud` está en `base + 0x4038`. La cuenta es una resta de dos números hexadecimales, y el resultado es el offset que se guarda en el trainer. Es el mismo cálculo que hace el trainer cuando encuentra `0x627db835f038` y la región empieza en `0x627db835f000`.

El `.text` mide `0x1e0` (480 bytes) y el fichero 19376; el código es el 2,5 % del binario. El resto son cabeceras, secciones de datos y tablas.

Ese `0x38` es lo que se guarda en un trainer: el desplazamiento desde la base de la región, no la dirección absoluta. Y el 2,5 % de `.text` explica por qué hashear el código es barato: es una fracción pequeña del fichero.

Ese cálculo es el mismo que se hace en el paso 5 de la página 02, pero ahora con números redondos: `0x4038` menos `0x4000`. Si la región empezara en `base + 0x3000`, el offset sería `0x1038`; el que manda es siempre la base de la región mapeada, no la del fichero.

Ese 2,5 % de código es una proporción habitual en un binario pequeño con bibliotecas dinámicas: la mayor parte del fichero son cabeceras, tablas de símbolos y secciones de solo lectura. En un juego grande el código pesa mucho más, pero la cuenta del offset sigue siendo la misma.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué offset tiene `salud` dentro de la región y cuántos bytes mide `.text`?</summary>

<code>0x38</code>; <code>.text</code> mide <code>0x1e0</code> (480 bytes).

</details>
## Paso 2 — Los candidatos del escaneo

```bash
python3 scan.py
```

**Antes de ejecutarlo.** El escáner busca el entero 100 en todas las regiones `rw-p`. ¿Cuántos candidatos salen?

**Qué deberías ver.**

```text
hijo: pid=152993
candidatos=4
  0x6040e6971038 /workspace/reverse-engineering-course/labs/gamehack/objetivo
  0x7004819560d4 /usr/lib/x86_64-linux-gnu/libc.so.6
  0x7fff5721e7f8 [stack]
  0x7fff5721eb40 [stack]
```

Cuatro: uno en `objetivo`, uno en `libc` y dos en la pila. Solo el primero es `salud`; los otros son coincidencias.

Ese número de cuatro candidatos es la razón por la que un escaneo de un solo paso no basta nunca: hay que cambiar el valor y volver a buscar. Con tres búsquedas (100, 90, 80) y filtro por región queda uno.

Ese número de candidatos depende del valor buscado: 100 es un número común y aparece en varias bibliotecas; un valor raro como 250 o 1337 daría menos coincidencias. Por eso el escaneo se combina siempre con un cambio de valor.

Ese escaneo se puede hacer más fino: limitar el rango a la región de `objetivo`, buscar solo valores alineados o repetir la búsqueda tras un cambio. Cada filtro reduce el número de candidatos, y la combinación de todos deja uno.

<details class="checkpoint">
<summary>Checkpoint: ¿Cuántos candidatos hay y en qué tres regiones están?</summary>

Cuatro: &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;objetivo&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;, &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;libc&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt; y dos en la pila.

</details>
## Paso 3 — El hash de `.text`

```bash
python3 integridad.py objetivo b28c439752ed88431d345f2292ed0b09f5fc602789d20904e9cbcdb98aff6fe6
```

**Antes de ejecutarlo.** El hash esperado es `b28c43…`. ¿Coincide con el del fichero?

**Qué deberías ver.**

```text
.text offset=0x1090 size=0x1e0
sha256=b28c439752ed88431d345f2292ed0b09f5fc602789d20904e9cbcdb98aff6fe6
OK
```

Coincide. Y si se cambia un byte de `.text` en una copia, el hash pasa a `a4390b…` y el script dice `ALTERADO`. La cuenta es sencilla: 480 bytes de código, un SHA-256 de 32 bytes y una comparación exacta entre dos cadenas hexadecimales.

Ese par de hashes es la evidencia de la detección: el original `b28c43…` y el parcheado `a4390b…`. Un anti-cheat guarda el primero y compara; si no coincide, sabe que el código cambió.

Ese hash también se puede calcular a mano con `dd` y `sha256sum`: se extraen 480 bytes desde el offset `0x1090` y se hashean. Hacerlo a mano confirma que el script no está leyendo otra sección por error.

Ese par de hashes también sirve para comparar dos builds: si el hash de `.text` cambia entre dos versiones, el código cambió; si solo cambia el de `.data`, cambió una tabla o un valor inicial. Es una forma rápida de ver qué tocó un parche.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué dos valores tiene el hash de `.text`: el original y el parcheado?</summary>

<code>b28c43…</code> original y <code>a4390b…</code> parcheado.

</details>
## Paso 4 — El rango que delata el 999

```bash
python3 servidor.py
```

**Antes de ejecutarlo.** El servidor simulado recibe salud 100, 999 y munición 999. ¿Cuáles acepta?

**Qué deberías ver.**

```text
{'salud': 100, 'municion': 30} -> ACEPTADO
{'salud': 999, 'municion': 30} -> RECHAZADO: salud fuera de rango
{'salud': 80, 'municion': 999} -> RECHAZADO: municion fuera de rango
```

Solo el primero. El 999 de salud es imposible porque el máximo es 100; el 999 de munición, porque el máximo es 30. Dos comparaciones bastan para rechazar los tres estados manipulados, y eso es lo que hace que la validación de rango sea la detección más rentable de todas.

Esa validación es la más barata de las tres y la única que no depende del cliente. Dos comparaciones en el servidor rechazan cualquier estado imposible, aunque el atacante haya escrito en memoria o parcheado el binario.

Esa validación se puede hacer en el cliente y en el servidor. En el cliente es un `clamp`; en el servidor es un rechazo. La diferencia es que el atacante puede saltarse el `clamp`, pero no el rechazo del servidor.

Ese rechazo se puede registrar para estadística: cuántos estados imposibles llegan por hora, de qué cuentas, con qué valores. Esa telemetría es la que permite distinguir un bug de un ataque y decidir si se expulsa o se investiga.

<details class="checkpoint">
<summary>Checkpoint: ¿Por qué el estado con salud 999 se rechaza?</summary>

Porque 999 es mayor que el máximo permitido (100).

</details>
## Paso 5 — El coste del hash

```bash
python3 -c "
import time, hashlib
t = time.perf_counter()
d = open('objetivo','rb').read()[0x1090:0x1090+0x1e0]
hashlib.sha256(d).hexdigest()
print(f'{(time.perf_counter()-t)*1000:.2f} ms')"
```

**Antes de ejecutarlo.** ¿Cuánto tarda el hash de 480 bytes incluyendo el arranque de Python?

**Qué deberías ver.**

```text
7.54 ms
```

7,54 ms, casi todo arranque del intérprete de Python. En un juego en C++ el hash de `.text` cada 30 s cuesta menos de un milisegundo. La validación de rango es aún más barata: dos comparaciones y ninguna lectura de fichero.

Ese tiempo es el de un script de Python; en un juego en C++ el hash de 480 bytes sería cuestión de microsegundos. La conclusión es que las tres detecciones son baratas y se pueden combinar sin coste apreciable.

Esa medida incluye el arranque del intérprete; para medir solo el hash habría que repetir la operación muchas veces dentro del mismo proceso. Aun así, el orden de magnitud es el correcto: milisegundos, no segundos.

Ese coste se puede reducir más: hashear solo al arrancar y después comparar una muestra de páginas, o usar un hash más rápido como xxHash si no se necesita resistencia criptográfica. Para detectar parches accidentales basta; para un atacante decidido, no.

<details class="checkpoint">
<summary>Checkpoint: ¿Por qué el coste de hashear `.text` es despreciable en un juego?</summary>

Porque &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;.text&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt; es pequeño y el hash es lineal; hacerlo cada 30 s no se nota.

</details>
## Cómo se corrige

Las cinco cuentas se corrigen con la herramienta que las produce. El offset se contrasta con `readelf -sW` y con `maps`: `0x4038 - 0x4000 = 0x38`. Los candidatos se contrastan con `scan2.py`: tras tres búsquedas y filtro por región queda uno. El hash se contrasta con `sha256sum` sobre la sección extraída con `dd`.

El rango se contrasta con casos límite: 0, 100, 101 y -1. Y el coste se contrasta repitiendo la medida varias veces: el valor estable es el que importa, no el primero que sale. Si una cuenta no cuadra, el error suele estar en la base usada (fichero o región) o en el tamaño leído, no en la herramienta.

## Ejercicios propuestos

1. Calcula el offset de `municion` dentro de la región y comprueba que es `salud + 4`.
2. Cambia el valor inicial de `salud` a 250 y cuenta los candidatos del escaneo.
3. Calcula el hash de `.data` y comprueba que el trainer no lo cambia en disco.
4. Añade al servidor una regla de coherencia y pruébala con un estado imposible.
5. Mide el tiempo de 1000 comprobaciones de rango y compáralo con el hash.

## Soluciones

1. `municion` está en `0x403c`; `0x403c - 0x4000 = 0x3c`, que es `0x38 + 4`.
2. `scan.py` da un número distinto de candidatos; el valor 250 es menos común que 100.
3. `readelf -SW objetivo | grep " .data "` da offset y tamaño; el hash no cambia porque el trainer escribe en memoria.
4. Regla: si `salud > 100` y no hay evento de curación, rechazar.
5. El rango tarda microsegundos; el hash, milisegundos por el arranque.

## Lo que acabas de aprender

El módulo 09 deja cinco cuentas: un offset (`0x38`), cuatro candidatos, un hash (`b28c43…`), un rango (999 > 100) y un coste (7,54 ms). Cada una corresponde a una pieza del laboratorio: el mapa de memoria, el escáner, la integridad, la validación y la medida.

Y la idea que las une: el estado del juego es un dato en memoria, y toda manipulación deja una señal en algún sitio. El trabajo del defensor es tener la señal adecuada para cada manipulación y saber cuánto cuesta mirarla.

## Para profundizar

- [Estado en memoria](02-estado-en-memoria.md), [Trainer](03-trainer-lectura-escritura.md) y [Detecciones](04-detecciones.md).
- [La frontera](01-frontera-legal.md).
- `proc(5)`, `readelf(1)` y `sha256sum(1)`.

## Fuentes

- Salidas capturadas con Python 3.13, binutils y GCC 14.2.0 sobre `labs/gamehack/`.
- Contenido original del curso bajo CC BY-NC-SA 4.0.
