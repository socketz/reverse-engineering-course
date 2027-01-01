# ABI Win64: cuatro registros, sombra y otro prólogo

**Nivel:** intermedio · **Duración:** 2 h · **Prerrequisitos:** 02/04

```text
   140001646: 41 b9 04 00 00 00  mov    r9d,0x4
   14000164c: 41 b8 03 00 00 00  mov    r8d,0x3
   140001652: ba 02 00 00 00     mov    edx,0x2
   140001657: b9 01 00 00 00     mov    ecx,0x1
   14000165c: e8 43 fe ff ff     call   1400014a4 <sum6>
```

La misma función `sum6` del capítulo anterior, compilada para Windows, usa **cuatro** registros y deja los argumentos quinto y sexto en memoria. El código no es intercambiable con Linux aunque el procesador sea el mismo. Esta página muestra la convención de Microsoft en un binario real y por qué un payload escrito para uno no funciona en el otro.

## Qué vas a saber hacer

- Compilar un ejecutable PE desde Linux con `mingw-w64`.
- Identificar los cuatro registros de argumento de Win64.
- Localizar el *shadow space* y los argumentos en pila.
- Explicar por qué el prólogo de Windows guarda `rdi` y `rsi`, que en SysV no se tocan.
- Decidir qué cambia en un payload según la plataforma.

## El artefacto

El mismo fuente del capítulo anterior, `labs/calc/args.c`, compilado con el compilador cruzado:

```bash
cd labs/calc
x86_64-w64-mingw32-gcc -O0 -g args.c -o args.exe
file args.exe
```

**Qué deberías ver.**

```text
args.exe: PE32+ executable (console) x86-64, for MS Windows, 18 sections
```

No se puede ejecutar aquí sin Wine, pero se puede **desensamblar** igual: el formato PE y las instrucciones están completos.

## Paso 1 — Los cuatro registros

```bash
objdump -d -M intel args.exe | sed -n '/<sum6>:/,/ret/p' | head -10
```

**Antes de ejecutarlo.** En Linux los argumentos llegan en `rdi`, `rsi`, `rdx`, `rcx`, `r8`, `r9`. ¿Qué esperas en Windows?

**Qué deberías ver.**

```text
00000001400014a4 <sum6>:
   1400014a4: 55                  push   rbp
   1400014a5: 48 89 e5            mov    rbp,rsp
   1400014a8: 89 4d 10            mov    DWORD PTR [rbp+0x10],ecx
   1400014ab: 89 55 18            mov    DWORD PTR [rbp+0x18],edx
   1400014ae: 44 89 45 20         mov    DWORD PTR [rbp+0x20],r8d
   1400014b2: 44 89 4d 28         mov    DWORD PTR [rbp+0x28],r9d
```

`ecx`, `edx`, `r8d`, `r9d`: cuatro registros, en ese orden. `rdi` y `rsi` no participan. Y los argumentos se guardan en el marco del **llamador** (`[rbp+0x10]`), no en el de la función: es el *home space*, la copia que el llamador debe haber reservado.

<details class="checkpoint">
<summary>Checkpoint: ¿En qué registro viaja el tercer argumento en Windows? ¿Y en Linux?</summary>

En &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;r8d&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt; en Windows; en &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;rdx&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt; en Linux.

</details>

## Paso 2 — El shadow space

```bash
objdump -d -M intel args.exe | grep -B6 "call.*<sum6>" | head -8
```

**Antes de ejecutarlo.** Si `sum6` guarda sus argumentos en `[rbp+0x10]`, alguien tiene que haber reservado esa memoria antes de la llamada. ¿Quién?

**Qué deberías ver.**

```text
   140001636: c7 44 24 28 06 00 00  mov    DWORD PTR [rsp+0x28],0x6
   14000163e: c7 44 24 20 05 00 00  mov    DWORD PTR [rsp+0x20],0x5
   140001646: 41 b9 04 00 00 00    mov    r9d,0x4
```

El llamador escribe los argumentos quinto y sexto en `[rsp+0x20]` y `[rsp+0x28]`, y antes ha reservado esos 32 bytes. Ese bloque es el **shadow space** (o *home space*): cuatro huecos de 8 bytes que el llamador reserva siempre, aunque la función no los use, para que pueda volcar sus cuatro argumentos de registro si le conviene.

En SysV no existe: si una función necesita guardar sus argumentos, los mete en su propio marco. En Win64 el hueco ya está pagado por el llamador.

<details class="checkpoint">
<summary>Checkpoint: ¿Cuántos bytes reserva el llamador para el shadow space y para qué sirven exactamente?</summary>

32 bytes, cuatro huecos de 8, para que la función pueda volcar &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;rcx&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;, &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;rdx&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;, &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;r8&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt; y &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;r9&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt; si los necesita.

</details>

## Paso 3 — El séptimo y el octavo

```bash
objdump -d -M intel args.exe | grep -B12 "call.*<sum8>" | head -12
```

**Antes de ejecutarlo.** Con cuatro registros y ocho argumentos, ¿dónde quedan los cuatro últimos?

**Qué deberías ver.**

```text
   1400015f9: c7 44 24 38 08 00 00  mov    DWORD PTR [rsp+0x38],0x8
   140001601: c7 44 24 30 07 00 00  mov    DWORD PTR [rsp+0x30],0x7
   140001609: c7 44 24 28 06 00 00  mov    DWORD PTR [rsp+0x28],0x6
   140001611: c7 44 24 20 05 00 00  mov    DWORD PTR [rsp+0x20],0x5
```

Los argumentos 5 a 8 van en `[rsp+0x20]`, `[rsp+0x28]`, `[rsp+0x30]` y `[rsp+0x38]`: los dos primeros ocupan el shadow space y los otros dos, la pila de argumentos. En SysV, el quinto y el sexto irían en `r8` y `r9`, y solo el séptimo y el octavo acabarían en pila.

<details class="checkpoint">
<summary>Checkpoint: ¿Cuál es el primer argumento que, en Windows, va a la pila?</summary>

El quinto: los cuatro primeros van en registros.

</details>

## Paso 4 — Un prólogo distinto

```bash
objdump -d -M intel args.exe | sed -n '/<main>:/,+8p'
```

**Antes de ejecutarlo.** En Linux, `main` guardaba `rbx`, `r12` y `r13`. ¿Qué esperas aquí?

**Qué deberías ver.**

```text
00000001400015cf <main>:
   1400015cf: 55                  push   rbp
   1400015d0: 57                  push   rdi
   1400015d1: 56                  push   rsi
   1400015d2: 53                  push   rbx
   1400015d3: 48 83 ec 48         sub    rsp,0x48
   1400015d7: 48 8d 6c 24 40      lea    rbp,[rsp+0x40]
   1400015dc: e8 5f 01 00 00      call   140001740 <__main>
```

Guarda `rdi` y `rsi`, que en SysV son *caller-saved* y no hace falta preservar. En Win64 son **callee-saved**, igual que `rbx`, `rbp`, `r12`–`r15`. Cambia la lista, no la idea.

También aparece `call __main`, una inicialización del runtime de MSVC que en Linux no existe. Y el marco se construye con `lea rbp,[rsp+0x40]` en lugar de `mov rbp,rsp`, porque el compilador reservó espacio antes de fijar el puntero.

<details class="checkpoint">
<summary>Checkpoint: Si un payload para Windows usa `rsi` para guardar un valor entre llamadas, ¿qué debe hacer antes y después?</summary>

Guardarlo en la pila o en otro registro callee-saved antes de llamar, y restaurarlo después.

</details>

## Paso 5 — El formato también cambia

El ejecutable no solo cambia de convención: cambia de formato y de bibliotecas.

```bash
objdump -p args.exe | sed -n '/DLL Name/p'
readelf -d ./calc | grep NEEDED
```

**Antes de ejecutarlo.** Un PE no enlaza contra `libc.so.6`. ¿Qué esperas encontrar?

**Qué deberías ver.**

```text
DLL Name: KERNEL32.dll
DLL Name: msvcrt.dll
 0x0000000000000001 (NEEDED)             Shared library: [libc.so.6]
```

`KERNEL32.dll` y `msvcrt.dll` frente a `libc.so.6`. Esa diferencia es la que hace que un payload con `syscall` y número 1 (write) funcione en Linux y no en Windows: el servicio no existe con ese número, y la forma de pedirlo es una llamada a `ntdll` o a la API Win32.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué dos bibliotecas aparecen en el PE y cuál es su equivalente Linux?</summary>

No funciona: la llamada usa otra tabla de servicios y otra convención.

</details>

## Lo que implica para un payload

Un payload escrito para Linux usa `syscall` con números de SysV (`write` = 1). En Windows no hay `syscall` con esos números: hay llamadas a `ntdll` o a la API Win32, con otra convención y otra tabla.

Además, el payload que llama a una función del sistema debe respetar el shadow space y los registros callee-saved de la plataforma. Un bloque de bytes copiado de un exploit de Linux no funciona en Windows aunque las instrucciones sean válidas: falla en la primera llamada.

Por eso los payloads reales se escriben por plataforma y por arquitectura, y por eso el mismo C genera dos binarios distintos.

En Windows, además, los números de servicio de `ntdll` cambian entre versiones. Un payload que los lleva escritos funciona en una build y falla en la siguiente. La solución habitual es no llevarlos: recorrer la lista de módulos cargados del proceso (**PEB walking**), encontrar la dirección de la función y llamarla. Es el equivalente a resolver símbolos en tiempo de ejecución, sin enlazador.

Ese recorrido se hace con estructuras del sistema, no con llamadas: se lee el PEB desde `gs:[0x60]`, se sigue la lista de módulos y se comparan nombres. Es la razón por la que un payload de Windows suele ser más largo que uno de Linux, que se conforma con un `syscall` y un número.

La tercera diferencia está en los registros. Un payload que llama a una función de Windows debe preservar `rdi` y `rsi`, porque son callee-saved en esa plataforma; el mismo código en Linux puede usarlos libremente. Un payload que guarda un valor en `rsi` y llama a `printf` funciona en Linux y corrompe estado en Windows.

## Tabla comparativa

| Aspecto | SysV (Linux) | Win64 |
|---|---|---|
| Registros de argumento | `rdi`, `rsi`, `rdx`, `rcx`, `r8`, `r9` | `rcx`, `rdx`, `r8`, `r9` |
| Shadow space | No | 32 bytes, siempre |
| 5.º argumento | `r8` | `[rsp+0x20]` |
| Callee-saved | `rbx`, `rbp`, `r12`–`r15` | `rbx`, `rbp`, `rdi`, `rsi`, `r12`–`r15` |
| Retorno entero | `rax` | `rax` |
| Alineación antes de `call` | 16 | 16 |

La alineación coincide; casi todo lo demás no. Merece la pena fijarse en dos filas: el shadow space no existe en Linux, y `rdi`/`rsi` cambian de bando. Cualquiera de las dos basta para que un payload copiado de un exploit de Linux falle en Windows en la primera llamada.

La tabla también sirve para leer un listado ajeno: si los argumentos aparecen en `ecx` y `edx`, es Windows; si aparecen en `edi` y `esi`, es Linux. No hace falta mirar la extensión del fichero ni el formato.

## Lo que acabas de aprender

Windows usa cuatro registros de argumento y exige que el llamador reserve 32 bytes de shadow space, donde pueden vivir los argumentos 5 y 6. El prólogo preserva `rdi` y `rsi`, que en Linux son desechables, y arranca con `__main`.

Reconocer la convención en un listado es lo que permite saber si un binario es de Windows o de Linux sin mirar la extensión, y por qué un payload no es portable entre ambos.

Queda un detalle que se pasa por alto con frecuencia: el shadow space debe existir también cuando la función no usa sus argumentos, porque el llamador no sabe qué hará el destinatario. Un payload que llama a una función de Windows sin haber reservado esos 32 bytes puede funcionar por casualidad y fallar cuando la función cambie de versión.

## Ejercicios

1. Compila `sum8` con `-O2` y comprueba si el shadow space sigue reservándose.
2. Escribe una función de tres argumentos y localiza dónde guarda el llamador el cuarto hueco del shadow space.
3. Compara el tamaño del binario PE con el ELF equivalente y explica la diferencia de secciones.

## Para profundizar

- Microsoft Learn, «x64 calling convention»: https://learn.microsoft.com/en-us/cpp/build/x64-calling-convention
- Microsoft Learn, «x64 software conventions» (shadow space y registros).
- System V ABI, §3.2, para contrastar.

## Fuentes

- Microsoft, *x64 calling convention* y *x64 software conventions*, documentación pública.
- Salidas capturadas con `x86_64-w64-mingw32-gcc` 14.2 y binutils 2.44 sobre `labs/calc/args.c`.
