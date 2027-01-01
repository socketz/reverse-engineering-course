# radare2: análisis, referencias y depuración desde la terminal

**Nivel:** intermedio · **Duración:** 4 h · **Prerrequisitos:** 06/01, 06/06

```text
$ r2 -q -c "aaa; afl~main" calc
0x00401170    4    150 dbg.main
$ r2 -q -c "aaa; pdf @ main" calc | sed -n '5,7p'
│ 0x00401170  55       push rbp        ; calc.c:7 int main(int argc, char **argv) {
│ 0x00401171  4889e5   mov rbp, rsp
│ 0x00401174  53       push rbx
```

`radare2` hace en la terminal lo que un analista hace a mano en 06/06: encontrar funciones, darles nombre, marcar las referencias y mostrar el listado con anotaciones. Esta página recorre los comandos sobre `calc` y sobre `calc_strip`, y compara los resultados: con símbolos aparecen los nombres, sin ellos aparecen `fcn.00401146`.

## Qué vas a saber hacer

- Analizar un binario en `radare2` con `aaa` y listar funciones con `afl`.
- Leer el listado anotado con `pdf` y las referencias con `axt`.
- Ver la diferencia entre un binario con símbolos y uno `stripped`.
- Poner breakpoints y leer registros con `db`, `dc` y `dr=`.
- Saber qué comando de `r2` sustituye a cada uno de `gdb` y `objdump`.

## El artefacto

Los mismos `labs/calc/calc` y `labs/calc/calc_strip` de 06/06. `radare2` se instaló con `scripts/dev-env.sh`; la versión en el contenedor es 5.9.8.

```bash
cd labs/calc
r2 -q -c "aaa; afl" calc | head -12
```

Salida:

```text
0x00401030    1      6 sym.imp.printf
0x00401040    1      6 sym.imp.fprintf
0x00401050    1      6 sym.imp.atoi
0x00401060    1     33 entry0
0x004010a0    4     31 sym.deregister_tm_clones
0x004010d0    4     49 sym.register_tm_clones
0x00401110    3     32 entry.fini0
0x00401140    1      6 entry.init0
0x00401146    1     20 dbg.suma
0x0040115a    1     22 dbg.resta
0x00401208    1      9 sym._fini
```

## Paso 1 — `aaa` y `afl`: encontrar funciones

```bash
r2 -q -c "aaa; afl~main" calc
```

**Antes de ejecutarlo.** `aaa` analiza el binario y `afl` lista las funciones. ¿Qué nombres aparecen para `main`, `suma` y `resta`?

**Qué deberías ver.**

```text
0x00401170    4    150 dbg.main
```

`dbg.main`: `radare2` ha tomado el nombre de la tabla de símbolos (`main`) y le ha añadido el prefijo `dbg.` porque detectó que es una función con información de depuración (DWARF). Las otras dos aparecen como `dbg.suma` y `dbg.resta`. Si el binario no tuviera símbolos, aparecerían como `fcn.00401170`, `fcn.00401146` y `fcn.0040115a`.

La columna de números es: dirección, tamaño en bytes y número de bloques básicos. `afl` es la lista de funciones; `afl~main` filtra por la palabra.

`aaa` es el nivel de análisis más completo: busca llamadas, referencias, variables locales y tipos. Tarda más en un binario grande. Para un primer vistazo se usa `aa` (más rápido) o `aaa` si el binario es pequeño como este. El resultado se puede guardar con `Ps` o `w` sobre un proyecto, de modo que el siguiente arranque no repita el análisis.

`radare2` tiene además un modo visual (`V`), paneles (`v`), y un modo «curses» con tres ventanas. En una sesión interactiva se usan; en los ejemplos de esta página se usan los comandos en línea para que la salida sea reproducible y se pueda pegar en un informe.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué prefijo usa `radare2` para una función con nombre de DWARF y qué prefijo usa sin nombres?</summary>

<code>dbg.</code> con nombres de DWARF y <code>fcn.&lt;dirección&gt;</code> sin ellos.

</details>

## Paso 2 — `pdf`: el listado anotado

```bash
r2 -q -c "aaa; pdf @ main" calc | sed -n '1,14p'
```

**Antes de ejecutarlo.** `pdf` es «print disassembly function». ¿Qué añade al listado de `objdump`?

**Qué deberías ver.**

```text
            ;-- main:
            ; ICOD XREF from entry0 @ 0x401074(r)
┌ 150: int dbg.main (signed int64_t argc, char **argv);
│ `- args(rdi, rsi) vars(4:sp[0x10..0x38])
│           0x00401170      55             push rbp                    ; calc.c:7int main(int argc, char **argv) { ...
│           0x00401171      4889e5         mov rbp, rsp
│           0x00401174      53             push rbx
│           0x00401175      4883ec28       sub rsp, 0x28
│           0x00401179      897ddc         mov dword [var_24h], edi    ; argc
│           0x0040117c      488975d0       mov qword [str], rsi        ; argv
│           0x00401180      837ddc01       cmp dword [var_24h], 1      ; calc.c:8    if (argc < 2) {
│       ┌─< 0x00401184      7f27           jg 0x4011ad
```

Con DWARF, `pdf` anota el nombre de la variable (`argc`, `argv`, `var_24h`) y la línea de fuente. También dibuja las ramas (`┌─<`) y muestra la firma de la función con los registros de argumentos. Es como un descompilador muy leve: sigue siendo ensamblador, pero con los tipos que dejó el compilador.

Sin DWARF, `pdf` sigue dibujando bloques y mostrando las instrucciones, pero las variables salen como `var_8h` y no hay línea de fuente. La estructura del control de flujo se mantiene.

<details class="checkpoint">
<summary>Checkpoint: ¿De dónde saca `pdf` los nombres `argc` y `argv`?</summary>

De la información de depuración (DWARF) del binario.

</details>

## Paso 3 — `axt`: referencias cruzadas

```bash
r2 -q -c "aaa; axt @ 0x402004; izz~rodata" calc
```

**Antes de ejecutarlo.** `0x402004` es la cadena `"uso: %s <n>\n"`. ¿Quién la usa?

**Qué deberías ver.**

```text
dbg.main 0x401194 [STRN:r--] mov esi, str.uso:__s__n__n
11  0x00002004 0x00402004 12  13   .rodata         ascii uso: %s <n>\n
12  0x00002011 0x00402011 7   8    .rodata         ascii %d %ld\n
```

`axt` da la referencia cruzada: `main` en `0x401194` carga esa cadena en `esi`, que es el segundo argumento de `fprintf`. `izz` lista las cadenas de las secciones de datos, con su dirección virtual, longitud y sección.

Ese comando es el sustituto de buscar a mano una dirección en el listado. Para encontrar quién usa una función importada, `axt @ sym.imp.atoi`; para una cadena concreta, `axt @ 0x402004`. Y `axt` también sirve para las llamadas: `axt @ dbg.suma` lista los lugares que la llaman.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué hace `axt @ 0x402004` y qué información da la línea que devuelve?</summary>

Da las referencias a esa dirección; la línea muestra la función, la dirección de la instrucción y la operación que la usa.

</details>

## Paso 4 — El mismo análisis sin símbolos

```bash
r2 -q -c "aaa; afl~4011" calc_strip
```

**Antes de ejecutarlo.** `calc_strip` no tiene tabla de símbolos. ¿Qué nombres pone `radare2`?

**Qué deberías ver.**

```text
0x00401170    4    150 main
0x00401140    5     55 entry.init0
0x00401110    3     32 entry.fini0
0x0040115a    1     22 fcn.0040115a
0x00401146    1     20 fcn.00401146
```

`main` sigue con nombre porque `radare2` lo deduce por la referencia desde `entry0`, no porque esté en la tabla. Las otras dos quedan como `fcn.00401146` y `fcn.0040115a`: nombres generados a partir de la dirección. Ahí es donde se aplica lo de 06/06: mirar el contenido (`add eax,edx` y `sub rax,...`) y renombrar.

En `radare2` se renombra con `afn suma @ 0x401146`. A partir de ahí, `pdf @ suma` y las referencias usan el nombre nuevo, y el análisis se vuelve legible. Es la versión de la tabla de reconstrucción en forma de comando.

<details class="checkpoint">
<summary>Checkpoint: ¿Cómo deduce `radare2` que `0x401170` es `main` en un binario stripped?</summary>

Por la llamada desde &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;entry0&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;, que &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;radare2&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt; sigue al analizar.

</details>

## Paso 5 — Depuración en `radare2`

```bash
r2 -q -d -e scr.color=0 -c "db 0x401146" -c "dc" -c "dr=" -c "q" calc 5 2>/dev/null | head -8
```

**Antes de ejecutarlo.** `db` pone un breakpoint por dirección, `dc` continúa, `dr=` muestra todos los registros. ¿Qué vale `rdi` al parar en `suma`?

**Qué deberías ver.**

```text
   rax 0x00000005           rbx 0xfffffffffffffffe   rcx 0x7ffe365d8b12
   rdx 0x00000000            r8 0x1999999999999999    r9 0x00000000
   ...
   rsi 0x00000003           rdi 0x00000005           rsp 0x7ffe365d8268
   rbp 0x7ffe365d82a0       rip 0x00401146           rflags 0x00000293
```

`rdi=5` y `rsi=3`, los argumentos de `suma`. Y `rbx=0xfffffffffffffffe`: `-2`, el resultado de `resta` que `main` ya había calculado (la llamada a `resta` ocurre antes que la de `suma`). `rip=0x401146` es el breakpoint.

El flujo es el mismo que con `gdb`: `db` ↔ `b *`, `dc` ↔ `continue`, `dr=` ↔ `info registers`, `pd 2` ↔ `x/2i $pc`. La diferencia es que `radare2` integra el análisis y el depurador en un solo programa y su salida está pensada para la terminal.

Además de `db`/`dc`, `radare2` permite ejecutar hasta una dirección (`dcu 0x401170`), listar los breakpoints (`dbl`), modificarlos y borrarlos (`db-`), y ver el mapa de memoria (`dm`). Ese `dm` es el equivalente a `/proc/<pid>/maps` dentro del depurador: muestra qué regiones hay, con qué permisos y en qué rango de direcciones, lo que sirve para decidir si una página es escribible o ejecutable antes de parchear.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué comando de `r2` equivale a `b *dirección` de `gdb`?</summary>

<code>db 0x401146</code>.

</details>

## Paso 6 — La tabla de equivalencias

```bash
r2 -q -c "aaa; pdf @ dbg.suma" calc | head -6
```

**Antes de ejecutarlo.** Después de ver los dos flujos, ¿qué comando de `r2` sustituye a cada movimiento de `gdb` y `objdump`?

**Qué deberías ver.**

```text
            ;-- suma:
            ; CALL XREF from dbg.main @ 0x4011e2(x)
┌ 20: dbg.suma (int64_t arg1, int64_t arg2);
│ `- args(rdi, rsi) vars(2:sp[0xc..0x10])
│           0x00401146      55             push rbp
```

La tabla de equivalencias que se usa en la práctica:

| Tarea | `gdb` / `objdump` | `radare2` |
|---|---|---|
| Listar funciones | `nm` | `afl` |
| Desensamblar una función | `objdump -d` + filtrar | `pdf @ función` |
| Ver quién referencia una cadena o función | `objdump -d` + `grep` | `axt @ dirección` |
| Poner un breakpoint | `b *0x401146` | `db 0x401146` |
| Continuar | `c` | `dc` |
| Leer registros | `info registers` | `dr=` |
| Leer memoria | `x/4gx` | `pxq 32` |
| Buscar una cadena | `strings` | `izz~palabra` |
| Renombrar | — | `afn nombre @ dirección` |

La ventaja de `r2` es que todo vive en un mismo espacio de trabajo: al renombrar una función, las referencias cambian también. La de `gdb`/`objdump` es que son herramientas estándar y su comportamiento es más fácil de conseguir en cualquier máquina. Saber las dos es lo práctico: se usa una u otra según lo que se tenga.

Un detalle que se aprende con la práctica: `pdf` en un binario sin símbolos sigue mostrando los comentarios de librería (`sym.imp.atoi`), porque las importaciones viven en `.dynsym`. Lo que desaparece es todo lo local: nombres de función propios, líneas de fuente y nombres de variables. Por eso el análisis de un stripped empieza igual —con las llamadas a libc— y se complica solo en las funciones propias.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué comando lista las cadenas con su dirección?</summary>

<code>izz</code>.

</details>

## Lo que acabas de aprender

`radare2` hace el triaje, el análisis y la depuración en un solo programa. `aaa` analiza, `afl` lista funciones, `pdf` muestra una función anotada, `axt` da las referencias, `izz` las cadenas, `db`/`dc`/`dr=` depuran. Con símbolos usa los nombres de DWARF; sin ellos inventa `fcn.<dirección>` y `main` por referencia desde `entry0`.

El flujo de 06/06 se mantiene: encontrar, renombrar con evidencia, verificar. La diferencia es que aquí se hace con comandos que se pueden repetir y con un espacio de trabajo que conserva los nombres mientras se analiza.

## Ejercicios

1. Renombra `fcn.0040115a` a `resta` en `calc_strip` y comprueba que `pdf @ resta` funciona.
2. Encuentra con `axt` quién referencia `atoi` y en qué dirección.
3. Ejecuta `pdf @ main` en `calc_strip` y compara con `calc`: ¿qué se pierde?

## Para profundizar

- Documentación de radare2 (`radare2 -h`, `?` dentro de `r2`).
- [Flujo completo](06-flujo-completo.md) para el caso sin símbolos.
- `man 1 objdump`, `man 1 gdb`.

## Fuentes

- Salidas capturadas con radare2 5.9.8 sobre `labs/calc/calc` y `labs/calc/calc_strip`.
- Documentación oficial de radare2.
