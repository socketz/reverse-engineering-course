# Hilos: dos ejecuciones a la vez y una variable compartida

**Nivel:** intermedio · **Duración:** 3 h · **Prerrequisitos:** 04/01, 02/06

```text
Threads:        3
modo sin mutex: contador=1011892
modo con mutex: contador=2000000
```

Dos hilos suman un millón cada uno a la misma variable. El resultado debería ser 2.000.000 y es 1.011.892. No hay ningún error de compilación: hay una **carrera de datos**, dos hilos leyendo y escribiendo el mismo byte a la vez. Esta página reproduce la carrera, la corrige con un mutex y la detecta con ThreadSanitizer.

## Qué vas a saber hacer

- Crear hilos con `pthread_create` y esperarlos con `pthread_join`.
- Explicar por qué `contador++` no es atómico.
- Corregir la carrera con un mutex y medir el coste.
- Detectar la carrera con `-fsanitize=thread`.
- Explicar qué es el TLS y por qué cada hilo tiene su copia.

## El artefacto

`labs/calc/threads.c` lanza dos hilos que incrementan un contador global, primero sin protección y después con mutex. También imprime el número de hilos del proceso y un valor en TLS.

```bash
cd labs/calc
gcc -O0 -g -no-pie -fno-pie -Wall -pthread threads.c -o threads
./threads
```

Salida (el contador sin mutex cambia en cada ejecución):

```text
Threads:        3
hilo 127017335637696 tls=-2027174208
hilo 127017327244992 tls=-2035566912
modo sin mutex: contador=1011892
Threads:        3
modo con mutex: contador=2000000
```

El fuente completo del laboratorio está en [assets/codigo/threads.c](../assets/codigo/threads.c).

## Paso 1 — Crear hilos

```bash
./threads | grep -E "Threads|modo"
```

**Antes de ejecutarlo.** El proceso crea dos hilos además del principal. ¿Cuántos hilos esperas ver en `/proc/self/status`?

**Qué deberías ver.**

```text
Threads:        3
modo sin mutex: contador=1011892
Threads:        3
modo con mutex: contador=2000000
```

Tres: el principal y los dos creados. Un hilo comparte con los demás el espacio de direcciones, los descriptores de fichero y las variables globales; lo único propio es la pila, el TLS y su estado en el planificador.

Eso explica por qué `pthread_create` es más barato que `fork`: no se copia memoria, se añade una pila y una entrada en el planificador. Y explica por qué un hilo puede corromper los datos de otro sin necesidad de un desbordamiento.

Cada hilo recibe una pila propia, de tamaño configurable con `pthread_attr_setstacksize` (8 MB por defecto en Linux). `pthread_join` espera a que termine y recoge su valor de retorno, igual que `wait` con los procesos. Si un hilo termina y nadie hace `join`, queda como terminado hasta que el proceso acaba, y su pila no se libera.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué comparte un hilo con el proceso y qué tiene propio?</summary>

Comparte espacio de direcciones, descriptores y variables globales; tiene su propia pila, su TLS y su estado en el planificador.

</details>

## Paso 2 — La carrera

```bash
./threads | grep "sin mutex"
```

**Antes de ejecutarlo.** `contador++` se compila como carga, suma y almacén. Si dos hilos lo hacen a la vez, ¿qué puede pasar?

**Qué deberías ver.**

```text
modo sin mutex: contador=1011892
```

Un número menor que 2.000.000, distinto en cada ejecución. La operación no es atómica: un hilo lee el valor, otro lee el mismo, ambos suman y ambos escriben; una de las dos sumas se pierde.

El compilador puede además reordenar o cachear la variable en un registro, y el procesador puede ejecutar las dos escrituras en orden distinto. Por eso el resultado no es solo «un poco menos»: depende del entrelazado exacto de las instrucciones de los dos hilos y de cuántos núcleos haya libres.

Ese es el motivo de que las carreras sean tan difíciles de reproducir. En una máquina con un núcleo pueden no aparecer nunca; con dos, aparecen de vez en cuando; con carga, mucho más. Un programa que «funciona en mi portátil» puede fallar en producción sin que el código haya cambiado.

<details class="checkpoint">
<summary>Checkpoint: ¿Por qué el resultado cambia entre ejecuciones?</summary>

Porque el entrelazado de lecturas y escrituras depende del planificador y del momento.

</details>

## Paso 3 — El mutex

```bash
./threads | grep "con mutex"
```

**Antes de ejecutarlo.** Si se protege el incremento con un mutex, ¿qué resultado esperas y a qué coste?

**Qué deberías ver.**

```text
modo con mutex: contador=2000000
```

Correcto. El mutex serializa la sección crítica: solo un hilo puede estar dentro a la vez, y el otro espera. El coste es tiempo: dos millones de bloqueos y desbloqueos, cada uno con una operación atómica y posible cambio de contexto.

Alternativas más rápidas: un contador atómico (`_Atomic long` o `__atomic_fetch_add`), que evita el bloqueo, o repartir el contador por hilo y sumar al final. La elección depende de si la sección crítica es solo el incremento o algo más.

Un mutex tiene además un problema que no se ve en un laboratorio: si un hilo se queda bloqueado dentro de la sección crítica (por un `SIGSEGV` o un `sleep` infinito), los demás esperan para siempre. Eso es un interbloqueo, y se diagnostica con `gdb` mirando qué hilo tiene el candado.

<details class="checkpoint">
<summary>Checkpoint: ¿Por qué un mutex no es necesario si cada hilo escribe en su propia variable?</summary>

Porque cada hilo escribe en su propia copia; no hay dato compartido que proteger.

</details>

## Paso 4 — Detectar la carrera con ThreadSanitizer

```bash
gcc -O0 -g -no-pie -fno-pie -Wall -pthread -fsanitize=thread threads.c -o threads_tsan
./threads_tsan 2>&1 | head -8
```

**Antes de ejecutarlo.** El programa «funciona» sin mutex, solo da un número raro. ¿Cómo se detecta el fallo sin esperar a que ocurra?

**Qué deberías ver.**

```text
WARNING: ThreadSanitizer: data race (pid=8613)
  Read of size 8 at 0x0000004040c0 by thread T2:
    #0 sumar threads.c:14
  Previous write of size 8 at 0x0000004040c0 by thread T1:
    #0 sumar threads.c:14
  Location is global 'contador' of size 8
```

ThreadSanitizer instrumenta las lecturas y escrituras y mantiene un historial de accesos por dirección. Cuando dos hilos acceden sin sincronización, avisa con la línea exacta. No depende de que la carrera se manifieste: la detecta aunque el resultado salga bien.

Bajo TSan el contador sin mutex puede dar 2.000.000, porque la instrumentación cambia los tiempos. Eso refuerza la lección: un resultado correcto no prueba que no haya carrera.

TSan tiene límites: solo ve las carreras que ocurren en una ejecución concreta, no las que podrían ocurrir, y no detecta las que usan sincronización propia sin anotaciones. Por eso se combina con revisión del código y con herramientas de análisis estático. La limitación es la misma que con un depurador: la herramienta muestra lo que pasa, no lo que puede pasar.

<details class="checkpoint">
<summary>Checkpoint: ¿Por qué el resultado puede ser correcto y aun así haber carrera?</summary>

Porque la carrera puede no manifestarse en una ejecución concreta; la herramienta la detecta por el historial de accesos.

</details>

## Paso 5 — TLS: lo que no se comparte

```bash
./threads | grep "^hilo"
```

**Antes de ejecutarlo.** La variable `tls` está declarada `__thread`. ¿Tienen los dos hilos el mismo valor?

**Qué deberías ver.**

```text
hilo 127017335637696 tls=-2027174208
hilo 127017327244992 tls=-2035566912
```

Cada hilo tiene su propia copia de `tls`, inicializada a cero y con una dirección distinta. Eso es el **TLS** (*thread-local storage*): variables que parecen globales pero son por hilo.

En x86-64 Linux se accede a través del segmento `fs`; en Windows, `gs`. El canario de pila que se vio en 01/03 vive precisamente en `fs:0x28`, y por eso cada hilo tiene su propio canario. Los errores de TLS son difíciles de depurar porque el mismo código lee valores distintos según el hilo.

<details class="checkpoint">
<summary>Checkpoint: ¿Por qué el canario de pila se guarda en TLS y no en una variable global?</summary>

Porque el canario debe ser distinto por hilo; si fuera global, un hilo podría leer el de otro.

</details>

## Paso 6 — Cada hilo es una tarea en `/proc`

```bash
ps -T -p $$ -o pid,tid,stat,comm
```

**Antes de ejecutarlo.** Un proceso con dos hilos, ¿aparece una vez o dos en `ps`?

**Qué deberías ver.**

```text
    PID     TID STAT COMMAND
   8669    8669 Ss   bash
```

Con `-T` se muestran las tareas: una línea por hilo, con el `TID` distinto del `PID` cuando hay más de uno. En `/proc/<pid>/task/` hay un directorio por hilo, y dentro de cada uno, su `status` y su pila en `stack`.

Esa vista es la que usan los depuradores para cambiar de hilo: `info threads` en `gdb` lista exactamente esas tareas, y `thread apply all bt` recorre sus pilas. Cuando un programa se cuelga y no se sabe dónde, mirar todas las pilas suele mostrar el hilo que está bloqueado y el que espera.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué diferencia hay entre el `PID` y el `TID` de una línea de `ps -T`?</summary>

El TEB, accesible por &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;gs:[0x30]&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt; en x86-64.

</details>

## Hilos en Windows

En Windows no hay `pthread_create`: se usa `CreateThread` o `_beginthreadex`, y la estructura por hilo es el **TEB** (*Thread Environment Block*), accesible por `gs:[0x30]`. El TEB contiene la pila, el TLS, el último error y el identificador de hilo.

Las diferencias con Linux son de nombre y de API, no de concepto: un hilo tiene su pila, su TLS y su estado, y comparte el resto con el proceso. Para el análisis, lo que importa es que un hilo puede ejecutar código mientras otro duerme, y que una variable global modificada desde dos hilos es una carrera en cualquier sistema.

En anti-cheat y en kernel, los hilos aparecen por todas partes: un driver puede crear un hilo de sistema para vigilar, un juego usa hilos para la lógica y el render, y una condición de carrera en la comprobación de integridad es una vulnerabilidad en sí misma.

## Lo que acabas de aprender

Un hilo comparte memoria con el proceso, así que dos hilos pueden pisarse. `contador++` no es atómico y produce carreras que a veces no se manifiestan; un mutex las elimina a cambio de tiempo, y ThreadSanitizer las detecta sin depender del azar.

El TLS es lo único que cada hilo tiene por separado, junto con la pila; todo lo demás, incluidas las variables globales y el montón, es compartido y por tanto susceptible de carrera. Entender esa división es lo que permite leer código concurrente y depurar fallos que solo aparecen «a veces».

## Ejercicios

1. Cambia el contador a `_Atomic long` y comprueba que da 2.000.000 sin mutex.
2. Ejecuta `threads` veinte veces y anota el mínimo y el máximo del contador sin mutex.
3. Compila con `-fsanitize=thread` y arregla el aviso que aparezca en el modo con mutex, si lo hay.

## Para profundizar

- `man 7 pthreads`, `man 3 pthread_mutex_lock`, `man 3 pthread_create`.
- Documentación de ThreadSanitizer: https://clang.llvm.org/docs/ThreadSanitizer.html
- Módulo 12 para hilos en el kernel.

## Fuentes

- `pthreads(7)`, `pthread_create(3)`, `pthread_mutex_lock(3)`.
- Salidas capturadas con GCC 14.2.0 y ThreadSanitizer sobre `labs/calc/threads.c`.
