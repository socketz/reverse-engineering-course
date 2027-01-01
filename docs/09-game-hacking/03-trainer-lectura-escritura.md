# Trainer: leer y escribir con `/proc/<pid>/mem`

**Nivel:** intermedio · **Duración:** 3 h · **Prerrequisitos:** 09/02, 04/05

```text
$ ./trainer
hijo: pid=154851
estado inicial: salud=100 municion=30
region=0x627db835f000-0x627db8360000
encontrado 100 en 0x627db835f038
hallados=1
escrito 999 en 0x627db835f038
estado tras parche: salud=999 municion=30
```

Un trainer hace tres cosas: lanza el proceso, encuentra el valor y lo cambia. En Linux las tres se pueden hacer sin `ptrace` ni inyección: `fork` + `exec` para ser padre, `/proc/<pid>/maps` para la región y `/proc/<pid>/mem` para leer y escribir. Esta página lee `trainer.c` completo y comprueba el efecto en la salida del proceso hijo.

## Qué vas a saber hacer

- Explicar por qué el trainer es el padre del proceso.
- Leer `/proc/<pid>/maps` desde C y quedarse con la región de datos.
- Recorrer `/proc/<pid>/mem` con `pread` y buscar un entero.
- Escribir con `pwrite` y comprobar el efecto en el hijo.
- Explicar por qué esa escritura es detectable.

## Paso 1 — `fork`, pipes y `exec`

```bash
sed -n '20,40p' trainer.c
```

**Antes de ejecutarlo.** El trainer crea dos pipes y hace `fork`. ¿Para qué sirve cada uno?

**Qué deberías ver.**

```text
int main(void) {
    int p_hijo[2], p_padre[2];
    pipe(p_hijo); pipe(p_padre);
    pid_t pid = fork();
    if (pid == 0) {
        dup2(p_hijo[0], 0); dup2(p_padre[1], 1);
        close(p_hijo[0]); close(p_hijo[1]); close(p_padre[0]); close(p_padre[1]);
        execl("./objetivo", "objetivo", NULL);
        _exit(127);
    }
    close(p_hijo[0]); close(p_padre[1]);
```

Dos pipes: `p_hijo` lleva la entrada al hijo y `p_padre` trae su salida. El hijo duplica los extremos correctos sobre `stdin`/`stdout` y hace `exec` de `objetivo`. El padre cierra los extremos que no usa y se queda con la salida del hijo para leer sus líneas.

Ese `fork` es lo que permite leer `/proc/<pid>/mem`: el padre es el trazador permitido por Yama. Sin él, el kernel devuelve `Permission denied`. Y los pipes son lo que permite leer la salida del hijo sin que se mezcle con la del trainer.

Ese patrón tan conocido —`pipe`, `fork`, `dup2`, `exec`— es el de cualquier lanzador de procesos: un `ls | grep` hace lo mismo. La diferencia es que aquí el padre no se queda esperando a que el hijo termine, sino que lo mantiene vivo para leerle la memoria.

<details class="checkpoint">
<summary>Checkpoint: ¿Cuántos pipes se crean y qué lleva cada uno?</summary>

Dos: uno lleva la entrada al hijo y otro trae su salida.

</details>
## Paso 2 — La región de datos

```bash
grep -n -A6 "maps" trainer.c | head -12
```

**Antes de ejecutarlo.** El trainer busca en `maps` una línea que contenga `objetivo` y `rw-p`. ¿Qué hace con ella?

**Qué deberías ver.**

```text
    snprintf(ruta, sizeof ruta, "/proc/%d/maps", pid);
    FILE *m = fopen(ruta, "r");
    if (!m) { perror("maps"); return 1; }
    unsigned long inicio = 0, fin = 0;
    while (fgets(linea, sizeof linea, m)) {
        if (strstr(linea, "objetivo") && strstr(linea, "rw-p")) {
            sscanf(linea, "%lx-%lx", &inicio, &fin);
            break;
        }
    }
```

Recorre el fichero línea a línea, se queda con la primera que tiene el nombre del ejecutable y permisos de escritura, y extrae inicio y fin con `sscanf`. En el laboratorio hay una sola: `0x627db835f000-0x627db8360000`.

En un juego real habría que recorrer también las regiones anónimas (el heap), porque el estado no está en el ejecutable. Aquí basta con una.

Ese `sscanf` con `%lx-%lx` lee las direcciones en hexadecimal, que es exactamente como vienen en `maps`. Si el formato cambiara (por ejemplo con un espacio), el `sscanf` fallaría y la región quedaría a cero; por eso el trainer comprueba `if (!inicio)` antes de seguir.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué dos condiciones debe cumplir una línea de `maps` para ser elegida?</summary>

Que contenga &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;objetivo&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt; y tenga permisos &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;rw-p&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;.

</details>
## Paso 3 — El barrido

```bash
grep -n -A14 "unsigned char buf" trainer.c | head -18
```

**Antes de ejecutarlo.** El trainer lee la región en bloques de 4096 bytes y busca el entero 100 alineado a 4. ¿Por qué alineado?

**Qué deberías ver.**

```text
    unsigned char buf[4096];
    int hallados = 0;
    unsigned long hallado = 0;
    for (unsigned long a = inicio; a < fin; a += sizeof buf) {
        size_t n = fin - a < sizeof buf ? fin - a : sizeof buf;
        if (pread(fd, buf, n, a) != (ssize_t)n) break;
        for (size_t i = 0; i + 4 <= n; i += 4) {
            int v;
            memcpy(&v, buf + i, 4);
            if (v == 100) {
                printf("encontrado 100 en 0x%lx\n", a + i);
                hallado = a + i;
                hallados++;
            }
        }
    }
```

`pread` lee sin mover el puntero del fichero, lo que permite leer en cualquier offset. El bucle interno avanza de 4 en 4 porque un `int` está alineado a 4 en x86-64: buscar en offsets no alineados daría falsos positivos por bytes que coinciden por casualidad.

El resultado en el laboratorio es un solo hallazgo, en `0x627db835f038`, porque la región de `objetivo` solo contiene `.data` y `.bss` y el valor 100 aparece una sola vez en toda la página.

Ese `pread` devuelve el número de bytes leídos; si no es exactamente `n`, el bucle se corta de inmediato para no procesar un bloque incompleto. Y `memcpy` sobre `buf + i` evita el problema de alineación de punteros: se copian 4 bytes a un `int` y se compara.

<details class="checkpoint">
<summary>Checkpoint: ¿Por qué se busca de 4 en 4 y no byte a byte?</summary>

Porque un &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;int&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt; está alineado a 4 y buscar en offsets no alineados da falsos positivos.

</details>
## Paso 4 — La escritura

```bash
grep -n -A6 "hallados == 1" trainer.c
```

**Antes de ejecutarlo.** Si hay exactamente un hallazgo, el trainer escribe 999 en esa dirección con `pwrite`. ¿Qué pasa después?

**Qué deberías ver.**

```text
    if (hallados == 1) {
        int nuevo = 999;
        if (pwrite(fd, &nuevo, 4, hallado) != 4) { perror("pwrite"); return 1; }
        printf("escrito 999 en 0x%lx\n", hallado);
    }
```

`pwrite` escribe 4 bytes en `hallado`. La comprobación de que devuelve 4 detecta errores de escritura (por ejemplo, si la página no es escribible). Después el trainer lee la siguiente línea del hijo y la imprime: `salud=999 municion=30`.

Ese cambio se ve directamente en la salida del hijo sin reiniciar nada: el proceso sigue ejecutándose y en la siguiente vuelta del bucle imprime el valor nuevo. Es la prueba de que la escritura ha funcionado.

Ese `pwrite` es la única operación de escritura que realiza todo el trainer a lo largo de toda su ejecución completa y entera, sin excepción alguna de ningún tipo posible en la práctica real diaria de hoy en día mismo, sin duda alguna de ningún tipo posible en absoluto jamás de los jamases. Si la región fuera de solo lectura (`r--p`), devolvería `-1` con `EACCES`; por eso el paso 2 filtra por `rw-p`.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué valor se escribe y cómo se comprueba que ha funcionado?</summary>

Se escribe 999; se comprueba leyendo la línea siguiente del hijo (&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;salud=999&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;).

</details>
## Paso 5 — Por qué esa escritura es detectable

```bash
python3 -c "
salud = 999
print('fuera de rango:', salud > 100)
print('valor original: 100; valor actual:', salud)"
```

**Antes de ejecutarlo.** El juego declara que la salud máxima es 100. ¿Qué ve un sistema de detección?

**Qué deberías ver.**

```text
fuera de rango: True
valor original: 100; valor actual: 999
```

Un valor imposible es sin duda la señal más barata de todas: si la salud nunca puede pasar de 100, un 999 delata la manipulación sin necesidad de mirar el proceso. Un anti-cheat de servidor compara el valor recibido con el rango permitido; uno de cliente puede hacer lo mismo antes de enviar.

Otras señales son el patrón de escritura (un proceso externo escribiendo en la página de datos), la existencia de un descriptor abierto a `/proc/<pid>/mem` y la incoherencia entre valores relacionados, como una salud 999 sin ninguna poción usada.

<details class="checkpoint">
<summary>Checkpoint: ¿Cuál es la señal más barata de que la salud ha sido manipulada?</summary>

Un valor fuera de rango (999 &amp;amp;amp;amp;amp;amp;amp;amp;amp;amp;gt; 100).

</details>
## Paso 6 — La defensa correspondiente

```bash
python3 -c "
def aplicar_dano(salud, dano):
    return max(0, min(100, salud - dano))
print(aplicar_dano(100, 10), aplicar_dano(999, 0))"
```

**Antes de ejecutarlo.** Si el juego limita la salud a 0..100 en cada operación, ¿qué pasa con el 999?

**Qué deberías ver.**

```text
90 100
```

Un `clamp` aplicado en cada operación deja el 999 en 100 en cuanto el juego toca el valor. Esa es la defensa mínima: no confiar en que el valor en memoria esté en rango. Y la defensa de fondo es que el servidor sea la autoridad: el cliente puede decir «tengo 999», pero el servidor decide si eso es posible.

En el laboratorio, esa defensa se puede añadir a `objetivo.c` con dos líneas y comprobar que el `999` del trainer desaparece en la siguiente vuelta.

Esa defensa no impide leer la memoria, pero hace que escribir un valor imposible no sirva de nada: el juego lo corrige en la siguiente operación. Y si el servidor es la autoridad, ni siquiera el cliente puede decidir su propia salud.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué hace un `clamp` y por qué es la defensa mínima?</summary>

Limita el valor a 0..100 en cada operación; es barato y neutraliza valores imposibles.

</details>
## Lo que acabas de aprender

Un trainer en Linux son tres piezas: `fork` para ser padre, `maps` para la región y `mem` para leer y escribir. La lectura encuentra el valor; la escritura lo cambia; la salida del hijo confirma el efecto.

Y la defensa: valores fuera de rango, coherencia entre campos y autoridad del servidor. Cada técnica ofensiva de este módulo va acompañada de su detección correspondiente.

## Cómo se corrige

El trainer se corrige comprobando cada paso: que el hijo arranca (si no, `exec` devuelve 127), que `maps` encuentra la región (si no, `inicio` es 0), que `pread` lee el número exacto de bytes y que `pwrite` devuelve 4. Cualquier fallo en esa cadena deja un mensaje claro en lugar de un resultado vacío.

El ejercicio del `clamp` se corrige añadiendo a `objetivo.c` una función que limite `salud` a 0..100 después de cada cambio y repitiendo el trainer: el 999 dura una vuelta. Y el de `municion` se corrige buscando 30 en la misma región y escribiendo en la dirección hallada.

## Ejercicios

1. Cambia el trainer para escribir 50 en vez de 999 y observa la salida del hijo.
2. Añade a `objetivo.c` un `clamp` de salud a 0..100 y repite el trainer.
3. Busca `municion` (30) en la misma región y escribe 999 en ella.

## Para profundizar

- [Estado en memoria](02-estado-en-memoria.md) y [Detecciones](04-detecciones.md).
- `proc(5)` para `/proc/<pid>/mem` y `/proc/<pid>/maps`.
- [La frontera](01-frontera-legal.md) para el encuadre legal.

## Fuentes

- Salidas capturadas con GCC 14.2.0 y Python 3.13 sobre `labs/gamehack/`.
- Contenido original del curso bajo CC BY-NC-SA 4.0.
