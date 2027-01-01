# La frontera: modding, cheating e investigación

**Nivel:** intermedio · **Duración:** 2 h · **Prerrequisitos:** 07, 04/01

```text
$ (printf 'd\nd\nr\n'; sleep 1) | timeout 2 ./objetivo | head -4
pid=150218
salud=100 municion=30
salud=90 municion=30
salud=80 municion=30
$ readelf -sW objetivo | grep -E " salud| municion"
    28: 000000000000403c     4 OBJECT  GLOBAL DEFAULT   25 municion
    38: 0000000000004038     4 OBJECT  GLOBAL DEFAULT   25 salud
```

Un juego guarda su estado en memoria: salud, munición, posición. Leer y escribir esos valores es una técnica; lo que decide si es legítimo es el objetivo y el permiso. Esta página monta el laboratorio del módulo —un proceso propio con salud y munición— y fija la frontera antes de tocar nada.

## Qué vas a saber hacer

- Distinguir modding, cheating e investigación con ejemplos.
- Compilar y ejecutar el proceso objetivo del laboratorio.
- Localizar variables globales con `readelf` y `gdb`.
- Explicar por qué la dirección cambia entre ejecuciones (PIE y ASLR).
- Leer el mapa de memoria de un proceso propio.

## Paso 1 — El proceso objetivo

```bash
cd labs/gamehack
gcc -O0 -g -o objetivo objetivo.c
(printf 'd\nd\nr\n'; sleep 1) | timeout 2 ./objetivo | head -5
```

**Antes de ejecutarlo.** El programa imprime su estado cada 300 ms y acepta `d` (daño, -10 de salud), `r` (restaurar) y `m` (munición, -5). ¿Qué salud sale tras dos `d`?

**Qué deberías ver.**

```text
pid=150218
salud=100 municion=30
salud=90 municion=30
salud=90 municion=30
salud=80 municion=30
```

La primera línea es el PID; después, el estado. Tras el primer `d` la salud baja a 90 y tras el segundo a 80. La munición no cambia porque no se envió `m`. Cada línea se imprime sin búfer (`setvbuf`), de modo que se ve el estado aunque la salida esté redirigida.

Ese proceso es el objetivo del módulo: un binario propio, sin red, sin servidores y sin terceros afectados en ningún caso. Todo lo que se haga contra él es un ejercicio. Y como se compila con `-O0 -g`, los símbolos y las variables están a la vista, que es lo que se necesita para aprender antes de quitar las ayudas.

Ese bucle de lectura con `poll` es precisamente lo que permite que el proceso siga imprimiendo su estado aunque no llegue ninguna entrada: si no hay nada en la entrada estándar en 300 ms, vuelve a imprimir el estado. Sin eso, el proceso se quedaría bloqueado en `fgets` y no se vería el efecto de un cambio de memoria hasta que se enviara una tecla.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué hace el comando `d` y cuánto baja la salud?</summary>

Resta 10 a la salud.

</details>
## Paso 2 — Dónde vive el estado

```bash
readelf -sW objetivo | grep -E " salud| municion"
gdb -q -batch -ex "p &salud" -ex "p &municion" -ex "p sizeof(salud)" ./objetivo
```

**Antes de ejecutarlo.** `salud` y `municion` son variables globales. ¿En qué sección están y a qué distancia?

**Qué deberías ver.**

```text
    28: 000000000000403c     4 OBJECT  GLOBAL DEFAULT   25 municion
    38: 0000000000004038     4 OBJECT  GLOBAL DEFAULT   25 salud
$1 = (volatile int *) 0x4038 <salud>
$2 = (volatile int *) 0x403c <municion>
$3 = 4
```

Las dos están en la sección 25 (`.data`), ocupan exactamente 4 bytes cada una y están a 4 bytes de distancia: `salud` en `0x4038` y `municion` en `0x403c`. Esa cercanía es justo lo que hace que un trainer que encuentra una encuentre también la otra sumando 4.

En un juego real el estado no está en globales sino en estructuras del heap, y se accede por offsets (`[rax+0x18]`). El principio es el mismo: un valor, un tamaño y una dirección. Lo que cambia es cómo se llega a la dirección: aquí es un símbolo; en un juego es una cadena de punteros.

Ese `volatile` es muy importante: le dice al compilador que la variable puede cambiar por causas externas al propio programa en cualquier momento y que no la guarde en un registro. Sin él, con `-O2`, `salud` podría quedarse en un registro y el cambio en memoria no se vería hasta el siguiente acceso.

<details class="checkpoint">
<summary>Checkpoint: ¿En qué sección están `salud` y `municion` y cuántos bytes las separan?</summary>

En &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;.data&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;; 4 bytes.

</details>
## Paso 3 — PIE y ASLR: por qué la dirección cambia

```bash
file objetivo | cut -c1-80
readelf -h objetivo | grep Type
```

**Antes de ejecutarlo.** El binario es PIE. ¿Qué significa para las direcciones de `0x4038`?

**Qué deberías ver.**

```text
objetivo: ELF 64-bit LSB pie executable, x86-64, version 1 (SYSV), dynamically linked, interpreter /lib64/ld-linux-x86-6
  Type:                              DYN (Position-Independent Executable file)
```

`0x4038` no es una dirección absoluta: es un offset dentro del binario. En tiempo de ejecución el cargador elige una base aleatoria (ASLR) y la dirección real es `base + 0x4038`. Por eso dos ejecuciones dan bases distintas.

Ese es el motivo principal por el que un trainer no puede limitarse a escribir en `0x4038`: tiene que encontrar primero la base. Y es también el motivo por el que las direcciones de un juego cambian al reiniciar.

Ese `Type: DYN` es la marca que identifica a un binario PIE moderno en Linux y también en el Android más actualizado de hoy en día mismo también. Un binario no PIE tendría `EXEC` y cargaría siempre en la misma dirección, lo que haría trivial escribir en `0x4038`. En un sistema moderno casi todo es PIE, y por eso el primer paso de un trainer es encontrar la base. El offset `0x4038`, en cambio, es constante: se ve en `readelf` y no cambia entre ejecuciones.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué es `0x4038`: una dirección absoluta o un offset?</summary>

Un offset dentro del binario.

</details>
## Paso 4 — El mapa de memoria

```bash
(sleep 2 | ./objetivo >/dev/null 2>&1 &)
sleep 0.3
P=$(pgrep -n objetivo)
grep objetivo /proc/$P/maps | grep "rw-p"
```

**Antes de ejecutarlo.** `/proc/<pid>/maps` lista las regiones del proceso. ¿Cuál es la que contiene `.data`?

**Qué deberías ver.**

```text
55601794d000-55601794e000 rw-p 00004000 00:00 0  /workspace/.../objetivo
```

Una región `rw-p` (lectura, escritura, privada) de 4 KB que empieza en `base + 0x4000`, que es la página que contiene `.data` y `.bss`. La dirección de `salud` es esa base más `0x38`.

Esa línea es la que usa el trainer para saber dónde buscar: no recorre toda la memoria del proceso, solo la región de datos del ejecutable. En un juego real habría que recorrer también el heap y las regiones anónimas, porque el estado suele estar allí.

Ese `00004000` de la cuarta columna es el offset del fichero que se mapea en esa región concreta de memoria: la página que contiene `.data`. Y el `rw-p` dice que la región se puede leer y escribir, que es justo lo que necesita un trainer para cambiar un valor.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué permisos tiene la región que contiene `.data`?</summary>

<code>rw-p</code>: lectura, escritura y privada.

</details>
## Paso 5 — La frontera, con ejemplos

```bash
python3 -c "
casos = [('modificar tu partida single-player', 'legitimo'),
         ('analizar un juego open source', 'legitimo'),
         ('cambiar estado en una partida online', 'fraude'),
         ('distribuir un cheat', 'problema legal anadido'),
         ('investigar un anti-cheat para detectar', 'legitimo')]
for c, v in casos: print(f'{v:22} {c}')"
```

**Antes de ejecutarlo.** ¿Qué separa una técnica legítima de un fraude?

**Qué deberías ver.**

```text
legitimo               modificar tu partida single-player
legitimo               analizar un juego open source
fraude                 cambiar estado en una partida online
problema legal anadido distribuir un cheat
legitimo               investigar un anti-cheat para detectar
```

La diferencia no es la técnica en sí —leer memoria es siempre leer memoria— sino el objetivo y el permiso. Contra tu propio proceso es un ejercicio; contra el proceso de otro en una partida online es fraude. Distribuir un cheat añade un problema legal a escala.

Por eso todo el módulo es offline, single-player y sobre binarios propios o juegos open source. Y por eso cada técnica ofensiva se entrega con su defensa: el trainer de la página 03 tiene su detección en la página 04.

Esa tabla es exactamente la misma que abre el módulo y se repite en cada página: la técnica es neutral, el contexto no. Un `WriteProcessMemory` contra tu propio proceso es un ejercicio; contra el proceso de otro en una partida online es otra cosa.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué dos cosas, además de la técnica, deciden si es legítimo?</summary>

El objetivo y el permiso.

</details>
## Paso 6 — El mapa del módulo

```bash
ls labs/gamehack/
```

**Antes de ejecutarlo.** ¿Qué ficheros hay en el laboratorio?

**Qué deberías ver.**

```text
objetivo
objetivo.c
trainer
trainer.c
```

Los dos programas del módulo: `objetivo.c` (el proceso con salud y munición) y `trainer.c` (el que lee y escribe memoria). Los binarios ya compilados están en el mismo directorio para que se pueda empezar sin compilar nada. Las páginas siguientes los usan: `02` localiza el estado con `gdb` y `/proc`, `03` escribe un valor con `/proc/<pid>/mem`, `04` construye detecciones y `05` cierra con ejercicios.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué dos programas forman el laboratorio y qué hace cada uno?</summary>

<code>objetivo.c</code> (proceso con estado) y <code>trainer.c</code> (lectura y escritura de memoria).

</details>
## Lo que acabas de aprender

El estado de un juego son valores en memoria; en el laboratorio, dos globales `volatile int` en `.data` a 4 bytes de distancia. El binario es PIE, así que la dirección real es base + offset y cambia con ASLR. `/proc/<pid>/maps` da la base de la región de datos.

Y la frontera: propio, offline, single-player y con defensa. Todo lo demás queda fuera del curso, por mucho que la técnica sea la misma.

## Cómo se corrige

La compilación se corrige mirando que `objetivo` exista y que `readelf -sW` muestre los símbolos: si no aparecen, el binario se compiló sin `-g` o con `strip`. La ejecución se corrige con `timeout`: el proceso no termina solo, así que se corta a los dos segundos.

El ejercicio de `nivel` se corrige añadiendo la variable global y buscando su símbolo con `readelf`; el de las dos bases se corrige ejecutando dos veces y comparando las líneas de `/proc/<pid>/maps`. Y el de quitar `volatile` se corrige compilando con `-O2` y viendo si el símbolo desaparece o el valor deja de actualizarse.

## Ejercicios

1. Añade una variable `nivel` a `objetivo.c` y localiza su offset con `readelf`.
2. Ejecuta `objetivo` dos veces y compara la base de la región `rw-p`.
3. Cambia `volatile` por nada y mira si `-O2` elimina las variables.

## Para profundizar

- [Estado en memoria](02-estado-en-memoria.md) y [Trainer](03-trainer-lectura-escritura.md).
- [Detecciones](04-detecciones.md).
- Documentación de `/proc/<pid>/maps` y de ASLR en `proc(5)`.

## Fuentes

- Salidas capturadas con GCC 14.2.0, binutils, gdb 16.3 y Python 3.13 sobre `labs/gamehack/`.
- Contenido original del curso bajo CC BY-NC-SA 4.0.
