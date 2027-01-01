# El montón: `malloc`, chunks y lo que hay entre ellos

**Nivel:** intermedio · **Duración:** 3 h · **Prerrequisitos:** 01/01, 01/03

```text
0x1c784290: 0x0000000000000000  0x0000000000000021
0x1c7842a0: 0x0000000000000000  0x0000000000000000
```

`malloc(16)` devolvió `0x1c7842a0`, pero los 16 bytes útiles no empiezan ahí por casualidad: justo antes hay dos palabras, `prev_size` y `size`, y la segunda vale `0x21`. Ese `0x21` es el tamaño real del bloque (32 bytes) más un bit que dice que el bloque anterior está en uso. Entender esa cabecera es lo que permite entender por qué un desbordamiento en el montón acaba con el proceso muerto.

## Qué vas a saber hacer

- Explicar qué es un chunk y dónde está su cabecera.
- Leer `prev_size` y `size` en `gdb` e interpretar el bit `PREV_INUSE`.
- Describir qué hace `free` con un bloque pequeño (tcache).
- Reproducir una corrupción de tamaño y leer el mensaje de glibc.
- Explicar qué defensas añade glibc moderno (safe-linking, comprobaciones).

## El artefacto

`labs/calc/heap.c` reserva dos bloques de 16 bytes, imprime sus direcciones y el tamaño utilizable, libera uno y vuelve a reservar.

```bash
cd labs/calc
gcc -O0 -g -no-pie -fno-pie -Wall heap.c -o heap
./heap
```

Salida:

```text
a=0x144c92a0 usable=24
b=0x144c92c0 usable=24
distancia=32
tras free/malloc: c=0x144c92a0 (reutiliza a: si)
```

El fuente está en [assets/codigo/heap.c](../assets/codigo/heap.c).

## Paso 1 — Lo que devuelve `malloc`

```bash
./heap | head -3
```

**Antes de ejecutarlo.** Se piden 16 bytes. ¿Cuántos devuelve `malloc_usable_size`?

**Qué deberías ver.**

```text
a=0x144c92a0 usable=24
b=0x144c92c0 usable=24
distancia=32
```

`usable=24`, no 16: glibc redondea al múltiplo de 16 y aprovecha el espacio. La distancia entre `a` y `b` es 32, no 24: entre los datos de `a` y los de `b` hay 16 bytes de cabecera del segundo bloque.

Ese detalle es el que explica por qué un `malloc(16)` seguido de otro `malloc(16)` no da direcciones consecutivas de 16 en 16, sino separadas por 32, y por qué el espacio útil real siempre es algo mayor que lo pedido.

<details class="checkpoint">
<summary>Checkpoint: ¿Cuántos bytes hay entre el inicio de los datos de `a` y el inicio de los datos de `b`?</summary>

32 bytes: 16 de datos redondeados más 16 de cabecera del bloque siguiente.

</details>

## Paso 2 — La cabecera del chunk

```bash
gdb -q -batch ./heap -ex "b 9" -ex run -ex "p/x a" -ex "x/4gx a-16"
```

**Antes de ejecutarlo.** Si el puntero útil es `a`, ¿qué hay 16 bytes antes?

**Qué deberías ver.**

```text
$1 = 0x1c7842a0
0x1c784290: 0x0000000000000000  0x0000000000000021
0x1c7842a0: 0x0000000000000000  0x0000000000000000
```

Las dos primeras palabras son la cabecera: `prev_size` (0, porque el bloque anterior está en uso) y `size` (`0x21`). El valor `0x21` son 32 bytes de bloque más el bit 0, que es `PREV_INUSE`: indica que el bloque anterior no está libre.

El tamaño se guarda en múltiplos de 16, así que los tres bits bajos quedan libres para banderas. Por eso `0x21` y no `0x20`.

`prev_size` solo se usa cuando el bloque anterior está libre: en ese caso guarda su tamaño para poder fusionar dos bloques contiguos al liberar. Esa fusión, llamada *coalescing*, evita que el montón se fragmente en trozos diminutos y es la razón de que `free` a veces no devuelva el bloque a la tcache sino que lo una al vecino.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué valdría `size` si el bloque anterior estuviera libre?</summary>

<code>0x20</code>: sin el bit <code>PREV_INUSE</code>.

</details>

## Paso 3 — `free` y la lista de bloques libres

```bash
gdb -q -batch ./heap -ex "b 14" -ex run -ex "p/x a" -ex "x/2gx a-16" -ex "x/1gx a"
```

**Antes de ejecutarlo.** Después de `free(a)`, ¿qué se escribe en los datos del bloque?

**Qué deberías ver.**

```text
$1 = 0x1ffd2a0
0x1ffd290: 0x0000000000000000  0x0000000000000021
0x1ffd2a0: 0x0000000000001ffd
```

El primer campo de datos ahora contiene `0x1ffd`, que es exactamente `a >> 12` (`0x1ffd2a0 >> 12`). Ese es el **safe-linking** de glibc 2.32 y posteriores: el puntero al siguiente bloque libre se guarda desplazado 12 bits y xor-eado con la dirección del propio bloque, para que no se pueda leer ni falsificar directamente.

Además, `free` mete el bloque en la **tcache**, una lista por tamaño y por hilo. Cada hilo tiene su propia tcache con hasta siete bloques por tamaño, y se consulta antes que las listas globales porque no necesita cerrojos. Por eso el `malloc(16)` siguiente devuelve la misma dirección: `c == a`. El programa lo imprime:

```bash
./heap | tail -1
```

**Qué deberías ver.**

```text
tras free/malloc: c=0x144c92a0 (reutiliza a: si)
```

<details class="checkpoint">
<summary>Checkpoint: ¿Por qué `free` no devuelve la memoria al sistema operativo?</summary>

Porque el bloque queda en la tcache del proceso, disponible para la siguiente reserva; devolverlo al kernel costaría una llamada al sistema.

</details>

## Paso 4 — Corromper el tamaño del siguiente bloque

```bash
gcc -O0 -g -no-pie -fno-pie -Wall heap_overflow.c -o heap_overflow
./heap_overflow
```

**Antes de ejecutarlo.** `memset(a,'A',40)` escribe 24 bytes más allá del bloque de 16. ¿Qué se pisa?

**Qué deberías ver.**

```text
a=0x1c7842a0 b=0x1c7842c0
b sigue en 0x1c7842c0
double free or corruption (out)
Aborted (core dumped)
```

Los 24 bytes de más alcanzan la cabecera del bloque `b` y su contenido. Al hacer `free(a)` y `free(b)`, glibc comprueba la coherencia de los tamaños y aborta con `double free or corruption (out)`. El mensaje es genérico; el fallo real es que el `size` del siguiente bloque ya no es el que era.

Ese es el patrón de la explotación de montón: no se controla el flujo con un `ret`, sino que se manipulan cabeceras para que un `free` o un `malloc` escriban en una dirección elegida.

<details class="checkpoint">
<summary>Checkpoint: ¿Por qué el programa imprime la dirección de `b` antes de morir?</summary>

Porque la impresión ocurre antes de los &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;free&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;, que es cuando glibc detecta la incoherencia.

</details>

## Paso 5 — Las comprobaciones de glibc

```bash
ldd --version | head -1
```

**Antes de ejecutarlo.** ¿Qué versión de glibc usa el sistema?

**Qué deberías ver.**

```text
ldd (Debian GLIBC 2.41-12+deb13u4) 2.41
```

En glibc 2.41 hay varias comprobaciones que abortan antes de que el daño se use:

- `size` del bloque siguiente coherente con el solicitado.
- `prev_size` coherente cuando el bloque anterior está libre.
- En tcache, una **clave** (`key`) que detecta el doble `free`.
- Punteros de la lista **mangled** con safe-linking.

Se pueden ver los mensajes típicos: `free(): invalid next size (fast)`, `malloc(): corrupted top size`, `double free or corruption`. Cada uno señala una comprobación distinta, y saber cuál salta ahorra horas.

El primero aparece cuando el `size` del bloque siguiente no cuadra con el solicitado; el segundo, cuando la cabecera del bloque superior del montón está corrupta; el tercero, cuando el bloque ya estaba libre o su tamaño no encaja. En un análisis real, el mensaje es la primera pista de qué primitiva se intentó.

> **Aviso — el mensaje no dice dónde está el fallo.** `double free or corruption (out)` puede venir de un desbordamiento en el bloque anterior, de un `free` repetido o de un puntero liberado dos veces. Se localiza con `MALLOC_CHECK_=3` y ejecutando bajo `gdb` con un breakpoint en `malloc_printerr`.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué comprobación detecta un `free` del mismo puntero dos veces?</summary>

La comprobación de la clave (&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;key&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;) del tcache, que se escribe al liberar y se limpia al reutilizar.

</details>

## Paso 6 — Comprobarlo con `MALLOC_CHECK_`

```bash
MALLOC_CHECK_=3 ./heap_overflow
```

**Antes de ejecutarlo.** ¿Cambia el mensaje si se activa la comprobación adicional de glibc?

**Qué deberías ver.**

```text
double free or corruption (out)
Aborted (core dumped)
```

El mensaje es el mismo porque glibc 2.41 ya hace esas comprobaciones por defecto; `MALLOC_CHECK_` añade detección de escrituras pequeñas fuera de rango en versiones antiguas y cambia el comportamiento a abortar en vez de continuar. En un sistema con glibc anterior a 2.34, activarlo puede ser la diferencia entre un fallo silencioso y un abort con mensaje.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué hace `MALLOC_CHECK_=3` que no haga ya glibc 2.41 por defecto?</summary>

Detecta la corrupción del montón al liberar y aborta con un mensaje; en glibc 2.41 ese comportamiento ya es el de por defecto, así que no añade nada nuevo.

</details>

## Por qué importa en reversing

El montón aparece en tres sitios del curso. En el análisis de malware, porque los *stagers* reservan memoria ejecutable con `mmap` y copian ahí el payload. En anti-cheat, porque los objetos del juego viven en el montón y un *hook* suele buscar estructuras por sus campos. Y en explotación, porque un fallo de montón es la mitad de los CVE modernos.

La diferencia con la pila es que el montón no tiene una dirección de retorno que sobrescribir. Hay que construir la primitiva: un *overflow* que cambie un tamaño, un *use-after-free* que devuelva un bloque ya liberado, o una escritura arbitraria a través de una lista de bloques libres.

Por eso el curso insiste en leer la cabecera: sin ver `0x21` y entender qué significa, un volcado de montón es ruido.

También conviene saber qué **no** es el montón en este curso. No se enseña a escribir exploits de montón completos —eso es material de la pista P2— sino a leer un volcado, reconocer una cabecera y entender por qué un fallo de montón es más difícil de convertir en control de flujo que uno de pila. Esa diferencia es la que hace que los CVE de montón se exploten con técnicas específicas y no con un `ret` sobrescrito.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué dos cosas puede hacer un atacante con un *use-after-free* que no puede hacer con un desbordamiento de pila?</summary>

Leer y escribir memoria ya liberada, y a través de ella obtener una escritura arbitraria; la pila solo ofrece sobrescribir la dirección de retorno.

</details>

## Lo que acabas de aprender

`malloc` devuelve un puntero a datos, pero los datos van precedidos de una cabecera con `prev_size` y `size`, donde los bits bajos llevan banderas. `free` no devuelve la memoria al sistema: la apila en listas (tcache) y escribe punteros ofuscados en el primer campo. Un desbordamiento que pise esa cabecera hace que glibc aborte en la siguiente operación, y el mensaje que imprime identifica qué comprobación ha fallado.

Con eso, un volcado de montón deja de ser ruido y se convierte en una estructura legible: cabecera, tamaño, banderas y punteros ofuscados. Y con eso se puede leer un fallo de montón sin ejecutarlo.

## Ejercicios

1. Reserva 100 bytes y comprueba el `size` de la cabecera: ¿es `0x71` o `0x81`?
2. Libera dos bloques del mismo tamaño y observa el orden en que se reutilizan.
3. Ejecuta `heap_overflow` con `MALLOC_CHECK_=3` y compara el mensaje.

## Para profundizar

- `man 3 malloc`, `man 3 free`, `man 3 mallopt`.
- Documentación de glibc sobre `malloc` y tcache.
- Taller T0 para el equivalente en pila; módulo 12 para el montón del kernel.

## Fuentes

- glibc, `malloc/malloc.c` (comentarios sobre chunks y tcache).
- Salidas capturadas con GCC 14.2.0, glibc 2.41 y GDB 16.3 sobre `labs/calc/heap.c` y `heap_overflow.c`.
