# Ofuscación de código: flattening, predicados opacos y código basura

**Nivel:** avanzado · **Duración:** 4 h · **Prerrequisitos:** 11.1/01, 02/05, 06/05

```text
$ ./limpio
1 0
$ ./ofuscado
1 0
$ objdump -d limpio | sed -n '/<es_par>:/,/ret/p' | wc -l
9
$ objdump -d ofuscado | sed -n '/<es_par>:/,/ret/p' | wc -l
44
$ gdb -q -batch -ex "b es_par" -ex run -ex "p x" -ex n -ex n -ex n -ex "p estado" ./ofuscado_g
Breakpoint 1, es_par (x=7) at ofuscado.c:5
$1 = 7
$2 = 0
```

La ofuscación no cambia lo que hace un programa: cambia lo que cuesta leerlo, entenderlo, mantenerlo y depurarlo con calma y sin prisa alguna, paso a paso y con método propio y firme. Esta página toma una función de una línea (`return (x & 1) == 0;`) y la reescribe con un estado que controla un `switch`, un predicado que siempre es cierto y variables que no sirven para nada. El resultado hace lo mismo y ocupa cinco veces más.

## Qué vas a saber hacer

- Explicar qué es flattening y cómo se reconoce.
- Reconocer un predicado opaco.
- Identificar código basura por sus efectos.
- Seguir una función ofuscada con `gdb`.
- Simplificar una función ofuscada a mano.

## Paso 1 — La versión limpia

```bash
cd labs/ofuscacion
gcc -O0 -o limpio limpio.c
./limpio
objdump -d limpio | sed -n '/<es_par>:/,/ret/p'
```

**Antes de ejecutarlo.** `es_par` devuelve `(x & 1) == 0`. ¿Cuántas instrucciones tiene?

**Qué deberías ver.**

```text
1 0
0000000000001139 <es_par>:
    1139:	55                   	push   %rbp
    113a:	48 89 e5             	mov    %rsp,%rbp
    113d:	89 7d fc             	mov    %edi,-0x4(%rbp)
    1140:	8b 45 fc             	mov    -0x4(%rbp),%eax
    1143:	83 e0 01             	and    $0x1,%eax
    1146:	83 f0 01             	xor    $0x1,%eax
    1149:	5d                   	pop    %rbp
    114a:	c3                   	ret
```

Nueve líneas, de las cuales tres son prólogo y epílogo. El cuerpo es `mov`, `and $0x1`, `xor $0x1`: el `and` deja el bit menos significativo y el `xor` lo invierte, que es exactamente `(x & 1) == 0`.

Esa es la función que se va a ofuscar. Se compila con `-O0` para que el compilador no la optimice y se vea el código tal cual.

Ese `xor $0x1` es la forma que tiene GCC de escribir `== 0` cuando el valor es 0 o 1: invierte el bit. Con `-O2` la función sería aún más corta, pero se compila con `-O0` para que la ofuscación se vea.

<details class="checkpoint">
<summary>Checkpoint: ¿Cuántas instrucciones tiene `es_par` en la versión limpia y qué hace el cuerpo?</summary>

Nueve; &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;and $0x1&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt; y &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;xor $0x1&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;.

</details>
## Paso 2 — La versión ofuscada

```bash
gcc -O0 -o ofuscado ofuscado.c
./ofuscado
objdump -d ofuscado | sed -n '/<es_par>:/,/ret/p' | wc -l
```

**Antes de ejecutarlo.** `ofuscado.c` hace lo mismo con un `switch` sobre `estado`. ¿Cuántas instrucciones tiene?

**Qué deberías ver.**

```text
1 0
44
```

Mismo resultado (`1 0`), 44 líneas frente a 9. La función ahora tiene un bucle `for (;;)` con un `switch (estado)` de cuatro casos: 0 inicializa, 1 calcula, 2 es una rama muerta, 3 devuelve.

Eso es **flattening**: el flujo lineal se convierte en una máquina de estados donde cada bloque es un caso y el estado decide a dónde ir. El código hace lo mismo, pero ya no se lee de arriba abajo.

Ese `for (;;)` con `switch` es la versión mínima de un dispatcher: en protectores reales hay decenas de estados, el siguiente estado se calcula con una función y el despachador usa una tabla de saltos.

Ese `44` se mide con `wc -l` sobre el desensamblado de la función; el número exacto depende del compilador, pero la proporción (cinco veces más) es la que importa.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué es flattening y cuántas líneas añade en este ejemplo?</summary>

Convertir el flujo lineal en una máquina de estados; añade 35 líneas.

</details>
## Paso 3 — El despachador

```bash
objdump -d ofuscado | sed -n '/<es_par>:/,/^$/p' | head -18
```

**Antes de ejecutarlo.** El `switch` se compila como una serie de comparaciones con `estado`. ¿Qué valores compara?

**Qué deberías ver.**

```text
0000000000001139 <es_par>:
    1139:	55                   	push   %rbp
    113a:	48 89 e5             	mov    %rsp,%rbp
    113d:	89 7d ec             	mov    %edi,-0x14(%rbp)
    1140:	c7 45 fc 00 00 00 00 	movl   $0x0,-0x4(%rbp)
    1147:	c7 45 f8 00 00 00 00 	movl   $0x0,-0x8(%rbp)
    114e:	83 7d fc 03          	cmpl   $0x3,-0x4(%rbp)
    1152:	74 6e                	je     11c2 <es_par+0x89>
    1154:	83 7d fc 03          	cmpl   $0x3,-0x4(%rbp)
    1158:	7f f4                	jg     114e <es_par+0x15>
    115a:	83 7d fc 02          	cmpl   $0x2,-0x4(%rbp)
    115e:	74 52                	je     11b2 <es_par+0x79>
```

`-0x4(%rbp)` es `estado`, inicializado a 0 en `1140`. El despachador compara con 3, con 2, con 0 y con 1, y salta al bloque correspondiente. Es un `switch` compilado sin tabla de saltos, con comparaciones encadenadas.

Ese patrón —una variable local que se compara con varios valores y decide el salto— es la huella del flattening. Un analista lo reconoce en cuanto ve el `cmpl` repetido sobre el mismo offset.

Ese `cmpl $0x3,-0x4(%rbp)` repetido es la firma del despachador; un `grep` de `cmpl` sobre el mismo offset lo encuentra en un binario ofuscado.

<details class="checkpoint">
<summary>Checkpoint: ¿Dónde está `estado` y qué instrucción lo inicializa?</summary>

En &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;-0x4(%rbp)&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;; la instrucción &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;movl $0x0,-0x4(%rbp)&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;.

</details>
## Paso 4 — El predicado opaco y la basura

```bash
grep -n "x \* 0\|basura" ofuscado.c
objdump -d ofuscado | grep -c "basura\|0x55"
```

**Antes de ejecutarlo.** `if (x * 0 == 0)` siempre es cierto. ¿Para qué está?

**Qué deberías ver.**

```text
            basura = x * 3 + 7;
            if (x * 0 == 0) estado = 1; else estado = 2;
            basura = basura ^ 0x55;
```

`x * 0 == 0` es un **predicado opaco**: una condición que el analista puede demostrar siempre cierta, pero que el compilador no elimina porque no hace optimizaciones (`-O0`). La rama `else` (estado 2) nunca se ejecuta: es código muerto que hay que reconocer y descartar.

`basura` es una variable `volatile` que se escribe y se lee sin que su valor afecte al resultado. Es **código basura**: instrucciones que no cambian la salida pero ocupan espacio y distraen.

Los dos juntos son la ofuscación clásica: el predicado oculto una rama inalcanzable y la basura ensucia el flujo.

Ese `volatile` obliga al compilador a generar las escrituras aunque no se usen; sin él, con `-O2`, la basura desaparecería. Esa es la razón por la que la ofuscación se compila sin optimizaciones o con un compilador que respete el `volatile`.

Ese `grep` de `basura` en el fuente es la forma de localizar la basura; en el binario se ve como escrituras a una dirección global (`basura` es global) que nadie lee para decidir nada.

<details class="checkpoint">
<summary>Checkpoint: ¿Por qué `x * 0 == 0` es un predicado opaco y qué rama es código muerto?</summary>

Porque &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;x * 0&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt; siempre es 0; la rama &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;else&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt; (estado 2) es muerta.

</details>
## Paso 5 — Seguir la función con `gdb`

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

`x=7`, `estado=0` al entrar, `estado=1` tras el primer bloque. El flujo real es 0 → 1 → 3: el caso 2 nunca se ejecuta, como se dedujo del predicado.

Ese seguimiento con `gdb` es la forma de confirmar que una rama es muerta: si nunca se toma, no existe en la práctica. Y es también la forma de reconstruir el flujo cuando el despachador es demasiado enrevesado para leerlo de un vistazo.

Ese `p estado` tras cada `n` es la forma de reconstruir el flujo sin leer el despachador entero: se avanza instrucción a instrucción y se anota el estado.

Ese `estado=1` tras el primer bloque confirma que el predicado `x * 0 == 0` se cumple; si se cambiara a `!= 0`, el estado pasaría a 2 y el resultado sería siempre 0.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué valores toma `estado` al ejecutar `es_par(7)`?</summary>

0, 1 y 3; el 2 nunca.

</details>
## Paso 6 — Simplificar

```bash
python3 -c "
print('estado 0 -> 1 (predicado siempre cierto)')
print('estado 1 -> r = (x & 1) == 0')
print('estado 2 -> nunca')
print('estado 3 -> return r')
print('resultado: return (x & 1) == 0;')"
```

**Antes de ejecutarlo.** ¿Cómo se reduce la función ofuscada a la limpia?

**Qué deberías ver.**

```text
estado 0 -> 1 (predicado siempre cierto)
estado 1 -> r = (x & 1) == 0
estado 2 -> nunca
estado 3 -> return r
resultado: return (x & 1) == 0;
```

La simplificación es un trabajo de lectura: se demuestra que el predicado es siempre cierto, se elimina la rama muerta, se ignora la basura y se encadenan los bloques en orden. El resultado es la función original.

Ese trabajo se puede automatizar (desofuscadores, simplificadores de expresiones), pero el criterio es humano: saber qué es un predicado opaco y qué es basura. Y en un protector real (VMProtect, Themida) la máquina de estados es mucho más compleja y el flujo se virtualiza; ahí la simplificación a mano no basta.

Ese trabajo de simplificación se puede comprobar comparando las dos versiones con varios valores de entrada, como se hace en el ejercicio de corrección.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué tres pasos convierten la función ofuscada en la limpia?</summary>

Demostrar el predicado, eliminar la rama muerta, ignorar la basura y encadenar bloques.

</details>
## Lo que acabas de aprender

La ofuscación de código no cambia la semántica: la hace difícil de leer. El flattening convierte el flujo en una máquina de estados; el predicado opaco oculta ramas muertas; la basura ocupa espacio sin efecto. `gdb` confirma qué ramas se ejecutan y cuáles no.

Simplificar es demostrar el predicado, descartar lo muerto y encadenar los bloques en orden. En protectores reales, ese trabajo se vuelve mucho más costoso.

## Cómo se corrige

La función se corrige comprobando que la versión simplificada da el mismo resultado que la ofuscada para varios valores: 0, 1, 4, 7 y un negativo. Si coinciden, la simplificación es correcta.

El predicado se corrige demostrando la condición, no suponiéndola: `x * 0` es siempre 0 para cualquier `int`, sin desbordamiento. Y la rama muerta se corrige confirmando con `gdb` que nunca se ejecuta.

## Ejercicios

1. Cambia el predicado a `x * 0 != 0` y comprueba con `gdb` qué rama se ejecuta.
2. Añade un segundo predicado opaco y cuenta las líneas de `es_par`.
3. Compila `ofuscado.c` con `-O2` y mira si el compilador elimina la basura y el predicado.

## Para profundizar

- [Taxonomía y huellas](01-taxonomia-y-huellas.md) y [Un packer casero](02-packer-casero.md).
- [Desempaquetar](03-desempaquetar.md).
- Documentación de OLLVM y de técnicas de flattening.

## Fuentes

- Salidas capturadas con GCC 14.2.0, binutils y gdb 16.3 sobre `labs/ofuscacion/`.
- Contenido original del curso bajo CC BY-NC-SA 4.0.
