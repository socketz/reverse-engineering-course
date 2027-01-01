# Estado en memoria: `gdb`, `/proc/<pid>/mem` y el artefacto de los falsos positivos

**Nivel:** intermedio · **Duración:** 3 h · **Prerrequisitos:** 09/01, 04/03, 06/05

```text
$ gdb -q -batch -ex "start" -ex "p &salud" -ex "x/wx &salud" -ex "p salud" ./objetivo
$1 = (volatile int *) 0x5afa08593038 <salud>
0x5afa08593038 <salud>:	0x00000064
$2 = 100
$ python3 scan.py
hijo: pid=152993
candidatos=4
  0x6040e6971038 /workspace/.../labs/gamehack/objetivo
  0x7004819560d4 /usr/lib/x86_64-linux-gnu/libc.so.6
  0x7fff5721e7f8 [stack]
  0x7fff5721eb40 [stack]
```

Localizar un valor en memoria es fácil cuando se sabe dónde mirar y difícil cuando no. Esta página hace las dos cosas: primero mira con `gdb` en el proceso hijo, donde los símbolos están a la vista; después busca a ciegas con `/proc/<pid>/mem` y aparece el problema real: cuatro direcciones contienen el valor 100 y solo una es la buena.

## Qué vas a saber hacer

- Leer una variable global en un proceso vivo con `gdb`.
- Explicar por qué `gdb -p` falla en este contenedor y cómo se rodea.
- Escribir un escáner de valores sobre `/proc/<pid>/mem`.
- Reducir candidatos con búsquedas sucesivas e intersección.
- Distinguir un falso positivo de una dirección válida.

## Paso 1 — `gdb` como padre

```bash
gdb -q -batch -ex "start" -ex "p &salud" -ex "x/wx &salud" -ex "p salud" \
    -ex "p &municion" -ex "x/wx &municion" ./objetivo
```

**Antes de ejecutarlo.** `start` ejecuta el programa hasta `main`. ¿Qué dirección tiene `salud` en tiempo de ejecución y qué valor contiene?

**Qué deberías ver.**

```text
Temporary breakpoint 1, main () at objetivo.c:9
9	    setvbuf(stdout, NULL, _IONBF, 0);
$1 = (volatile int *) 0x5afa08593038 <salud>
0x5afa08593038 <salud>:	0x00000064
$2 = 100
$3 = (volatile int *) 0x5afa0859303c <municion>
0x5afa0859303c <municion>:	0x0000001e
```

`salud` está en `0x5afa08593038` y vale `0x64` (100); `municion` está en `0x5afa0859303c` y vale `0x1e` (30). La diferencia con `readelf` es la base: `0x5afa08593038 - 0x4038 = 0x5afa0858f000`, que es la base aleatoria de esta ejecución.

Ese `x/wx` (examinar una palabra de 4 bytes en hexadecimal) es la forma de ver el valor tal como está en memoria, no como lo interpreta el propio depurador.

Ese `0x5afa0858f000` es la base aleatoria de esta ejecución concreta; en la siguiente será otra dirección distinta. Lo que no cambia nunca es el offset `0x4038`, que es el que se ve en `readelf`. Un trainer que guarde solo la dirección absoluta funciona una vez y falla siempre al reiniciar el juego.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué valor tiene `salud` en memoria y en qué dirección?</summary>

<code>0x64</code> (100) en <code>0x5afa08593038</code>.

</details>
## Paso 2 — `gdb -p` no puede adjuntarse

```bash
(sleep 3 | ./objetivo >/dev/null 2>&1 &)
sleep 0.3
P=$(pgrep -n objetivo)
gdb -q -batch -p $P -ex "p &salud" 2>&1 | tail -2
cat /proc/sys/kernel/yama/ptrace_scope
```

**Antes de ejecutarlo.** `gdb -p` se adjunta a un proceso que ya corre. ¿Lo permite este sistema?

**Qué deberías ver.**

```text
ptrace: Operation not permitted.
No symbol table is loaded.  Use the "file" command.
1
```

`ptrace_scope = 1` es la política de Yama: un proceso solo puede trazar a sus descendientes, salvo que tenga `CAP_SYS_PTRACE`. `gdb -p` no es padre de `objetivo`, así que el kernel lo rechaza. En este contenedor tampoco hay `CAP_SYS_PTRACE` (se vio en 04/05 con `CapEff`), de modo que la única vía es que el trazador sea el padre.

Ese detalle de Yama explica perfectamente el diseño de `trainer.c`: hace `fork`, el hijo hace `exec` de `objetivo` y el padre lee `/proc/<pid>/mem`. No es una comodidad, es el requisito del kernel.

Ese `1` de `ptrace_scope` se puede cambiar como root escribiendo en `/proc/sys/kernel/yama/ptrace_scope`, pero no es lo que se hace en un laboratorio: se acepta la política y se diseña el trainer como padre, que es además lo que hace un lanzador de juegos.

<details class="checkpoint">
<summary>Checkpoint: ¿Por qué `gdb -p` falla y por qué el trainer hace `fork`?</summary>

Porque Yama solo permite trazar descendientes y el proceso no tiene &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;CAP_SYS_PTRACE&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;; el trainer hace &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;fork&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt; para ser padre.

</details>
## Paso 3 — Escanear a ciegas

```bash
python3 scan.py
```

**Antes de ejecutarlo.** `scan.py` lanza `objetivo` como hijo, recorre las regiones `rw-p` y busca el entero 100. ¿Cuántas direcciones lo contienen?

**Qué deberías ver.**

```text
hijo: pid=152993
candidatos=4
  0x6040e6971038 /workspace/reverse-engineering-course/labs/gamehack/objetivo
  0x7004819560d4 /usr/lib/x86_64-linux-gnu/libc.so.6
  0x7fff5721e7f8 [stack]
  0x7fff5721eb40 [stack]
```

Cuatro candidatos: uno en el ejecutable (la buena), uno en `libc` y dos en la pila. El 100 aparece en más sitios de los que parece: constantes de la biblioteca, variables locales del cargador, restos de llamadas anteriores.

Ese es el problema real del game hacking en estado puro y sin adornos de ningún tipo posible en absoluto hoy en día mismo, sin más ni más que añadir al respecto: un valor común como 100 no identifica por sí solo una dirección de memoria concreta. En un juego con miles de entidades, la primera búsqueda da decenas de miles de candidatos.

Ese escáner recorre todas las regiones `rw-p` de menos de 64 MB y lee cuatro bytes alineados a 4 en cada posición. Es lento y simple, pero suficiente para el laboratorio; en un juego habría que limitar el rango y usar `process_vm_readv` para no hacer una lectura por región.

<details class="checkpoint">
<summary>Checkpoint: ¿Cuántos candidatos aparecen y en qué tres regiones?</summary>

Cuatro: ejecutable, &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;libc&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt; y dos en la pila.

</details>
## Paso 4 — Reducir candidatos cambiando el valor

```bash
python3 scan2.py
```

**Antes de ejecutarlo.** `scan2.py` busca 100, envía `d` (salud 90), busca 90, envía `d` (salud 80) y busca 80. ¿Cuántos candidatos sobreviven a las tres búsquedas?

**Qué deberías ver.**

```text
candidatos con 100: 4
candidatos con 90: 2
candidatos con 80: 2
interseccion: ['0x55a4571ba038', '0x7ffe1f825558']
en objetivo: ['0x55a4571ba038']
```

De cuatro candidatos quedan dos tras la intersección: uno en el ejecutable y otro en la pila. El de la pila es un falso positivo que casualmente también cambia con el valor (es el argumento de una función que recibe la salud). Al filtrar por la región de `objetivo`, queda uno: `0x55a4571ba038`.

Esa es la técnica clásica: buscar, cambiar el valor en el juego, volver a buscar y quedarse con la intersección. Con dos o tres pasos se pasa de miles a unos pocos.

Ese filtro por región es justo lo que separa un escáner de un trainer de verdad: el escáner dice «aquí hay un 100»; el trainer sabe que el 100 que importa está en la región del módulo, en el offset `0x38`.

<details class="checkpoint">
<summary>Checkpoint: ¿Por qué el candidato de la pila sobrevive a la intersección?</summary>

Porque esa posición de la pila también recibe el valor de la salud en alguna llamada.

</details>
## Paso 5 — Del valor al offset

```bash
python3 -c "
region = 0x55a4571ba000
dir_salud = 0x55a4571ba038
print(hex(dir_salud - region))
print(hex(0x4038))"
```

**Antes de ejecutarlo.** La región de `objetivo` empieza en `0x55a4571ba000` y `salud` está en `0x55a4571ba038`. ¿Qué offset da?

**Qué deberías ver.**

```text
0x38
0x4038
```

`0x38` es el offset dentro de la región mapeada; `0x4038` es el offset dentro del fichero. La región empieza en `base + 0x4000`, así que `0x4000 + 0x38 = 0x4038`.

Ese offset es lo que se guarda en un trainer serio: no la dirección, que cambia con ASLR, sino el desplazamiento desde la base del módulo. En un juego real el offset es el de la estructura dentro del heap, y la base se obtiene de `/proc/<pid>/maps`.

Ese cálculo de offset es el mismo que se hace con `readelf` para cualquier sección: restar la base del módulo. Y es lo que permite que el trainer siga funcionando tras un reinicio, porque la base cambia pero el offset no.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué offset se guarda en un trainer: la dirección absoluta o el desplazamiento desde la base?</summary>

El desplazamiento desde la base del módulo.

</details>
## Paso 6 — Por qué un juego real es más difícil

```bash
python3 -c "
print('heap: miles de candidatos; punteros: cadena de offsets; valores: rangos y duplicados')"
```

**Antes de ejecutarlo.** El laboratorio tiene el estado en `.data` y con un símbolo. ¿Qué cambia en un juego?

**Qué deberías ver.**

```text
heap: miles de candidatos; punteros: cadena de offsets; valores: rangos y duplicados
```

Tres diferencias. Primera, el estado está en el heap, no en globales: la región es anónima y grande. Segunda, se llega por una cadena de punteros (módulo → objeto → componente → campo), y cada eslabón hay que encontrarlo. Tercera, los valores se repiten: muchos enemigos con 100 de vida, y hay que distinguir el tuyo del resto.

Frente a eso, el laboratorio es un caso de juguete. Pero el método —buscar, cambiar, re-buscar, filtrar por región— es el mismo.

Esa lista es también la razón por la que existen los pointer scans: encontrar la cadena de offsets que lleva del módulo al valor es más estable que encontrar el valor, porque los offsets no cambian con ASLR.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué tres diferencias hacen más difícil un juego real?</summary>

Estado en el heap, cadena de punteros y valores duplicados.

</details>
## Lo que acabas de aprender

Un valor en memoria se localiza con `gdb` cuando se es padre del proceso y con un escáner de `/proc/<pid>/mem` cuando no. La primera búsqueda da falsos positivos; cambiando el valor y repitiendo la búsqueda se reducen a unos pocos, y filtrando por la región del módulo queda uno.

Lo que se guarda es el offset, no la dirección: ASLR cambia la base en cada ejecución. Y lo que se aprende es que un valor común no basta para identificar una dirección: hacen falta varias búsquedas y un filtro por región.

## Cómo se corrige

La lectura con `gdb` se corrige comprobando que el proceso es hijo: si `gdb -p` da «Operation not permitted», es Yama, no un fallo de símbolos. El escáner se corrige validando que cada región se lee completa y que el valor se busca alineado a 4; si no, aparecen candidatos falsos por lecturas parciales.

El ejercicio de los 250 se corrige cambiando el valor inicial y viendo que el número de candidatos cambia: un valor raro tiene menos falsos positivos que uno común. Y el de `municion` se corrige buscando 30 y comprobando que la dirección hallada es `salud + 4`.

## Ejercicios

1. Cambia el valor inicial de `salud` a 250 y repite `scan.py`: ¿cuántos candidatos salen?
2. Añade a `scan.py` un filtro que ignore la pila y mira cuántos quedan.
3. Busca `municion` (30) con el mismo método y comprueba que está a 4 bytes de `salud`.

## Para profundizar

- [La frontera](01-frontera-legal.md) y [Trainer](03-trainer-lectura-escritura.md).
- [Detecciones](04-detecciones.md).
- `proc(5)` para `/proc/<pid>/maps` y `/proc/<pid>/mem`.

## Fuentes

- Salidas capturadas con gdb 16.3, GCC 14.2.0 y Python 3.13 sobre `labs/gamehack/`.
- Contenido original del curso bajo CC BY-NC-SA 4.0.
