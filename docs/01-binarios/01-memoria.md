# El mapa de memoria de un proceso

**Nivel:** básico · **Duración:** 3 h · **Prerrequisitos:** 01/07

```text
00400000-00401000 r--p  /ruta/maps
00401000-00402000 r-xp  /ruta/maps
00402000-00403000 r--p  /ruta/maps
00404000-00405000 rw-p  /ruta/maps
2b090000-2b0b1000 rw-p  [heap]
7ffc19ae5000-7ffc19b06000 rw-p  [stack]
```

Cinco regiones del mismo programa. La primera solo se lee; la segunda se ejecuta; la cuarta se escribe. Entre ellas hay huecos de una página, y cada una tiene permisos distintos. Entender ese mapa es lo que permite responder a «¿dónde está esta variable?» sin adivinar.

## Qué vas a saber hacer

- Localizar código, datos, montón y pila en el espacio de direcciones.
- Leer `/proc/<pid>/maps` e interpretar sus columnas.
- Relacionar las secciones del ELF con las regiones mapeadas.
- Explicar qué cambia con ASLR y qué no.
- Justificar por qué la pila y el montón crecen en sentidos opuestos.

## El artefacto

`labs/calc/maps.c` imprime las direcciones de una función, tres variables globales, una reserva de montón y una local, y después vuelca su propio mapa de memoria.

```bash
cd labs/calc
gcc -O0 -g -no-pie -fno-pie -Wall maps.c -o maps
./maps | head -6
```

Salida:

```text
main      0x401196
global    0x404050
bss       0x404064
estatica  0x404054
heap      0x2b0902a0
pila      0x7ffc19b0e72c
```

El fuente está en [assets/codigo/maps.c](../assets/codigo/maps.c).

## Paso 1 — Cada cosa en su sitio

```bash
./maps | sed -n '1,6p'
```

**Antes de ejecutarlo.** ¿Esperas que el código y los datos estén cerca? ¿Y la pila?

**Qué deberías ver.**

```text
main      0x401196
global    0x404050
bss       0x404064
estatica  0x404054
heap      0x2b0902a0
pila      0x7ffc19b0e72c
```

El código (`0x401196`) y las globales (`0x4040xx`) están a 16 KB de distancia. El montón vive en `0x2b09...` y la pila en `0x7ffc...`: dos zonas totalmente distintas del espacio de direcciones.

Ese reparto no es casual. El binario se carga en direcciones bajas, el montón crece justo después y la pila se coloca cerca del final del espacio de usuario. En medio queda un hueco enorme que ninguno de los dos necesita reservar.

<details class="checkpoint">
<summary>Checkpoint: ¿Por qué el montón no está pegado a las variables globales?</summary>

Porque entre ambos queda espacio para que crezcan; pegarlos desperdiciaría el hueco central.

</details>

## Paso 2 — El mapa completo

```bash
./maps | sed -n '7,12p'
```

**Antes de ejecutarlo.** Cada línea del mapa tiene dirección inicial, final, permisos y nombre. ¿Qué crees que indica la cuarta columna?

**Qué deberías ver.**

```text
00400000-00401000 r--p 00000000 ... /workspace/.../maps
00401000-00402000 r-xp 00001000 ... /workspace/.../maps
00402000-00403000 r--p 00002000 ... /workspace/.../maps
00403000-00404000 r--p 00002000 ... /workspace/.../maps
00404000-00405000 rw-p 00003000 ... /workspace/.../maps
2b090000-2b0b1000 rw-p 00000000 00:00 0  [heap]
```

La cuarta columna es el **desplazamiento dentro del fichero**: `0x1000` significa que esa región empieza en el byte 4096 del ejecutable. Las regiones sin fichero (montón, pila) muestran `00000000` y un dispositivo `00:00`.

Los permisos son cuatro caracteres: lectura, escritura, ejecución y «privada/compartida». `r-xp` es código; `rw-p` son datos; `r--p` son datos de solo lectura.

El tamaño de cada región es siempre múltiplo de **página**, 4096 bytes en x86-64. Por eso las direcciones del mapa terminan en `000`: el cargador trabaja con páginas, no con bytes, y las secciones se agrupan hasta llenar páginas completas. Un `.text` de 422 bytes ocupa una página entera de 4 KB.

Además de las regiones del ejecutable aparecen otras que no vienen de ningún fichero. La más interesante es `[vdso]`, una página de código que el kernel mapea en cada proceso para acelerar llamadas como `gettimeofday`: evita el cambio a modo kernel. También puede aparecer `[vvar]`, con datos que el kernel actualiza sin syscall.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué significa la `p` final y en qué caso aparecería una `s`?</summary>

La &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;p&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt; indica mapeo privado (copy-on-write); la &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;s&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt; aparecería en regiones compartidas, como una biblioteca mapeada con &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;MAP_SHARED&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;.

</details>

## Paso 3 — Permisos: por qué el código no se escribe

```bash
./maps | grep -E "r-xp|rw-p" | head -5
```

**Antes de ejecutarlo.** Si el código fuera escribible, ¿qué podría hacer un atacante con un fallo de corrupción?

**Qué deberías ver.**

```text
00401000-00402000 r-xp  ... /workspace/.../maps
00404000-00405000 rw-p  ... /workspace/.../maps
2b090000-2b0b1000 rw-p  ... [heap]
7ffc19ae5000-7ffc19b06000 rw-p  ... [stack]
```

El código está en `r-xp`: se puede leer y ejecutar, no escribir. Los datos, el montón y la pila están en `rw-p`: se leen y escriben, no se ejecutan. Esa separación es la política **W^X** y por eso un desbordamiento de pila no ejecuta el buffer directamente, sino que necesita ROP.

La región `r--p` de `0x402000` contiene `.rodata` y `.eh_frame`; la de `0x403000` es la tabla de reubicaciones enlazada como solo lectura.

Hay una consecuencia práctica que conviene tener presente: los permisos se aplican por página, no por variable. Dos variables en la misma página comparten permisos aunque una sea constante. Y si una página es `r-xp`, cualquier intento de escritura en ella produce `SIGSEGV`, aunque la dirección sea válida y esté mapeada.

Eso explica por qué un parcheo en caliente requiere cambiar primero los permisos con `mprotect`, y por qué los anti-cheats comprueban las regiones: una página de código que pasa a `rwxp` es una señal de que alguien está modificando el binario en memoria.

<details class="checkpoint">
<summary>Checkpoint: ¿En qué región vive una cadena literal y por qué no se puede modificar?</summary>

En &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;.rodata&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;, que se mapea &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;r--p&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;: la página no tiene permiso de escritura, así que el contenido literal es inmutable.

</details>

## Paso 4 — Secciones del ELF dentro del mapa

```bash
readelf -SW ./maps | grep -E "\.text|\.rodata|\.data|\.bss"
```

**Antes de ejecutarlo.** El listado dará direcciones como `0x401060`. ¿En qué región del mapa caen?

**Qué deberías ver.**

```text
  [13] .text    PROGBITS 0000000000401060 ... AX
  [15] .rodata  PROGBITS 0000000000402000 ...  A
  [24] .data    PROGBITS 0000000000404018 ... WA
  [25] .bss     NOBITS   0000000000404040 ... WA
```

`.text` cae en `0x401000-0x402000` (la región `r-xp`); `.rodata` en `0x402000-0x403000` (`r--p`); `.data` y `.bss` en `0x404000-0x405000` (`rw-p`). Las direcciones de `global` (`0x404050`) y `bss` (`0x404064`) están en esa última, como debe ser.

Ahí se ve la correspondencia: las secciones son la vista del enlazador; las regiones, la del cargador. Una región puede contener varias secciones si comparten permisos.

<details class="checkpoint">
<summary>Checkpoint: ¿En qué región del mapa buscarías una cadena literal del programa, y con qué permisos aparece?</summary>

En la región &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;r--p&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt; que contiene &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;.rodata&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;, normalmente la segunda o tercera del ejecutable.

</details>

## Paso 5 — ASLR: qué cambia y qué no

```bash
./maps | sed -n '1p;5,6p'
./maps | sed -n '1p;5,6p'
```

**Antes de ejecutarlo.** El binario se compiló con `-no-pie`. ¿Cambiarán las direcciones entre ejecuciones?

**Qué deberías ver.**

```text
main      0x401196
heap      0x2b0902a0
pila      0x7ffc19b0e72c
main      0x401196
heap      0x362c62a0
pila      0x7ffc67bb546c
```

`main` no se mueve porque el ejecutable no es PIE: sus direcciones están fijadas. El montón y la pila sí cambian: el kernel elige su posición en cada ejecución. Eso es **ASLR** parcial.

Si el binario se compila como PIE, también se mueve el código:

```bash
gcc -O0 -g -Wall maps.c -o maps_pie
./maps_pie | head -1
./maps_pie | head -1
```

**Qué deberías ver.**

```text
main      0x5cd6ad3e51a9
main      0x65246da5e1a9
```

Dos direcciones distintas para la misma función. Ese es el motivo de que un exploit con direcciones fijas necesite un *leak* previo.

ASLR no es todo o nada. El kernel aleatoriza la base del ejecutable (si es PIE), la del montón, la de las bibliotecas y la de la pila, pero no la de un ejecutable `-no-pie`, que se carga siempre en `0x400000`. Por eso los binarios antiguos son más fáciles de explotar y por eso los modernos se compilan con PIE por defecto.

Se puede desactivar por proceso con `setarch -R ./programa`, que es lo que hace un depurador al arrancar. Eso explica que un exploit funcione dentro de `gdb` y falle fuera: dentro, las direcciones son estables.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué componente del sistema decide la base aleatoria de un PIE?</summary>

El cargador dinámico (&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;ld.so&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;) junto con el kernel, que elige la base al mapear el ejecutable.

</details>

## Paso 6 — Dos pilas que crecen en sentidos opuestos

**Antes de ejecutarlo.** La pila está en `0x7ffc...`, el montón en `0x2b09...`. ¿Hacia dónde crece cada uno?

La pila crece hacia direcciones **menores** (un `push` resta 8 a `rsp`); el montón, hacia direcciones **mayores**. Se puede comprobar con dos reservas consecutivas y con la dirección de dos locales en funciones anidadas:

```bash
cat > /tmp/pila.c <<'EOF'
#include <stdio.h>
#include <stdlib.h>
int main(void) {
    int a = 1;
    int *h1 = malloc(16), *h2 = malloc(16);
    printf("local   %p\nmalloc1 %p\nmalloc2 %p\n", (void*)&a, (void*)h1, (void*)h2);
    return 0;
}
EOF
gcc -O0 -no-pie -fno-pie /tmp/pila.c -o /tmp/pila && /tmp/pila
```

**Qué deberías ver.**

```text
local   0x7fffecca3f2c
malloc1 0x3d2d82a0
malloc2 0x3d2d82c0
```

`malloc2` está 32 bytes por encima de `malloc1`: 16 de datos más la cabecera del bloque. El montón avanza hacia arriba. La local está en la zona alta: la pila empieza arriba y baja. Ese crecimiento opuesto permite que ambos usen el hueco central y explica por qué una recursión infinita y una fuga de memoria acaban chocando con el mismo espacio.

<details class="checkpoint">
<summary>Checkpoint: Si una función recursiva sin condición base agota la pila, ¿qué dirección alcanza antes de fallar, y por qué el proceso muere antes de tocar el montón?</summary>

Baja hasta la página de guarda que hay bajo la pila y provoca &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;SIGSEGV&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;; el montón está lejos, en direcciones bajas, así que no llega a tocarlo.

</details>

## Lo que acabas de aprender

Un proceso no ve memoria plana: ve regiones con permisos, cada una con un propósito. El código se ejecuta pero no se escribe; los datos se escriben pero no se ejecutan; el montón y la pila crecen en sentidos opuestos y cambian de sitio con ASLR.

Leer `/proc/<pid>/maps` convierte esa teoría en algo comprobable, y explica por qué un exploit necesita ROP en lugar de saltar a la pila. También es el primer sitio donde mirar cuando un programa muere con `SIGSEGV`: si la dirección del fallo no está en ninguna región, el puntero estaba corrupto; si está en una región sin permiso, el problema es de permisos.

## Ejercicios

1. Añade una variable `static` y comprueba en qué región cae.
2. Compila `maps.c` con `-Wl,-z,relro,-z,now` y localiza la región `GNU_RELRO` en el mapa.
3. Reserva 100 MB con `malloc` y observa cómo cambia el tamaño del montón en `maps`.

## Para profundizar

- `man 5 proc` (formato de `maps`), `man 2 mmap`.
- [PLT, GOT e IAT](05-elf.md) para las regiones de enlace dinámico.
- [De fuente a ejecutable](07-compilacion.md) para el paso previo.

## Fuentes

- `proc(5)`, sección `/proc/[pid]/maps`.
- System V ABI, AMD64 Supplement, §3.4 y §5.
- Salidas capturadas con GCC 14.2.0 sobre `labs/calc/maps.c`.
