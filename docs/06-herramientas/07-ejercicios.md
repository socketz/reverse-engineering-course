# Ejercicios del módulo 06: cinco cálculos con las herramientas

**Nivel:** intermedio · **Duración:** 2 h · **Prerrequisitos:** 06/01 a 06/06

```text
$ r2 -q -c "aaa; afl~main" calc_strip
0x00401170    4    150 main
$ gdb -q -batch -ex "x/s 0x402004" ./calc | tail -1
0x402004:	"uso: %s <n>\n"
$ objdump -R calc_strip | grep atoi
0000000000404010 R_X86_64_JUMP_SLOT  atoi@GLIBC_2.2.5
```

Tres preguntas que aparecen en cualquier sesión de análisis: dónde está `main` sin símbolos, qué hay en una dirección de datos y a qué dirección salta una función importada. Las tres se responden con una herramienta distinta y las tres se comprueban. Esta página las resuelve sobre `calc` y `calc_strip`.

## Qué vas a saber hacer

- Encontrar `main` en un binario sin símbolos por dos métodos.
- Leer datos de una dirección virtual con `gdb` y con `r2`.
- Seguir una referencia desde una cadena hasta la instrucción que la usa.
- Localizar la entrada de la IAT de una función importada.
- Leer los registros en un breakpoint por dirección.

## Paso 1 — Encontrar `main` sin símbolos

```bash
readelf -h calc_strip | grep Entry
objdump -d -M intel calc_strip | sed -n '/401060:/,/hlt/p' | tail -2
r2 -q -c "aaa; afl~main" calc_strip
```

**Antes de ejecutarlo.** `calc_strip` no tiene tabla de símbolos. ¿Cómo se llega a `main`?

**Qué deberías ver.**

```text
  Entry point address:               0x401060
  401074:	48 c7 c7 70 11 40 00 	mov    rdi,0x401170
  40107b:	ff 15 57 2f 00 00 	call   QWORD PTR [rip+0x2f57]
0x00401170    4    150 main
```

Dos caminos que coinciden. A mano: el punto de entrada es `_start`, que carga `0x401170` en `rdi` y llama a `__libc_start_main`; ese `rdi` es `main`. Con `r2`: `aaa` sigue la llamada desde `entry0` y le pone el nombre `main` a `0x401170`.

La coincidencia de los dos métodos independientes es la comprobación: si `r2` dijera otra dirección, uno de los dos estaría mal. En un binario ofuscado que llame a `main` de forma no estándar, `r2` puede fallar y el método manual sigue funcionando.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué registro usa `_start` para pasar la dirección de `main` a `__libc_start_main`?</summary>

<code>rdi</code>.

</details>

## Paso 2 — Leer una dirección de datos

```bash
gdb -q -batch -ex "x/s 0x402004" ./calc 2>&1 | tail -1
```

**Antes de ejecutarlo.** `0x402004` es una dirección de `.rodata`. ¿Cómo se lee la cadena que hay ahí?

**Qué deberías ver.**

```text
0x402004:	"uso: %s <n>\n"
```

`x/s` examina memoria como cadena terminada en nulo. Funciona aunque el binario esté stripped, porque la dirección es numérica y la cadena sigue en `.rodata`. En `r2` el equivalente es `ps @ 0x402004` o `px @ 0x402004` para ver los bytes.

Ese paso sirve para cualquier dirección constante que aparezca en un listado: si un `mov` carga una dirección constante, `x/s` (o `x/8bx` si no es texto) dice qué es. Es la forma de convertir «un número raro» en «una cadena» sin adivinar.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué hace `x/s 0x402004` y por qué funciona también en un binario sin símbolos?</summary>

Lee memoria como cadena terminada en nulo; la cadena está en &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;.rodata&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt; y la dirección no depende de símbolos.

</details>

## Paso 3 — La referencia cruzada a una cadena

```bash
r2 -q -c "aaa; axt @ 0x402011" calc
```

**Antes de ejecutarlo.** `0x402011` es la cadena `"%d %ld\n"`. ¿Quién la usa?

**Qué deberías ver.**

```text
dbg.main 0x4011ec [STRN:r--] mov edi, str._d__ld_n
```

Una sola referencia: `main` en `0x4011ec` carga la dirección en `edi` (que será el primer argumento de `printf`, el formato). Coincide con el listado de 06/01, donde `printf` recibía `rdi=0x402011`.

Ese cruce de referencias es exactamente lo que permite responder «¿qué función imprime este resultado?» sin tener que leer todo el listado entero de instrucciones desde el principio mismo. Con `axt` sobre la cadena del formato, se llega a la instrucción; con `axt` sobre la función `printf` de la PLT, se llega a todas las llamadas.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué instrucción usa la cadena `"%d %ld\n"` y en qué dirección está?</summary>

<code>mov edi, 0x402011</code> en <code>0x4011ec</code>.

</details>

## Paso 4 — La entrada de la IAT

```bash
objdump -R calc_strip | grep -E "atoi|printf"
```

**Antes de ejecutarlo.** `atoi` se llama por la PLT. ¿Dónde está la dirección de la función real?

**Qué deberías ver.**

```text
0000000000404000 R_X86_64_JUMP_SLOT  printf@GLIBC_2.2.5
0000000000404008 R_X86_64_JUMP_SLOT  fprintf@GLIBC_2.2.5
0000000000404010 R_X86_64_JUMP_SLOT  atoi@GLIBC_2.2.5
```

Tres `JUMP_SLOT`: `printf` en `0x404000`, `fprintf` en `0x404008` y `atoi` en `0x404010`. Esas son las entradas de la GOT que rellena el cargador. La PLT de `atoi`, en `0x401050`, salta a la dirección guardada en `0x404010`.

Eso se une con lo de 01/05: la entrada de la GOT es la que se reescribe cuando se resuelve el símbolo, y es el punto que un hook de `LD_PRELOAD` intercepta. Aquí además se ve que una función importada se puede localizar por su entrada de la IAT aunque no haya símbolos: `objdump -R` lee `.rela.plt` y `.dynsym`, que se conservan.

Ese mismo cruce sirve para el análisis defensivo: si un binario tiene una entrada de la IAT que nunca se usa, o si una entrada se reescribe en tiempo de ejecución, ahí hay algo. La IAT es el punto donde un hook de usuario cambia el comportamiento de un proceso, y leerla es la mitad del trabajo de detectar ese hook.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué dirección salta la PLT de `atoi` tras resolverse?</summary>

La que está en &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;0x404010&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;, que el cargador rellena al resolver el símbolo.

</details>

## Paso 5 — Un breakpoint por dirección

```bash
r2 -q -d -e scr.color=0 -c "db 0x401146" -c "dc" -c "dr=" -c "q" calc 5 2>/dev/null | head -8
```

**Antes de ejecutarlo.** `0x401146` es la función que suma. ¿Qué vale `rbx` en ese momento y por qué no es cero?

**Qué deberías ver.**

```text
   rax 0x00000005           rbx 0xfffffffffffffffe   rcx 0x7ffe365d8b12
   rdx 0x00000000            r8 0x1999999999999999    r9 0x00000000
   r10 0x7d67303a4fe0       r11 0x7d67303a58e0       r12 0x00000000
   r13 0x7ffe365d83d0       r14 0x7d673044e000       r15 0x00403e00
   rsi 0x00000003           rdi 0x00000005           rsp 0x7ffe365d8268
   rbp 0x7ffe365d82a0       rip 0x00401146           rflags 0x00000293
```

`rdi=5`, `rsi=3`: los dos argumentos de `suma`. `rbx=0xfffffffffffffffe` es `-2`, el resultado de `resta(5, 7)`, que `main` guardó en `rbx` antes de llamar a `suma`. Y `rflags=0x293`: los flags están en un valor normal de ejecución, no después de una comparación concreta.

Ese valor de `rbx` es la prueba de que la llamada a `resta` ya ocurrió antes: el orden de las llamadas en `main` es `resta` y luego `suma`, como se vio en el listado de 06/01. Con solo los registros se reconstruye el estado de la ejecución.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué es el valor `-2` de `rbx` y en qué llamada se calculó?</summary>

El resultado de &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;resta(5,7)&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;; lo calculó la llamada a &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;resta&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt; en &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;0x4011d0&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;.

</details>

## Cómo se corrige

Cada respuesta se comprueba con la herramienta que la produjo, no con una solución escrita. Para el punto de entrada, se compara el `rdi` que carga `_start` con lo que dice `afl`; si no coinciden, se revisa el binario: puede haber una llamada intermedia o un `main` con firma especial. Para la cadena leída con `gdb`, se contrasta con `strings -t x` —que da el offset del fichero— y se convierten offset y dirección virtual con la base de la sección.

Para la referencia cruzada, `axt` da una sola línea; si dan dos o más, hay que mirar cada una: una cadena de formato puede usarse en varios sitios y `radare2` las lista todas. Para la IAT, `objdump -R` se contrasta con `readelf -r`; los dos leen las mismas tablas y deben coincidir en dirección y nombre. Y para el breakpoint, `dr=` se contrasta con lo que se espera: si `rdi` no es 5, la dirección del breakpoint no es la función que se cree.

La regla general es que ninguna de estas respuestas debe quedar como «lo dice la herramienta». Una dirección se comprueba leyendo memoria, una referencia se comprueba mirando la instrucción que la usa, y un breakpoint se comprueba mirando los registros y la pila. Esa doble comprobación es lo que distingue un análisis de una simple suposición.

## Lo que acabas de aprender

Las cinco preguntas de esta página son las que se repiten en todo análisis de un binario ajeno, y conviene tenerlas escritas para no olvidar ninguna: dónde empieza el programa, qué hay en una dirección, quién usa una cadena, dónde está la función importada y qué hay en los registros en un punto. Cada una tiene su herramienta y su comprobación, y todas se pueden hacer sin símbolos porque dependen de direcciones, secciones y registros, no de nombres ni de líneas de fuente.

Con eso, el módulo 06 queda cerrado en lo que se puede hacer con herramientas libres en Linux. Ghidra, x64dbg y WinDbg añadirán vistas y comodidades, pero las preguntas y las comprobaciones de fondo siguen siendo exactamente las mismas.

## Tabla de herramientas

| Pregunta | `gdb` | `objdump` | `radare2` | `readelf` |
|---|---|---|---|---|
| Dónde está `main` | `b *0x401170` | `_start` + `mov rdi` | `afl~main` | `Entry` |
| Qué hay en una dirección | `x/s 0x402004` | `-s` sobre `.rodata` | `ps @` | — |
| Quién usa una cadena | `b *` en la xref | `grep` en el listado | `axt @` | — |
| Dónde está una importada | `p &atoi` | `-R` / `-p` | `is~atoi` | `-r` |
| Dónde está el símbolo | `info address` | `nm` | `afl` | `-s` |
| Qué registros hay | `info registers` | — | `dr=` | — |

Cuatro herramientas distintas para las mismas preguntas: eso es exactamente lo que se busca en este módulo. Si una no está disponible o no muestra algo, las otras tres siguen ahí. En este curso se usan `gdb`, `objdump` y `readelf` porque están en cualquier Linux, y `radare2` porque añade análisis y renombrado. Saber cuál usar en cada momento es más útil que dominar una sola hasta el detalle.

## Ejercicios propuestos

1. Encuentra la dirección de `printf` en la GOT de `calc` y di a qué PLT corresponde.
2. Lee con `gdb` la cadena de `calc` en `0x402011` y compárala con `strings`.
3. Pon un breakpoint en `0x4011d0` (la llamada a `resta`) y mira `esi` antes de entrar.
4. Cuenta las referencias a `atoi` con `axt @ sym.imp.atoi`.
5. Haz el triaje de `calc_strip` en tres comandos y anota qué se pierde frente a `calc`.

## Soluciones

1. `0x404000`; la PLT que salta a esa entrada es la de `printf` en `0x401030`.
2. `0x402011: "%d %ld\n"`; `strings` la muestra igual, sin dirección.
3. `esi=7`: el segundo argumento de `resta` es la constante 7.
4. Una: `dbg.main 0x4011bb call sym.imp.atoi`.
5. `file` (stripped), `nm` (sin símbolos), `strings` (quedan las cadenas); se pierden nombres de funciones y líneas.

## Para profundizar

- [Triaje y flujo](01-flujo-de-trabajo.md) y [Flujo completo](06-flujo-completo.md).
- [radare2](05-radare2.md) para los comandos de análisis.
- Módulo 07 para usar estas herramientas en retos.

## Fuentes

- Salidas capturadas con radare2 5.9.8, GDB 16.3 y binutils sobre `labs/calc/calc` y `calc_strip`.
