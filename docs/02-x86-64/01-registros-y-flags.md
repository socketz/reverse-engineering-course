# Registros y flags: cómo viajan los datos dentro de un binario

**Nivel:** básico · **Duración:** 3 h · **Prerrequisitos:** 01/05 (ELF), 01/07 (compilación)

```text
0000000000401146 <suma>:
  401146: 55                    push   rbp
  401147: 48 89 e5              mov    rbp,rsp
  40114a: 89 7d fc              mov    DWORD PTR [rbp-0x4],edi
  40114d: 89 75 f8              mov    DWORD PTR [rbp-0x8],esi
  401150: 8b 55 fc              mov    edx,DWORD PTR [rbp-0x4]
  401153: 8b 45 f8              mov    eax,DWORD PTR [rbp-0x8]
  401156: 01 d0                 add    eax,edx
  401158: 5d                    pop    rbp
  401159: c3                    ret
```

Es la función `suma` de `calc`, que en C cabe en una línea: `return a + b`. No hay ni una instrucción que mencione `a`, ni `b`, ni el resultado. El compilador ha decidido que los dos argumentos llegan en `edi` y `esi`, y que el resultado sale en `eax`. Este walkthrough reconstruye esa decisión paso a paso, ejecutando el binario en cada etapa.

## Qué vas a saber hacer

- Leer un listado de `objdump` e identificar prólogo, cuerpo y epílogo.
- Explicar por qué los argumentos llegan en registros y no en la pila.
- Escribir una función en ensamblador que el compilador pueda llamar.
- Predecir qué bits se pierden al mezclar operandos de 32 y 64 bits.
- Interpretar ZF, CF, SF y OF sin confundirlos.

## El artefacto

Todo ocurre en `labs/calc`. El programa tiene dos funciones con tipos distintos a propósito:

```c
static int suma(int a, int b) { return a + b; }
static long resta(long a, long b) { return a - b; }
```

Se compila con las flags fijadas y se ejecuta:

```bash
cd labs/calc && make && ./calc 5
```

Salida:

```text
8 -2
```

Ocho es `suma(5,3)`; menos dos es `resta(5,7)`. Los dos números son correctos, pero el código que los produce no es igual: uno trabaja con 32 bits y otro con 64. Esa diferencia es el hilo de la página.

## Paso 1 — Leer el listado de `suma`

```bash
objdump -d -M intel ./calc | sed -n '/<suma>:/,/^$/p'
```

**Antes de ejecutarlo.** La función suma dos enteros. ¿Cuántas instrucciones esperas entre el `push rbp` y el `ret`? ¿Crees que verás la variable `a` en algún sitio?

**Qué deberías ver.**

```text
0000000000401146 <suma>:
  401146: 55                    push   rbp
  401147: 48 89 e5              mov    rbp,rsp
  40114a: 89 7d fc              mov    DWORD PTR [rbp-0x4],edi
  40114d: 89 75 f8              mov    DWORD PTR [rbp-0x8],esi
  401150: 8b 55 fc              mov    edx,DWORD PTR [rbp-0x4]
  401153: 8b 45 f8              mov    eax,DWORD PTR [rbp-0x8]
  401156: 01 d0                 add    eax,edx
  401158: 5d                    pop    rbp
  401159: c3                    ret
```

Hay siete instrucciones y ninguna variable. Las dos primeras son el **prólogo**: guardan el `rbp` anterior y crean un marco nuevo apuntando a la pila actual. Las dos siguientes **derraman** los argumentos a la pila, porque se compiló con `-O0` y el compilador no se molesta en mantenerlos en registros.

> Los listados de esta página están normalizados a espacios: `objdump` separa las columnas con tabuladores y el ancho depende del terminal. Los bytes y las instrucciones son literales.

Las tres últimas hacen el trabajo: cargan `a` en `edx`, cargan `b` en `eax`, suman y devuelven. Antes del `ret`, `rbp` se restaura con `pop`. No hay ninguna instrucción que escriba el resultado en memoria: se queda en `eax` y el llamador lo recoge.

**Experimento.** Compila con optimización y vuelve a buscar la función.

```bash
gcc -O2 -fno-pie -no-pie calc.c -o calc_o2
objdump -d -M intel ./calc_o2 | grep -E "<suma>|<resta>|<main>"
```

**Qué deberías ver.**

```text
0000000000401060 <main>:
```

`suma` y `resta` han desaparecido: el compilador las ha integrado en `main`. La suma sigue ahí, disfrazada de `lea esi,[rax+0x3]`, y la resta como `sub rdx,0x7`. Ese es el primer motivo por el que un reversing se hace sobre binarios sin optimizar: con `-O0` las funciones existen y se pueden leer.

<details class="checkpoint">
<summary>Checkpoint: En el listado de <code>suma</code>, ¿qué instrucción marca el final del cuerpo y por qué no hay que guardar <code>eax</code> antes de ella?</summary>

<code>ret</code> cierra el cuerpo; <code>eax</code> no se guarda porque es, por convención, el registro donde el llamador espera el resultado.

</details>

## Paso 2 — Los argumentos llegan en registros

Ahora la misma consulta sobre `resta`, que trabaja con `long`:

```bash
objdump -d -M intel ./calc | sed -n '/<resta>:/,/^$/p'
```

**Antes de ejecutarlo.** Si el tipo cambia de `int` a `long`, ¿qué esperas que cambie: el número de instrucciones, los registros o ambos?

**Qué deberías ver.**

```text
000000000040115a <resta>:
  40115a: 55                    push   rbp
  40115b: 48 89 e5              mov    rbp,rsp
  40115e: 48 89 7d f8           mov    QWORD PTR [rbp-0x8],rdi
  401162: 48 89 75 f0           mov    QWORD PTR [rbp-0x10],rsi
  401166: 48 8b 45 f8           mov    rax,QWORD PTR [rbp-0x8]
  40116a: 48 2b 45 f0           sub    rax,QWORD PTR [rbp-0x10]
  40116e: 5d                    pop    rbp
  40116f: c3                    ret
```

La estructura es idéntica, pero los registros no: `rdi` y `rsi` en lugar de `edi` y `esi`, y `QWORD` en lugar de `DWORD`. El compilador no eligió esos registros por gusto. La convención de llamada de Linux x86-64 (**System V ABI**) dice que el primer argumento entero va en `rdi`, el segundo en `rsi`, el tercero en `rdx`, el cuarto en `rcx`, el quinto en `r8` y el sexto en `r9`.

Lo que cambia con el tipo es el **ancho**: `int` ocupa la mitad baja (`edi`) y `long` ocupa el registro completo (`rdi`). El nombre del registro y el tamaño del acceso van siempre juntos.

**Experimento.** Compara las dos llamadas. Primero la de `calc`, donde el argumento es `int`:

```bash
objdump -d -M intel ./calc | grep -B2 "call.*<suma>"
```

**Qué deberías ver.**

```text
  4011db: be 03 00 00 00        mov    esi,0x3
  4011e0: 89 c7                 mov    edi,eax
  4011e2: e8 5f ff ff ff        call   401146 <suma>
```

Ahora la de `calc_long`, con `suma` declarada en `long`:

```bash
make calc_long
objdump -d -M intel ./calc_long | grep -B3 "call.*<suma>"
```

**Qué deberías ver.**

```text
  4011dd: 48 8b 45 e8           mov    rax,QWORD PTR [rbp-0x18]
  4011e1: be 03 00 00 00        mov    esi,0x3
  4011e6: 48 89 c7              mov    rdi,rax
  4011e9: e8 58 ff ff ff        call   401146 <suma>
```

Con `int`, el primer argumento se prepara con `mov edi,eax`; con `long`, con `mov rdi,rax`. El registro y el ancho cambian juntos, y el que los prepara es siempre el llamador.

Cuando hay que **ensanchar** un valor con signo, el compilador inserta una conversión explícita. En `calc`, la llamada a `resta` recibe un `int` en un parámetro `long`, y ahí aparece `cdqe`:

```bash
objdump -d -M intel ./calc | grep -B4 "call.*<resta>"
```

**Qué deberías ver.**

```text
  4011c3: 8b 45 ec              mov    eax,DWORD PTR [rbp-0x14]
  4011c6: 48 98                 cdqe
  4011c8: be 07 00 00 00        mov    esi,0x7
  4011cd: 48 89 c7              mov    rdi,rax
  4011d0: e8 85 ff ff ff        call   40115a <resta>
```

`cdqe` extiende el signo de `eax` a `rax`: si el `int` era negativo, los 32 bits altos se rellenan con unos para que el `long` conserve el valor.

<details class="checkpoint">
<summary>Checkpoint: ¿Quién rellena <code>rsi</code> antes de una llamada: la función llamada o la que llama? ¿Qué pasaría si la función llamada asumiera que ya viene con un valor?</summary>

La que llama. Si la función asumiera un valor, cada llamada tendría que pasar por una preparación distinta y el código no sería reutilizable.

</details>

## Paso 3 — Escribir la suma en ensamblador

El listado enseña lo que hace el compilador, pero no prueba que la convención sea cierta. Se comprueba sustituyendo la función por una escrita a mano. En `labs/calc/suma.S` hay dos versiones:

```asm
.globl suma_asm
suma_asm:
    lea (%rdi,%rsi), %rax
    ret
```

`lea` calcula la dirección `rdi + rsi` sin tocar memoria, y el resultado queda en `rax`, que es donde el ABI dice que va el valor de retorno. No hay prólogo porque la función no usa pila.

```bash
make probe && ./probe | tail -2
```

**Antes de ejecutarlo.** `suma_asm(0x100000003, 4)`: el primer argumento no cabe en 32 bits. ¿Qué esperas que devuelva cada implementación?

**Qué deberías ver.**

```text
suma_asm  (rax) = 4294967303
suma_asm32(eax) = 7
```

`4294967303` es `0x100000007`, la suma correcta. La segunda versión usa solo los 32 bits bajos:

```asm
suma_asm32:
    mov %edi, %eax
    add %esi, %eax
    ret
```

Al llamarla, `edi` contiene `3` (la parte baja del argumento) y `esi` contiene `4`, así que devuelve `7`. El llamador pasó 64 bits; fue la función la que decidió ignorar la mitad alta.

<details class="checkpoint">
<summary>Checkpoint: Si cambias <code>lea</code> por <code>add</code> en <code>suma_asm</code>, ¿qué dos registros tendrías que tocar y por qué <code>lea</code> evita ese problema?</summary>

<code>add</code> escribe en su destino, así que habría que mover <code>rdi</code> a <code>rax</code> y sumar <code>rsi</code>; <code>lea</code> calcula y deja el resultado en <code>rax</code> sin tocar los operandos.

</details>

## Paso 4 — Escribir 32 bits borra la mitad alta

El resultado de `suma_asm32` no es un capricho: es una regla de la arquitectura. `probe` la mide con dos instrucciones y lee `rax` después.

```bash
./probe | head -2
```

**Antes de ejecutarlo.** ¿Qué valor esperas en `rax` después de `movl $0xffffffff,%eax`? ¿Y después de `movq $-1,%rax`?

**Qué deberías ver.**

```text
tras movl $0xffffffff,%eax -> rax = 0x00000000ffffffff
tras movq $-1,%rax           -> rax = 0xffffffffffffffff
```

Las dos instrucciones escriben el mismo patrón de bits, pero en anchos distintos. Escribir en un registro de 32 bits **pone a cero los 32 bits altos** del registro de 64. No es una pérdida accidental: x86-64 lo define así para que el procesador pueda romper dependencias entre instrucciones y ejecutarlas en paralelo.

La consecuencia práctica es doble. Un `mov eax, 0xFFFFFFFF` deja `rax` en `0x00000000FFFFFFFF`, no en `-1`. Y un compilador que necesita un cero limpio usa `eax` en lugar de `rax` porque la instrucción es más corta y el efecto es el mismo.

> **Aviso — el valor se corrompe al pasar por 32 bits.** Si una función devuelve `long` pero el código intermedio usa `eax`, los valores por encima de `0xFFFFFFFF` se truncan. Se detecta comparando el valor antes y después de la llamada, o mirando si el listado usa `movsxd`/`cdqe` antes de operar en 64 bits.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué vale <code>rax</code> después de <code>mov eax, -1</code>? ¿Y después de <code>mov rax, -1</code>?</summary>

<code>0x00000000ffffffff</code> y <code>0xffffffffffffffff</code>: el primero perdió la mitad alta.

</details>

## Paso 5 — `cmp` no guarda nada: solo mueve flags

Hasta aquí los datos. Las decisiones (`if`, bucles) se toman con los **flags**, que son bits de estado del procesador. `probe` ejecuta tres comparaciones y vuelca `rflags` con `pushfq`.

```bash
./probe | sed -n '3,5p'
```

**Antes de ejecutarlo.** `cmp 5,5` y `cmp 3,5`: ¿qué flag cambia en cada caso? ¿Y qué pasa al sumar 1 a `0x7fffffff`?

**Qué deberías ver.**

```text
cmp 5,5  -> ZF=1 CF=0 OF=0
cmp 3,5  -> ZF=0 CF=0 OF=0
0x7fffffff+1 -> SF=1 OF=1 CF=0
```

`cmp a,b` resta `b` de `a` y **descarta el resultado**, pero deja los flags de esa resta. Si el resultado es cero, ZF vale 1. En `cmp 3,5` el resultado sería negativo, y como `3` y `5` son positivos, el flag de signo queda a 1 y el de desbordamiento a 0.

El tercer caso es el interesante: `0x7fffffff` es el mayor `int` positivo. Al sumarle 1, el resultado «se da la vuelta» a negativo; SF se pone a 1 porque el bit de signo cambió, y OF a 1 porque hubo desbordamiento con signo. CF sigue a 0 porque, sin signo, no se pasó de `0xFFFFFFFF`.

> **Aviso — el salto condicional elige la interpretación.** `jg` mira SF y OF (comparación con signo); `ja` mira CF y ZF (sin signo). Usar `ja` donde tocaba `jg` no da error: da una rama equivocada solo con valores negativos. Se detecta probando con un número negativo.

<details class="checkpoint">
<summary>Checkpoint: Después de <code>cmp 5,5</code>, ¿por qué <code>je</code> salta y <code>jne</code> no, si ninguno de los dos ha leído <code>eax</code>?</summary>

<code>je</code> mira ZF, que vale 1; <code>jne</code> mira el mismo bit invertido. Ninguno necesita el valor original.

</details>

## Paso 6 — El valor de retorno y su conversión

El último cabo suelto es cómo sale el resultado de la función. En `suma`, el `add eax,edx` deja el valor en `eax` y el `ret` no lo toca. El llamador lo recoge inmediatamente, y ahí se ve el ancho real:

```bash
objdump -d -M intel ./calc | grep -A5 "call.*<suma>"
```

**Antes de ejecutarlo.** `printf("%d %ld", suma(...), resta(...))`. ¿En qué registro esperas cada argumento de `printf`?

**Qué deberías ver.**

```text
  4011e2: e8 5f ff ff ff        call   401146 <suma>
  4011e7: 48 89 da              mov    rdx,rbx
  4011ea: 89 c6                 mov    esi,eax
  4011ec: bf 11 20 40 00        mov    edi,0x402011
  4011f1: b8 00 00 00 00        mov    eax,0x0
  4011f6: e8 35 fe ff ff        call   401030 <printf@plt>
```

`printf` recibe el formato en `rdi`, el primer valor en `rsi` y el segundo en `rdx`. El primer valor es `suma`, que viene en `eax`; el código lo copia con `mov esi,eax` porque es un `int`. El segundo viene de `resta` en `rax`, se guarda en `rbx` y llega a `rdx` con `mov rdx,rbx` porque es un `long`.

Ese `mov esi,eax` es el punto exacto donde un valor de 32 bits se convierte en argumento de 64. No hay magia: el compilador elige la instrucción según el tipo declarado.

<details class="checkpoint">
<summary>Checkpoint: Si <code>suma</code> devolviera <code>long</code> pero <code>printf</code> siguiera usando <code>%d</code>, ¿qué imprimiría para un valor mayor que dos mil millones?</summary>

Imprimiría la parte baja interpretada como <code>int</code>, con signo: un número distinto y, probablemente, negativo.

</details>

## Lo que acabas de aprender

Los registros no son una lista que memorizar: son el lugar donde el ABI deposita los argumentos y el resultado, y su tamaño lo dicta el tipo. `edi` y `rdi` son el mismo registro visto por mitades, y escribir en la mitad baja borra la alta. Los flags son el resultado invisible de `cmp` y de las operaciones aritméticas, y cada salto condicional elige qué flags mirar según haya signo o no.

Con esto ya se puede leer la mitad de un listado de `-O0`: prólogo, derrame de argumentos, operación, epílogo. Y se puede explicar por qué el mismo fuente compilado con `-O2` deja de tener funciones.

## Ejercicios

1. Cambia `suma` para que devuelva `long long` y predice el listado antes de compilar. Después compara con `objdump`.
2. Escribe `resta_asm` en `suma.S` usando `sub` y compruébala desde `probe` con un número negativo.
3. Fuerza un desbordamiento con signo en C (`int x = INT_MAX; x + 1`) y explica por qué el compilador con `-O2` puede eliminar la comprobación.

## Para profundizar

- System V ABI, documento oficial de registros y alineación: https://gitlab.com/x86-psABIs/x86-64-ABI
- Jorgensen, *x86-64 Assembly Language Programming with Ubuntu*, §2.3 y §7.2: https://commons.libretexts.org/book/eng-19854
- El módulo 06 repite este recorrido con un depurador, breakpoint a breakpoint.

## Los registros que no son de propósito general

Además de los dieciséis registros enteros, el procesador tiene dieciséis registros **XMM** de 128 bits para operaciones vectoriales y de coma flotante. No se usan para direcciones ni para enteros normales, pero aparecen en cualquier función que maneje `float`, `double` o código SIMD.

La CPU también incluye **memoria caché** en el propio chip: L1 por núcleo, L2 compartida y, en muchos diseños, L3. Cada acceso a memoria copia el dato a la caché, y los accesos siguientes se sirven desde ahí. Un **acierto** (*hit*) evita ir a RAM; un **fallo** (*miss*) cuesta decenas de ciclos.

Ese detalle parece ajeno al reversing hasta que se analiza un canal lateral por tiempos: medir cuánto tarda un acceso revela si el dato estaba en caché, y de ahí se deduce qué dirección se tocó. Es la base de los ataques de la familia Spectre y de los canales temporales del capítulo de protocolos.

> **Procedencia.** Adaptado de Ed Jorgensen, *x86-64 Assembly Language Programming with Ubuntu*, §2.3 (CC BY-NC-SA 4.0). Traducción y cambios: curso de Reverse Engineering, 2026. https://commons.libretexts.org/book/eng-19854
## Fuentes

- Ed Jorgensen, *x86-64 Assembly Language Programming with Ubuntu*, §2.3 (registros), §7.2 (`mov`) y §7.5–7.7 (aritmética y control), CC BY-NC-SA 4.0.
- System V Application Binary Interface, AMD64 Architecture Processor Supplement, §3.2 (convención de llamada).
- Salidas capturadas con GCC 14.2.0 y binutils 2.44 sobre Debian, `labs/calc`, flags `-O0 -g -no-pie -fno-pie`.
