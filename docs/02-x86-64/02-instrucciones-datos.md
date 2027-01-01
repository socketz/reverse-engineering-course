# Instrucciones de datos: `mov`, `lea` y corchetes

**Nivel:** básico · **Duración:** 3 h · **Prerrequisitos:** 02/01 (registros y flags)

```text
0000000000401144 <por_indice>:
  401144: 55                        push   rbp
  401145: 48 89 e5                  mov    rbp,rsp
  401148: 89 7d fc                  mov    DWORD PTR [rbp-0x4],edi
  40114b: 8b 45 fc                  mov    eax,DWORD PTR [rbp-0x4]
  40114e: 48 98                     cdqe
  401150: 8b 04 85 60 40 40 00      mov    eax,DWORD PTR [rax*4+0x404060]
  401157: 5d                        pop    rbp
  401158: c3                        ret
```

Una función de C que cabe en una línea (`return arr[i];`) se ha convertido en cinco instrucciones, una de ellas con una expresión aritmética dentro de los corchetes. Este walkthrough explica cada pieza: cuántos bytes se mueven, cuándo se usa la dirección y cuándo el valor, qué significa `[rax*4+0x404060]` y por qué `lea` aparece incluso cuando no hay memoria de por medio.

## Qué vas a saber hacer

- Distinguir un acceso a memoria de una copia de dirección en un listado.
- Leer la forma `[base + índice*escala + desplazamiento]`.
- Explicar cuándo el compilador usa `lea` en lugar de `mov`.
- Elegir entre `movsx` y `movzx` según el signo del tipo.
- Reconocer el efecto de `-O2` sobre estas instrucciones.

## El artefacto

Se usa `labs/calc/insn.c`, un programa con variables globales de varios tipos y cinco funciones pequeñas. Se compila aparte del resto:

```bash
cd labs/calc
gcc -O0 -g -no-pie -fno-pie -Wall insn.c -o insn
./insn
```

Salida:

```text
-1 255 40 60 4210752
```

Los dos primeros números son el mismo byte (`0xff`) leído como `char` y como `unsigned char`: −1 y 255. El tercero y el cuarto son `arr[3]` y `arr[5]`. El último es una dirección de memoria impresa como número.

## Paso 1 — Un byte dentro de un registro de 32 bits

```bash
objdump -d -M intel ./insn | sed -n '/<ensanchar_con_signo>:/,/^$/p'
```

**Antes de ejecutarlo.** La función recibe un `char` y devuelve un `int`. ¿Dónde cabe el argumento: en `edi`, en `di` o en `dil`?

**Qué deberías ver.**

```text
0000000000401126 <ensanchar_con_signo>:
  401126: 55                  push   rbp
  401127: 48 89 e5            mov    rbp,rsp
  40112a: 89 f8               mov    eax,edi
  40112c: 88 45 fc            mov    BYTE PTR [rbp-0x4],al
  40112f: 0f be 45 fc         movsx  eax,BYTE PTR [rbp-0x4]
  401133: 5d                  pop    rbp
  401134: c3                  ret
```

El argumento llega en `edi` porque el ABI reserva un registro de 32 bits para cada argumento entero, aunque el tipo sea de 8. El compilador lo copia a `eax` y luego guarda **solo el byte bajo**, `al`, en la pila.

Escribir en `al` no toca los otros 24 bits de `eax`, y eso es intencionado: el valor de un `char` es un byte, y el resto del registro no le importa a nadie hasta que se convierte.

<details class="checkpoint">
<summary>Checkpoint: Si `edi` trae `0xFFFFFF80` y solo se guarda `al`, ¿qué byte queda en la pila?</summary>

<code>0x80</code>: el byte bajo se conserva tal cual; los bits altos de <code>edi</code> no se escriben.

</details>

## Paso 2 — El valor y la dirección no son lo mismo

Los corchetes son la única marca de «esto es memoria». `gdb` permite verlo con claridad sobre las variables globales:

```bash
gdb -q -batch ./insn -ex start \
  -ex "p g_int" -ex "p &g_int" -ex "x/1wx &g_int" -ex "p *(int*)&g_int"
```

**Antes de ejecutarlo.** `g_int` vale `0x11223344`. ¿Qué crees que imprime `p &g_int`?

**Qué deberías ver.**

```text
$1 = 287454020
$2 = (int *) 0x404040 <g_int>
0x404040 <g_int>:       0x11223344
$3 = 287454020
```

`287454020` es `0x11223344` en decimal. La segunda línea es la **dirección**: `0x404040`. La tercera muestra el contenido de esa dirección en hexadecimal, y la cuarta vuelve al valor tras desreferenciar.

En el listado ocurre lo mismo con otra sintaxis. `direccion_de` devuelve `&g_int` y el compilador la ha plegado a un inmediato:

```bash
objdump -d -M intel ./insn | sed -n '/<direccion_de>:/,/^$/p'
```

**Qué deberías ver.**

```text
000000000040117c <direccion_de>:
  40117c: 55                  push   rbp
  40117d: 48 89 e5            mov    rbp,rsp
  401180: b8 40 40 40 00      mov    eax,0x404040
  401185: 5d                  pop    rbp
  401186: c3                  ret
```

`mov eax, 0x404040` copia un número; no lee memoria. En cambio `mov eax, [0x404040]` sí la leería. Los corchetes, y solo ellos, deciden.

<details class="checkpoint">
<summary>Checkpoint: En `mov eax, [rax*4+0x404060]`, ¿cuántas veces se accede a memoria?</summary>

Una: la que lleva corchetes. El cálculo de la dirección no es un acceso.

</details>

## Paso 3 — `[base + índice*escala + desplazamiento]`

La instrucción del principio de la página merece leerse despacio:

```text
mov eax, DWORD PTR [rax*4+0x404060]
```

El procesador calcula `rax*4 + 0x404060`, lee cuatro bytes en esa dirección y los guarda en `eax`. `0x404060` es la base del array `arr`; el `4` es el tamaño de un `int`; `rax` es el índice. Esa forma es la razón por la que en ensamblador no existen los arrays: existen direcciones calculadas.

El `cdqe` de la línea anterior convierte el índice de 32 a 64 bits conservando el signo, porque `i` es un `int` y la dirección necesita 64 bits. Sin él, un índice negativo se interpretaría como un número enorme.

Se puede comprobar con `arr` en `gdb`:

```bash
gdb -q -batch ./insn -ex start -ex "p arr[3]" -ex "p &arr[3]" -ex "x/4wx &arr"
```

**Qué deberías ver.**

```text
$1 = 40
$2 = (int *) 0x40406c <arr+12>
0x404060 <arr>: 0x0000000a      0x00000014      0x0000001e      0x00000028
```

`arr+12` son 12 bytes, es decir, tres `int` de 4. El volcado muestra `10, 20, 30, 40` en hexadecimal. La escala `*4` del listado es exactamente ese 12 dividido entre el índice 3.

<details class="checkpoint">
<summary>Checkpoint: Si `arr` fuera de `long`, ¿qué escala aparecería en la instrucción: 4 u 8?</summary>

Aparecería 8, porque cada &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;long&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt; ocupa 8 bytes y la escala es el tamaño del elemento.

</details>

## Paso 4 — `lea` calcula direcciones sin leer memoria

En `por_puntero`, el compilador necesita `p + i*4`. Podría usar `imul` y `add`, pero usa `lea`:

```bash
objdump -d -M intel ./insn | sed -n '/<por_puntero>:/,/^$/p'
```

**Antes de ejecutarlo.** ¿Cuántas instrucciones esperas para calcular la dirección y leer el valor?

**Qué deberías ver.**

```text
0000000000401159 <por_puntero>:
  401159: 55                  push   rbp
  40115a: 48 89 e5            mov    rbp,rsp
  40115d: 48 89 7d f8         mov    QWORD PTR [rbp-0x8],rdi
  401161: 89 75 f4            mov    DWORD PTR [rbp-0xc],esi
  401164: 8b 45 f4            mov    eax,DWORD PTR [rbp-0xc]
  401167: 48 98               cdqe
  401169: 48 8d 14 85 00 00   lea    rdx,[rax*4+0x0]
  401171: 48 8b 45 f8         mov    rax,QWORD PTR [rbp-0x8]
  401175: 48 01 d0            add    rax,rdx
  401178: 8b 00               mov    eax,DWORD PTR [rax]
```

> Los listados largos se muestran recortados: las instrucciones con más de seis bytes ocupan dos líneas en `objdump` y aquí se unen en una.

`lea rdx,[rax*4]` no toca memoria: es una multiplicación por cuatro disfrazada de dirección. Después suma el puntero base y solo entonces lee con `mov eax,[rax]`.

La ventaja de `lea` es que no modifica los flags. Un `imul` sí los tocaría, y el compilador tendría que tenerlo en cuenta para los saltos posteriores.

<details class="checkpoint">
<summary>Checkpoint: ¿Por qué `lea rdx,[rax*4]` es equivalente a multiplicar por cuatro y no a leer `arr[rax]`?</summary>

Porque &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;lea&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt; solo calcula; para leer &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;arr[rax]&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt; haría falta &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;mov&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt; con corchetes.

</details>

## Paso 5 — `movsx` y `movzx`: rellenar con unos o con ceros

Al convertir un byte en un entero hay que decidir qué hacer con los 24 bits que sobran. La respuesta depende del signo, y el listado lo dice sin ambigüedad:

```bash
objdump -d -M intel ./insn | sed -n '/<ensanchar_sin_signo>:/,/^$/p'
```

**Antes de ejecutarlo.** El valor guardado es `0xff`. Si se rellena con unos, el resultado es −1; si se rellena con ceros, 255. ¿Qué instrucción esperas en cada función?

**Qué deberías ver.**

```text
  40112f: 0f be 45 fc         movsx  eax,BYTE PTR [rbp-0x4]
```

Y en la versión sin signo:

```text
  40113e: 0f b6 45 fc         movzx  eax,BYTE PTR [rbp-0x4]
```

`movsx` (**move with sign extension**) copia el bit de signo a todos los bits altos; `movzx` rellena con ceros. El programa imprime `-1 255` porque cada función eligió una distinta para el mismo byte.

> **Aviso — el mismo byte da dos números.** Si en el reversing se confunde `movsx` con `movzx`, un valor `0xff` se lee como −1 o como 255 y la comparación posterior cambia de resultado. Se detecta mirando el sufijo de la instrucción (`s` o `z`) y el tipo declarado en el fuente.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué instrucción usarías para convertir un `unsigned char` de `0x80` a `int`, y qué valor daría con la otra?</summary>

<code>movzx</code>; con <code>movsx</code> daría −128, porque el bit alto del byte se propagaría.

</details>

## Paso 6 — Qué hace `-O2` con todo esto

El binario del curso se compila sin optimizar, pero el código real viene optimizado. Merece la pena ver la diferencia en las mismas funciones:

```bash
gcc -O2 -fno-pie -no-pie -Wall insn.c -o insn_o2
objdump -d -M intel ./insn_o2 | sed -n '/<por_indice>:/,/^$/p;/<por_puntero>:/,/^$/p'
```

**Antes de ejecutarlo.** Sin depuración y con optimización, ¿seguirán existiendo el prólogo y el `cdqe`?

**Qué deberías ver.**

```text
0000000000401190 <por_indice>:
  401190: 48 63 ff            movsxd rdi,edi
  401193: 8b 04 bd 40 40 40 00 mov    eax,DWORD PTR [rdi*4+0x404040]

00000000004011a0 <por_puntero>:
  4011a0: 48 63 f6            movsxd rsi,esi
  4011a3: 8b 04 b7            mov    eax,DWORD PTR [rdi+rsi*4]
```

Han desaparecido el prólogo, el epílogo y los derrames a la pila: dos instrucciones por función. `cdqe` se ha convertido en `movsxd`, que hace lo mismo pero permite elegir el registro destino. Y en `por_puntero`, el `lea` y el `add` se han fundido en un solo modo de direccionamiento `[rdi+rsi*4]`.

<details class="checkpoint">
<summary>Checkpoint: En el binario optimizado, ¿dónde está el valor de retorno de `por_indice`?</summary>

En &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;eax&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;, que es donde el ABI espera el valor de retorno de una función que devuelve &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;int&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;.

</details>

## Lo que acabas de aprender

`mov` copia y los corchetes deciden si se copia un valor o una dirección. La forma `[base + índice*escala + desplazamiento]` sustituye a los arrays del lenguaje de alto nivel, y `lea` permite calcular esas direcciones —o multiplicar— sin acceder a memoria ni tocar flags.

El ancho lo marca el tipo: `al` para un byte, `eax` para 32 bits, `movsx` o `movzx` para ensanchar según el signo. Con optimización desaparecen los prólogos y muchas conversiones, pero la operación sigue siendo la misma, más corta.

## Ejercicios

1. Añade a `insn.c` una función `long por_indice_long(long i) { return arr[i]; }` y predice la escala antes de compilar.
2. Cambia `arr` a `short` y explica por qué aparece `movzwl` o `movswl` en el listado.
3. Compila `insn.c` con `-O2 -fno-tree-vectorize` y localiza una instrucción `lea` que no sea un acceso a memoria.

## Para profundizar

- Intel SDM, volumen 2, descripción de `MOV`, `LEA`, `MOVSX` y `MOVZX`: https://www.intel.com/content/www/us/en/developer/articles/technical/intel-sdm.html
- Jorgensen, *x86-64 Assembly Language Programming with Ubuntu*, §7.2 y §8.1: https://commons.libretexts.org/book/eng-19854
- Los modos de direccionamiento completos, en el capítulo 8 del mismo libro.

## La notación del fabricante

Los manuales describen cada instrucción con una plantilla de operandos: `<dest>`, `<src>`, `<imm>`, `<mem>`, `<reg64>`. Esa notación es la que aparece en la documentación de Intel y en la de Jorgensen, y conviene reconocerla porque los listados usan la misma idea con otra sintaxis.

Dos reglas se repiten en casi todas las instrucciones de datos. La primera: **destino y fuente deben tener el mismo tamaño**; si no, el ensamblador rechaza la instrucción. La segunda: **los dos operandos no pueden ser memoria**; para copiar de memoria a memoria hacen falta dos instrucciones con un registro por medio.

La tercera regla es la que más se olvida: el destino **no puede ser un inmediato**. Un `mov 5, eax` no existe; el inmediato solo puede ser fuente.

> **Procedencia.** Adaptado de Ed Jorgensen, *x86-64 Assembly Language Programming with Ubuntu*, §7.1–7.2 (CC BY-NC-SA 4.0). Traducción y cambios: curso de Reverse Engineering, 2026. https://commons.libretexts.org/book/eng-19854
## Fuentes

- Ed Jorgensen, *x86-64 Assembly Language Programming with Ubuntu*, §7.2 (`mov`), §7.3 (direcciones y valores) y §8.1 (modos de direccionamiento), CC BY-NC-SA 4.0.
- Salidas capturadas con GCC 14.2.0, binutils 2.44, GDB 16.3 sobre `labs/calc/insn.c`.
