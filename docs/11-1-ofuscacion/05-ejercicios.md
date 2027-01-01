# Ejercicios del módulo 11.1: cinco cuentas sobre el empaquetado

**Nivel:** avanzado · **Duración:** 2 h · **Prerrequisitos:** 11.1/01 a 11.1/04

```text
$ python3 entropia.py packer | grep rodata
.rodata  off=0x2000 size=0x3e90 entropia=1.49
$ python3 -c "print(0x3e90, 15952)"
16016 15952
$ objdump -d packer | grep -c "xor.*0x5a"
1
$ objdump -d limpio | sed -n '/<es_par>:/,/ret/p' | wc -l
9
$ objdump -d ofuscado | sed -n '/<es_par>:/,/ret/p' | wc -l
44
```

Cerrar el módulo es hacer cuentas con todo lo construido a lo largo de todas las páginas anteriores del módulo de ofuscación y packers del curso de reversing libre y gratuito en castellano de hoy en día mismo, sin duda alguna de ningún tipo posible en absoluto de la vida real diaria de hoy en día mismo, sin más ni menos que añadir: la entropía de la sección que esconde el payload, su tamaño, la clave XOR en el desensamblado, las líneas de la función limpia frente a la ofuscada y el estado que sigue `gdb`. Cinco cuentas, todas con salida real.

## Qué vas a saber hacer

- Leer la entropía de una sección y compararla con la de un compresor.
- Calcular cuánto ocupa un payload dentro de una sección.
- Localizar una clave XOR en el desensamblado.
- Comparar el tamaño de una función limpia y una ofuscada.
- Seguir el estado de una función con `gdb`.

## Paso 1 — La entropía de `.rodata`

```bash
cd labs/packers
python3 entropia.py packer | grep rodata
```

**Antes de ejecutarlo.** `packer` lleva el payload cifrado con XOR en `.rodata`. ¿Qué entropía tiene esa sección?

**Qué deberías ver.**

```text
.rodata  off=0x2000 size=0x3e90 entropia=1.49
```

1,49 bits por byte: baja. Un XOR de un byte sobre un ELF con muchos ceros produce muchos `0x5a` repetidos, y eso baja la entropía. Un compresor como gzip daría 7,86 sobre el mismo contenido.

Esa cuenta es la primera lección: la entropía distingue comprimido de cifrado simple, pero no distingue «cifrado» de «no cifrado» por sí sola.

Ese `1.49` se calcula con la fórmula de Shannon sobre la frecuencia de cada byte de la sección; el script `entropia.py` hace el trabajo. Comparar con la entropía de `.text` (5,42) da la pista: la sección de datos es más «plana» que el código.

Ese valor también se puede medir sobre el fichero entero, pero la entropía global engaña: un binario con una sección de 7,9 y otra de 1,0 puede dar una media de 3. Por eso se mide por sección.

Ese cálculo se hace con la frecuencia de cada byte en la sección, no en el fichero; el script `entropia.py` lee el offset y el tamaño de `readelf -SW` y aplica la fórmula. El resultado se interpreta con la escala 0–8: cerca de 8 es aleatorio, cerca de 0 es repetitivo.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué entropía tiene `.rodata` de `packer` y por qué es baja?</summary>

1,49; el XOR sobre ceros produce &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;0x5a&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt; repetidos.

</details>
## Paso 2 — El tamaño del payload

```bash
python3 -c "print(0x3e90, 15952)"
ls -l victima packer | awk '{print $5, $9}'
```

**Antes de ejecutarlo.** `.rodata` mide `0x3e90` y el payload 15.952 bytes. ¿Cuánto sobra?

**Qué deberías ver.**

```text
16016 15952
15952 victima
32680 packer
```

`0x3e90` = 16.016 bytes; el payload 15.952; sobran 64 bytes de cabecera y alineación. `packer` pesa 32.680, el doble que `victima`, porque lleva el payload entero más su propio código.

Esa desproporción es una huella: una sección de datos que ocupa más que el código sugiere un payload embebido.

Ese cálculo de tamaño se puede hacer a mano con `readelf -SW` y `ls -l`; la diferencia de 64 bytes es la cabecera del array y la alineación a 32 bytes que pide el enlazador.

Ese `32680` de `packer` frente a `15952` de `victima` es otra cuenta útil: el empaquetado casi duplica el tamaño porque el payload se guarda entero y cifrado, sin comprimir.

Ese `readelf -SW` da el tamaño en hexadecimal (`0x3e90`), que hay que convertir a decimal para comparar con `ls -l`; el script de Python hace la conversión con `print(0x3e90)`.

<details class="checkpoint">
<summary>Checkpoint: ¿Cuántos bytes sobran entre `.rodata` y el payload?</summary>

64 bytes.

</details>
## Paso 3 — La clave XOR

```bash
objdump -d packer | grep -c "xor.*0x5a"
objdump -d packer | grep -B2 -A2 "xor.*0x5a"
```

**Antes de ejecutarlo.** La clave `0x5a` está en el stub. ¿Cuántas veces aparece?

**Qué deberías ver.**

```text
1
    110d:	83 f0 5a             	xor    $0x5a,%eax
    1110:	88 04 24             	mov    %al,(%rsp)
    1113:	e8 18 ff ff ff       	call   1030 <write@plt>
```

Una sola vez, en `0x110d`. Esa instrucción descifra cada byte del bucle. Un `grep` de la constante en el desensamblado la encuentra en segundos: es el punto débil de un XOR simple.

Ese `grep -c` cuenta coincidencias en el desensamblado; si el compilador hubiera usado la constante en otro sitio (por ejemplo, en una comparación), aparecería más de una vez y habría que distinguir cuál es la del bucle.

Ese `0x110d` es un offset dentro de la función `main`; la dirección absoluta en ejecución sería `base + 0x110d`, con la base aleatoria de ASLR.

Ese `grep -B2 -A2` muestra el contexto: el `xor` va seguido de `mov %al,(%rsp)` y de la llamada a `write`, que es el bucle de descifrado. Ver el contexto es lo que confirma que la constante es la clave y no un valor cualquiera.

<details class="checkpoint">
<summary>Checkpoint: ¿En qué dirección está la instrucción `xor $0x5a,%eax` y cuántas veces aparece?</summary>

En &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;0x110d&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;; una vez.

</details>
## Paso 4 — Líneas de la función limpia y la ofuscada

```bash
cd ../ofuscacion
objdump -d limpio | sed -n '/<es_par>:/,/ret/p' | wc -l
objdump -d ofuscado | sed -n '/<es_par>:/,/ret/p' | wc -l
```

**Antes de ejecutarlo.** `es_par` hace lo mismo en las dos versiones. ¿Cuántas líneas tiene cada una?

**Qué deberías ver.**

```text
9
44
```

9 frente a 44: el flattening, el predicado opaco y la basura multiplican por casi cinco el tamaño de una función de una línea. El resultado es el mismo (`1 0`), pero leerla cuesta mucho más.

Esa proporción es la medida de la ofuscación: no cambia la semántica, cambia el coste de lectura.

Ese `wc -l` cuenta líneas del desensamblado, no instrucciones: incluye la etiqueta de la función y las líneas en blanco. Para contar instrucciones se usa `objdump -d ... | grep -c "^ "`.

Ese `44` incluye el despachador, los cuatro bloques y el prólogo; el cuerpo real de la función es una línea, así que la proporción de ruido es aún mayor que la de líneas.

Esa proporción de casi cinco veces es la medida de la ofuscación en este ejemplo; en un protector real la proporción puede ser de decenas o cientos de veces, y el flujo se vuelve imposible de leer sin herramientas.

<details class="checkpoint">
<summary>Checkpoint: ¿Cuántas líneas tiene cada versión y cuántas veces más es la ofuscada?</summary>

9 y 44; casi cinco veces más.

</details>
## Paso 5 — El estado en `gdb`

```bash
gcc -O0 -g -o ofuscado_g ofuscado.c
gdb -q -batch -ex "b es_par" -ex "run" -ex "p x" -ex "n" -ex "n" -ex "n" \
    -ex "p estado" -ex "n" -ex "p estado" ./ofuscado_g
```

**Antes de ejecutarlo.** `es_par(7)` entra con `x=7`. ¿Qué valores toma `estado`?

**Qué deberías ver.**

```text
Breakpoint 1, es_par (x=7) at ofuscado.c:5
$1 = 7
$2 = 0
$3 = 1
```

`x=7`, `estado=0` al entrar, `estado=1` tras el primer bloque. El flujo real es 0 → 1 → 3: el caso 2 nunca se ejecuta, como se dedujo del predicado `x * 0 == 0`.

Ese seguimiento confirma que la rama muerta es muerta y que el despachador se comporta como se leyó.

Ese `p estado` después de cada `n` es la forma de reconstruir el flujo sin leer el despachador entero; con `display estado` se vería en cada parada.

Ese `estado=1` confirma que el predicado opaco se cumple; si se cambiara a `!= 0`, el estado pasaría a 2 y el resultado sería siempre 0, lo que se comprueba en el ejercicio 5.

Ese flujo 0 → 1 → 3 se puede comprobar también con `strace` o con un `printf` en cada caso; `gdb` es la forma de hacerlo sin tocar el código.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué valores toma `estado` al ejecutar `es_par(7)`?</summary>

0, 1 y 3.

</details>
## Cómo se corrige

Las cinco cuentas se corrigen con la herramienta que las produce. La entropía se contrasta con la fórmula de Shannon; el tamaño, con `readelf -SW` y `ls -l`; la clave, con `objdump -d` y `grep`; las líneas, con `wc -l` sobre el desensamblado; y el estado, con `gdb`.

Si una cuenta no cuadra, el error suele estar en la sección leída, en el offset o en el valor esperado; conviene repetir la medida con otra herramienta antes de dudar del resultado. Por eso cada paso incluye la salida literal: se compara con la propia, no con la memoria.

## Ejercicios propuestos

1. Cambia el XOR a dos bytes y mide la entropía de `.rodata`.
2. Comprime `victima` con `gzip -9` y anota tamaño y entropía.
3. Busca la clave `0x5a` en `packer` con `grep -abo` sobre el binario.
4. Compila `ofuscado.c` con `-O2` y cuenta las líneas de `es_par`.
5. Cambia el predicado a `x * 0 != 0` y mira qué estado toma `gdb`.

## Soluciones

1. La entropía sube algo, pero sigue lejos de 7,9: un XOR no comprime.
2. `gzip -9` da 2.152 bytes y entropía 7,86.
3. `grep -abo` da el offset del byte `0x5a` en el fichero; el desensamblado da la instrucción.
4. Con `-O2` el compilador elimina la basura y el predicado; la función vuelve a ser casi la limpia.
5. `estado` pasa a 2 y el resultado es siempre 0.

## Lo que acabas de aprender

El módulo 11.1 deja cinco cuentas: una entropía de 1,49, un payload de 15.952 bytes en una sección de 16.016, una clave `0x5a` en `0x110d`, una función de 9 líneas frente a 44 y un estado que va de 0 a 1 a 3. Cada una corresponde a una pieza del laboratorio: entropía, tamaño, clave, flattening y seguimiento.

Y la idea que las une: la ofuscación y el empaquetado no cambian la semántica del programa, solo cambian el coste de leerla y de entenderla. La tarea del analista es reducir ese coste con método, con paciencia y con herramientas que automaticen lo repetitivo.

## Para profundizar

- [Taxonomía y huellas](01-taxonomia-y-huellas.md), [Un packer casero](02-packer-casero.md), [Desempaquetar](03-desempaquetar.md) y [Ofuscación de código](04-ofuscacion-de-codigo.md).
- Documentación de UPX, OLLVM y entropía de Shannon.

## Fuentes

- Salidas capturadas con GCC 14.2.0, binutils, gdb 16.3 y Python 3.13 sobre `labs/packers/` y `labs/ofuscacion/`.
- Contenido original del curso bajo CC BY-NC-SA 4.0.
