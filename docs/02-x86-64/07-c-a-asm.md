# De C a ensamblador: `if`, bucles, `struct` y punteros

**Nivel:** intermedio · **Duración:** 4 h · **Prerrequisitos:** 02/03 y 02/06

```text
  4011ab: 8b 10         mov    edx,DWORD PTR [rax]
  4011ad: 48 8b 45 f8   mov    rax,QWORD PTR [rbp-0x8]
  4011b1: 8b 40 04      mov    eax,DWORD PTR [rax+0x4]
  4011b4: 01 d0         add    eax,edx
```

Dos accesos a memoria separados por 4 bytes: `p->x` y `p->y`. El compilador no sabe que existe una `struct Punto`; sabe que hay dos enteros en `[rax]` y `[rax+4]`. Este walkthrough traduce seis construcciones de C a su forma ensamblada, una por paso, y muestra qué queda de ellas con `-O2`.

## Qué vas a saber hacer

- Reconstruir un `if` con `&&` a partir de dos comparaciones.
- Reconocer un bucle sobre un array por su `lea` con escala.
- Calcular los desplazamientos de una `struct` a partir de su declaración.
- Identificar una llamada indirecta a través de un puntero a función.
- Explicar qué optimizaciones eliminan ramas y prólogos.

## El artefacto

`labs/calc/patterns.c` reúne las construcciones: `max3` (dos condiciones), `suma_array` (bucle con índice), `suma_punto` (struct), `aplica` (puntero a función).

```bash
cd labs/calc
gcc -O0 -g -no-pie -fno-pie -Wall patterns.c -o patterns
./patterns
```

Salida:

```text
5 10 7 5
```

## Paso 1 — Un `if` con dos condiciones

```bash
objdump -d -M intel ./patterns | sed -n '/<max3>:/,/^$/p' | head -20
```

**Antes de ejecutarlo.** `if (a >= b && a >= c)`: ¿cuántas comparaciones esperas antes del primer `return`?

**Qué deberías ver.**

```text
0000000000401126 <max3>:
  401126: 55                  push   rbp
  401127: 48 89 e5            mov    rbp,rsp
  40112a: 89 7d fc            mov    DWORD PTR [rbp-0x4],edi
  40112d: 89 75 f8            mov    DWORD PTR [rbp-0x8],esi
  401130: 89 55 f4            mov    DWORD PTR [rbp-0xc],edx
  401133: 8b 45 fc            mov    eax,DWORD PTR [rbp-0x4]
  401136: 3b 45 f8            cmp    eax,DWORD PTR [rbp-0x8]
  401139: 7c 0d               jl     401148 <max3+0x22>
  40113b: 8b 45 fc            mov    eax,DWORD PTR [rbp-0x4]
  40113e: 3b 45 f4            cmp    eax,DWORD PTR [rbp-0xc]
  401141: 7c 05               jl     401148 <max3+0x22>
```

Dos `cmp` y dos `jl` **al mismo destino**: si falla cualquiera de las dos condiciones, salta al `else if`. Ese patrón —varios saltos condicionales que apuntan a la misma dirección— es la firma de un `&&`.

El `>=` se ha convertido en `jl` (menor que) porque el compilador invierte la condición: prefiere saltar cuando **no** se cumple. Y `a` se recarga de la pila antes de cada comparación porque `-O0` no la mantiene en un registro.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué diferencia habría en el listado si la condición fuera `||` en lugar de `&&`?</summary>

Los saltos irían al bloque del &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;return&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt; en vez de al &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;else&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;: un &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;||&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt; salta cuando &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;strong&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;sí&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/strong&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt; se cumple la condición.

</details>

## Paso 2 — Un `else if` es otro bloque

```bash
objdump -d -M intel ./patterns | sed -n '/<max3>:/,/^$/p' | sed -n '13,18p'
```

**Antes de ejecutarlo.** El segundo bloque compara `b >= c`. ¿Dónde esperas su `cmp`?

**Qué deberías ver.**

```text
  401148: 8b 45 f8            mov    eax,DWORD PTR [rbp-0x8]
  40114b: 3b 45 f4            cmp    eax,DWORD PTR [rbp-0xc]
  40114e: 7c 05               jl     401155 <max3+0x2f>
  401150: 8b 45 f8            mov    eax,DWORD PTR [rbp-0x8]
  401153: eb 03               jmp    401158 <max3+0x32>
  401155: 8b 45 f4            mov    eax,DWORD PTR [rbp-0xc]
```

En `401148`, que es el destino del salto anterior. Cada rama devuelve su valor en `eax` y salta al epílogo común en `401158`; el `jmp` de `401153` evita caer en la rama del `else`.

Ese salto al final es la razón por la que una función con varios `return` tiene varios `jmp` a la misma dirección: el compilador unifica la salida.

<details class="checkpoint">
<summary>Checkpoint: ¿Cuántos `jmp` al epílogo tiene `max3` y por qué?</summary>

Dos: uno por cada rama que devuelve un valor distinto del último.

</details>

## Paso 3 — Un bucle sobre un array

```bash
objdump -d -M intel ./patterns | sed -n '/<suma_array>:/,/^$/p' | head -22
```

**Antes de ejecutarlo.** `s += p[i]` con `int *`. ¿Qué multiplicación esperas para calcular la dirección?

**Qué deberías ver.**

```text
  401173: eb 1d               jmp    401192 <suma_array+0x38>
  401175: 8b 45 f8            mov    eax,DWORD PTR [rbp-0x8]
  401178: 48 98               cdqe
  40117a: 48 8d 14 85 00 00   lea    rdx,[rax*4+0x0]
  401182: 48 8b 45 e8         mov    rax,QWORD PTR [rbp-0x18]
  401186: 48 01 d0            add    rax,rdx
  401189: 8b 00               mov    eax,DWORD PTR [rax]
  40118b: 01 45 fc            add    DWORD PTR [rbp-0x4],eax
  40118e: 83 45 f8 01         add    DWORD PTR [rbp-0x8],0x1
  401192: 8b 45 f8            mov    eax,DWORD PTR [rbp-0x8]
  401195: 3b 45 e4            cmp    eax,DWORD PTR [rbp-0x1c]
  401198: 7c db               jl     401175 <suma_array+0x1b>
```

El cuerpo calcula `p + i*4` en dos pasos: `lea rdx,[rax*4]` y `add rax,rdx`. Con `-O0` el compilador no fusiona el modo de direccionamiento; con `-O2` sí, y queda un solo `mov eax,[rdi+rax*4]`.

El `cdqe` convierte el índice de 32 a 64 bits conservando el signo, porque `i` es `int` y la aritmética de punteros es de 64.

<details class="checkpoint">
<summary>Checkpoint: Si `p` fuera `long *`, ¿qué cambiaría en el `lea`?</summary>

La escala sería 8, porque cada &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;long&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt; ocupa 8 bytes.

</details>

## Paso 4 — Una `struct` es un desplazamiento

```bash
objdump -d -M intel ./patterns | sed -n '/<suma_punto>:/,/^$/p'
```

**Antes de ejecutarlo.** `struct Punto { int x; int y; }`. ¿Qué desplazamiento tiene `y` respecto al inicio?

**Qué deberías ver.**

```text
000000000040119f <suma_punto>:
  40119f: 55                  push   rbp
  4011a0: 48 89 e5            mov    rbp,rsp
  4011a3: 48 89 7d f8         mov    QWORD PTR [rbp-0x8],rdi
  4011a7: 48 8b 45 f8         mov    rax,QWORD PTR [rbp-0x8]
  4011ab: 8b 10               mov    edx,DWORD PTR [rax]
  4011ad: 48 8b 45 f8         mov    rax,QWORD PTR [rbp-0x8]
  4011b1: 8b 40 04            mov    eax,DWORD PTR [rax+0x4]
  4011b4: 01 d0               add    eax,edx
```

`[rax]` y `[rax+0x4]`: cuatro bytes de separación porque cada `int` ocupa cuatro. No hay ninguna instrucción que «cree» la struct; la struct es el convenio de que dos enteros consecutivos son dos campos.

Si el segundo campo fuera un `long`, el desplazamiento sería `0x8` por la alineación, y la struct ocuparía 16 bytes en lugar de 8. Eso se comprueba con `sizeof` y con `pahole`, y explica por qué reordenar campos ahorra memoria.

<details class="checkpoint">
<summary>Checkpoint: ¿Cuál sería el desplazamiento de `y` si `x` fuera `char` y `y` fuera `int`?</summary>

<code>0x4</code>: el <code>char</code> ocupa 1 byte y el <code>int</code> se alinea a 4, así que hay 3 bytes de relleno.

</details>

## Paso 5 — Un puntero a función es un `call` indirecto

```bash
objdump -d -M intel ./patterns | sed -n '/<aplica>:/,/^$/p' | tail -8
```

**Antes de ejecutarlo.** `return op(a, b)` con `op` en `rdi`. ¿Cómo se llama a una dirección que no se conoce al compilar?

**Qué deberías ver.**

```text
  4011ca: 8b 55 f0            mov    edx,DWORD PTR [rbp-0x10]
  4011cd: 8b 45 f4            mov    eax,DWORD PTR [rbp-0xc]
  4011d0: 48 8b 4d f8         mov    rcx,QWORD PTR [rbp-0x8]
  4011d4: 89 d6               mov    esi,edx
  4011d6: 89 c7               mov    edi,eax
  4011d8: ff d1               call   rcx
```

`call rcx`: la dirección está en un registro, no en el propio opcode. Es la misma instrucción que usa un exploit para saltar a un payload o un anti-cheat para interceptar una función. Y explica por qué una entrada de la PLT/GOT es, literalmente, un puntero que se llama así.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué diferencia hay entre `call 401146 <suma>` y `call rcx` en cuanto a cuándo se conoce el destino?</summary>

<code>call 401146</code> conoce el destino al compilar; <code>call rcx</code> lo resuelve en ejecución.

</details>

## Paso 6 — Qué queda con `-O2`

```bash
gcc -O2 -fno-pie -no-pie -Wall patterns.c -o patterns_o2
objdump -d -M intel ./patterns_o2 | sed -n '/<max3>:/,/^$/p;/<suma_punto>:/,/^$/p'
```

**Antes de ejecutarlo.** ¿Sobrevivirán los dos `cmp` de `max3`? ¿Y el prólogo de `suma_punto`?

**Qué deberías ver.**

```text
0000000000401160 <max3>:
  401160: 39 d6               cmp    esi,edx
  401162: 89 f8               mov    eax,edi
  401164: 0f 4c f2            cmovl  esi,edx
  401167: 39 fe               cmp    esi,edi
  401169: 0f 4d c6            cmovge eax,esi
  40116c: c3                  ret

00000000004011a0 <suma_punto>:
  4011a0: 8b 07               mov    eax,DWORD PTR [rdi]
  4011a2: 03 47 04            add    eax,DWORD PTR [rdi+0x4]
  4011a5: c3                  ret
```

`max3` ya no tiene saltos: usa `cmov` (movimiento condicional) para elegir el valor sin romper el flujo. Eso acelera el procesador, que no tiene que predecir la rama, y complica el análisis: la lógica está en los flags, no en los saltos.

`suma_punto` queda en tres instrucciones, sin prólogo, leyendo directamente de los argumentos. El `-O2` ha eliminado el marco porque la función no lo necesita.

Hay una consecuencia práctica en el análisis: en un binario optimizado la lógica puede no estar donde se espera. Una comparación que en el fuente era un `if` aparece como `cmov` o como una máscara aritmética, y buscar el `jcc` no la encuentra. Por eso conviene empezar por `-O0` para aprender el patrón y después reconocer sus variantes.

El compilador no cambia la semántica, pero sí la forma. Dos compiladores distintos pueden generar secuencias diferentes para el mismo `if`: uno con salto, otro sin él. Si el objetivo es entender el programa, da igual; si es comparar dos versiones de un binario, obliga a mirar el grafo de flujo y no las instrucciones sueltas.

<details class="checkpoint">
<summary>Checkpoint: Si un binario optimizado no tiene `cmp` seguido de `jcc`, ¿cómo se reconoce una decisión?</summary>

Por los &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;cmov&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;, por los &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;setcc&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt; o por el cálculo aritmético directo sin ramas.

</details>

## Lo que acabas de aprender

Cada construcción de C tiene una forma reconocible: `&&` son varios saltos al mismo destino, un `for` es un salto al final con incremento dentro, un array es `lea` con escala, una struct es un desplazamiento fijo y un puntero a función es `call` indirecto.

Con `-O0` se ve la estructura; con `-O2` se ve la intención. El binario real suele estar en el segundo caso, pero analizarlo se aprende en el primero.

Queda una construcción que no se ha tocado: las excepciones de C++. No generan instrucciones de salto normales, sino tablas de personalidad y llamadas a `__cxa_throw`, y su análisis requiere mirar `.eh_frame` y `.gcc_except_table`. Es material del módulo 05, donde el mismo código se compila en C++ y se compara con su versión en C.

## Ejercicios

1. Reconstruye en C una función con tres `return` y dos `cmp` a partir de su listado.
2. Cambia `Punto` a `{ char c; int x; int y; }` y calcula los tres desplazamientos antes de compilar.
3. Escribe una tabla de función `int (*ops[3])(int,int)` y localiza el `call` indirecto con escala.

## Para profundizar

- Jorgensen, *x86-64 Assembly Language Programming with Ubuntu*, capítulos 7 y 8: https://commons.libretexts.org/book/eng-19854
- Intel SDM, volumen 2: `CMOVcc`, `SETcc`, `LEA`.
- Módulo 05 para las estructuras de C++ y .NET.

## Fuentes

- Ed Jorgensen, *x86-64 Assembly Language Programming with Ubuntu*, §7.7 y §8.1, CC BY-NC-SA 4.0.
- Salidas capturadas con GCC 14.2.0 y binutils 2.44 sobre `labs/calc/patterns.c`.
