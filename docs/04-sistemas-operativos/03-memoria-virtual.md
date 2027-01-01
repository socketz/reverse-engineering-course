# Memoria virtual: reservar no es usar

**Nivel:** intermedio · **Duración:** 3 h · **Prerrequisitos:** 01/01, 04/01

```text
antes                    VmSize: 2552 kB    VmRSS: 1348 kB
tras mmap 256MB          VmSize: 264696 kB  VmRSS: 1476 kB
tras tocar 1 byte/pag    VmSize: 264696 kB  VmRSS: 263620 kB
```

`mmap` de 256 MB hace crecer `VmSize` en 262.144 kB y deja `VmRSS` casi igual. El proceso ha reservado direcciones, pero no tiene memoria física todavía. Al escribir un byte en cada página, `VmRSS` sube a 263 MB. Esta página mide esa diferencia y explica qué la gobierna.

## Qué vas a saber hacer

- Distinguir memoria virtual reservada de memoria física usada.
- Explicar el *demand paging* y la página de 4 kB.
- Reconocer el copy-on-write tras un `fork`.
- Leer `smaps` y entender `Pss` frente a `Rss`.
- Saber qué es una página contigua (THP) y por qué importa.

## El artefacto

`labs/calc/vmem.c` reserva 256 MB con `mmap`, escribe un byte por página, hace `fork` y observa el efecto en el hijo.

```bash
cd labs/calc
gcc -O0 -g -no-pie -fno-pie -Wall vmem.c -o vmem
./vmem
```

Salida (varía unos kilobytes entre ejecuciones):

```text
antes                    VmSize: 2552 kB    VmRSS: 1348 kB
tras mmap 256MB          VmSize: 264696 kB  VmRSS: 1476 kB
tras tocar 1 byte/pag    VmSize: 264696 kB  VmRSS: 263620 kB
hijo tras escribir       VmSize: 264696 kB  VmRSS: 262884 kB
padre tras escribir hijo VmSize: 264696 kB  VmRSS: 263684 kB
```

El fuente completo del laboratorio está en [assets/codigo/vmem.c](../assets/codigo/vmem.c).

## Paso 1 — `mmap` reserva, no ocupa

```bash
./vmem | sed -n '1,2p'
```

**Antes de ejecutarlo.** Se piden 256 MB. ¿Cuánto esperas que crezca `VmRSS` justo después?

**Qué deberías ver.**

```text
antes                    VmSize: 2552 kB    VmRSS: 1348 kB
tras mmap 256MB          VmSize: 264696 kB  VmRSS: 1476 kB
```

`VmSize` sube 262.144 kB exactos (256 MB), pero `VmRSS` casi no se mueve: unos 128 kB de la página de tablas. `mmap` anónimo no asigna páginas físicas; solo anota en la tabla de páginas que ese rango existe y es válido.

Esa es la primera idea de la memoria virtual: el proceso ve un espacio de direcciones propio y contiguo, y el kernel decide qué página física hay detrás de cada dirección, si la hay.

Si el sistema permitiera reservar siempre, dos procesos podrían pedir más memoria de la física disponible y el kernel tendría que matar a uno al usarla. Por eso existe el **overcommit**: el kernel acepta reservas grandes y solo falla cuando de verdad no hay página al tocarla. En Linux se controla con `vm.overcommit_memory`; el modo por defecto heurístico permite casi todo y confía en que no se use a la vez.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué estructura del kernel guarda la correspondencia entre una dirección virtual y su página física?</summary>

La tabla de páginas del proceso.

</details>

## Paso 2 — El fallo de página

```bash
./vmem | sed -n '3p'
```

**Antes de ejecutarlo.** El bucle escribe un byte cada 4096 bytes. ¿Cuántas páginas toca y qué pasa con `VmRSS`?

**Qué deberías ver.**

```text
tras tocar 1 byte/pag    VmSize: 264696 kB  VmRSS: 263620 kB
```

Toca `256 MB / 4 kB = 65.536` páginas. Cada primera escritura provoca un **fallo de página**: el kernel busca una página física libre, actualiza la tabla y deja que la escritura continúe. Es transparente para el programa, pero es una llamada al kernel por página.

Tocar un byte por página basta porque la unidad de asignación es la página: escribir en el primero reserva los 4 kB completos, y el resto queda disponible sin coste adicional hasta que se ensucie. Eso explica que un array disperso consuma mucha más memoria de la que parece.

Los fallos de página se dividen en **menores**, cuando la página está en memoria pero no en la tabla (o es anónima y hay que darla), y **mayores**, cuando hay que leerla del disco. Un programa que arranca en frío provoca miles de fallos menores; uno que lee un fichero grande mapeado provoca mayores. Se cuentan con `getrusage` o con `/usr/bin/time -v`, y son la primera métrica cuando algo «va lento sin hacer nada».

<details class="checkpoint">
<summary>Checkpoint: ¿Cuántas páginas toca el bucle si se escribe un byte cada 8192 bytes?</summary>

32.768 páginas, la mitad.

</details>

## Paso 3 — El tamaño de página

```bash
getconf PAGESIZE
```

**Antes de ejecutarlo.** ¿Es 4 kB en todas las arquitecturas?

**Qué deberías ver.**

```text
4096
```

4 kB es lo habitual en x86-64, pero no universal: ARM puede usar 16 kB o 64 kB, y algunas arquitecturas 8 kB. El tamaño afecta a la granularidad de la memoria y de los permisos: no se puede proteger media página.

Por eso `mprotect` redondea a páginas, por eso un desbordamiento que escribe 20 bytes después de un buffer puede tocar otra página, y por eso la granularidad de las protecciones depende del tamaño de página de la arquitectura.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué pasa si se intenta <code>mprotect</code> sobre una dirección que no es múltiplo de página?</summary>

<code>mprotect</code> falla con <code>EINVAL</code>: la dirección debe estar alineada al tamaño de página.

</details>

## Paso 4 — Copy-on-write tras `fork`

```bash
./vmem | sed -n '4,5p'
```

**Antes de ejecutarlo.** El hijo escribe en las mismas páginas que el padre. ¿Qué ocurre con la memoria del padre?

**Qué deberías ver.**

```text
hijo tras escribir       VmSize: 264696 kB  VmRSS: 262884 kB
padre tras escribir hijo VmSize: 264696 kB  VmRSS: 263684 kB
```

El padre conserva su `VmRSS` (unas fluctuaciones por la propia medición) y el hijo obtiene su propia copia. El kernel marca las páginas de ambos como solo lectura y compartidas, y solo copia la página concreta cuando alguien intenta escribir en ella: **copy-on-write**.

Eso hace que `fork` sea barato: no copia 256 MB, copia la tabla de páginas. El coste aparece cuando uno de los dos escribe, y entonces se copia la página concreta. Un `fork` seguido de `exec` (04/01) apenas paga copias: el hijo reemplaza la imagen antes de escribir.

El copy-on-write también explica un detalle de los depuradores: cuando `gdb` sigue a un proceso hijo, el proceso original y el seguido comparten páginas hasta que uno escribe. Si se modifica una variable en el depurador, el otro no lo ve.

<details class="checkpoint">
<summary>Checkpoint: ¿Cuánta memoria física extra necesita un <code>fork</code> que no escribe nada?</summary>

Casi ninguna: solo la tabla de páginas; las páginas de datos quedan compartidas hasta que alguien escribe.

</details>

## Paso 5 — `smaps`: quién comparte qué

```bash
grep -m1 -A12 "libc.so.6" /proc/self/smaps | sed -n '2,9p'
```

**Antes de ejecutarlo.** La libc está mapeada en todos los procesos. ¿Su memoria es privada o compartida?

**Qué deberías ver.**

```text
Size:                160 kB
KernelPageSize:        4 kB
MMUPageSize:           4 kB
Rss:                 148 kB
Pss:                  37 kB
Shared_Clean:        148 kB
```

`Shared_Clean` indica páginas limpias compartidas con otros procesos: el código de libc, que no cambia. `Pss` (*Proportional Set Size*) reparte las páginas compartidas entre los procesos que las usan: aquí, 37 kB de los 148 kB contados en `Rss`.

Esa es la diferencia que importa al medir memoria real: `Rss` cuenta la página completa en cada proceso, `Pss` la divide, y por eso la suma de `Pss` de todos los procesos se acerca a la memoria realmente ocupada. Un sistema con cien procesos usando libc no tiene cien veces el tamaño de libc en memoria.

<details class="checkpoint">
<summary>Checkpoint: ¿Por qué <code>Pss</code> es menor que <code>Rss</code> para una biblioteca compartida?</summary>

Porque las páginas compartidas se reparten entre todos los procesos que las mapean.

</details>

## Paso 6 — Páginas grandes

```bash
cat /sys/kernel/mm/transparent_hugepage/enabled
```

**Antes de ejecutarlo.** El kernel puede agrupar páginas de 4 kB en páginas de 2 MB. ¿Está activado?

**Qué deberías ver.**

```text
always [madvise] never
```

Los corchetes marcan el modo activo: `[madvise]`, es decir, solo se usan páginas grandes cuando el programa lo pide con `madvise(MADV_HUGEPAGE)`. En `always` se aplican siempre que se pueda; en `never`, nunca.

Una página de 2 MB reduce los fallos de página y mejora el acceso, pero desperdicia memoria si se usa mal y complica la explotación: la granularidad de permisos cambia. Por eso muchos sistemas dejan `madvise` como compromiso.

En seguridad, las páginas grandes tienen un efecto colateral conocido: si una región de 2 MB se marca como ejecutable, cualquier byte dentro de ella es ejecutable, lo que amplía lo que puede hacer un atacante con una escritura pequeña. Por eso algunos endurecimientos desactivan THP en procesos que manejan memoria no confiable.

<details class="checkpoint">
<summary>Checkpoint: ¿Cuántas páginas de 4 kB equivalen a una de 2 MB?</summary>

512 páginas de 4 kB.

</details>

## Cómo se mide

Tres herramientas dan tres vistas distintas del mismo proceso, y cada una responde a una pregunta diferente. `/proc/<pid>/status` resume `VmSize` y `VmRSS` en dos líneas, y es lo que usa el programa del ejemplo. `/proc/<pid>/smaps` desglosa cada mapeo con `Rss`, `Pss`, `Shared_Clean` y `Private_Dirty`, y es la que hay que mirar cuando dos procesos parecen usar memoria de más. `/usr/bin/time -v` da el pico (`Maximum resident set size`) y el número de fallos de página al terminar.

Para un programa que crece, la métrica útil es `VmRSS` a lo largo del tiempo; para un sistema con muchos procesos, `Pss`. Y para saber si el problema es de disco o de memoria, los fallos mayores: si crecen sin que `Rss` crezca, el culpable es la E/S.

## Lo que acabas de aprender

La memoria virtual es una promesa que el kernel hace al proceso: ve un rango de direcciones contiguo y propio, y el kernel asigna páginas físicas solo cuando se tocan, una por una. Por eso `VmSize` puede ser enorme con `VmRSS` pequeño, y por eso un programa que reserva sin tocar no consume memoria física aunque el número asuste. El `fork` comparte páginas con copy-on-write, y `smaps` distingue las privadas de las compartidas.

En Windows el modelo se expresa con `VirtualAlloc`: se **reserva** un rango (como `mmap` sin tocar) y se **confirma** (*commit*) para que cuente como memoria; el conjunto de páginas residentes se llama *working set*, y se consulta con `GetProcessMemoryInfo` o en el Administrador de tareas. Es la misma idea con otros nombres, y aparece al reservar memoria ejecutable en los laboratorios de kernel.

## Ejercicios

1. Reserva 1 GB, toca solo una página y comprueba la diferencia entre `VmSize` y `VmRSS`.
2. Llama a `madvise(MADV_HUGEPAGE)` sobre una región y observa `AnonHugePages` en `smaps`.
3. Mide cuánto tarda el bucle de tocar páginas con 4 kB frente a 2 MB.

## Para profundizar

- `man 2 mmap`, `man 2 mprotect`, `man 5 proc`, `man 2 madvise`.
- [Mapa de memoria](../01-binarios/01-memoria.md) para el punto de vista del proceso.
- Módulo 12 para la memoria del kernel.

## Fuentes

- `proc(5)` (`smaps`), `mmap(2)`, `madvise(2)`.
- Salidas capturadas con GCC 14.2.0 sobre `labs/calc/vmem.c`.
