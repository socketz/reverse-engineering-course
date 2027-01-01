# WinDbg: símbolos, breakpoints y `!analyze`

**Nivel:** intermedio · **Duración:** 3 h · **Prerrequisitos:** 06/01, 06/03

> **Aviso — página pendiente de verificar en tu VM.** WinDbg solo existe para Windows y no se puede ejecutar en el contenedor donde se escribió esta página. Los comandos son los de la documentación oficial y las direcciones que se citan son las reales de `labs/calc/calc.exe` (leídas con `objdump` y `nm`); las salidas que debes anotar son una **plantilla**, no una captura.

```text
$ x86_64-w64-mingw32-objdump -p labs/calc/calc.exe | grep -E "ImageBase|AddressOfEntryPoint"
ImageBase		0000000140000000
AddressOfEntryPoint	00000000000013f0
$ x86_64-w64-mingw32-nm labs/calc/calc.exe | grep -E " (suma|resta|main)$"
000000014000150d T main
00000001400014fb t resta
00000001400014e7 t suma
```

WinDbg es el depurador de Microsoft: el mismo que se usa para volcados de kernel y de usuario. Esta página lo usa en modo usuario sobre `calc.exe`, con símbolos, breakpoints y el comando `!analyze -v` sobre un volcado, y anota lo que hay que verificar en tu VM con las direcciones reales del binario.

Esa diferencia entre depurador de usuario y de kernel es solo de configuración: WinDbg es el mismo programa, y el módulo 12 lo usa para volcados de kernel con `!analyze -v` y `lm`.

## Qué vas a saber hacer

- Abrir un ejecutable y un volcado con WinDbg.
- Cargar símbolos y comprobar que se resuelven.
- Poner un breakpoint por símbolo y leer registros.
- Ver la pila y seguir una llamada.
- Interpretar `!analyze -v` y `lm`.

Ese servidor de símbolos de Microsoft es público y se usa para módulos del sistema; para un binario propio basta la carpeta donde se generó el PDB al compilarlo con los símbolos de depuración.

## Paso 1 — Abrir el ejecutable con símbolos

```text
windbg.exe C:\ruta\calc.exe
# o desde WinDbg: File -> Open Executable
```

**Antes de ejecutarlo.** WinDbg arranca el proceso suspendido y se queda en la línea de comandos. ¿Qué símbolos esperas que resuelva?

**Qué deberías ver.** Plantilla a rellenar en tu VM:

```text
0:000> lm
start             end                 module name
00007ff6`...      00007ff6`...        calc       (deferred)
...
0:000> x calc!*
000000014000150d calc!main
00000001400014e7 calc!suma
00000001400014fb calc!resta
```

`lm` lista los módulos cargados; `x calc!*` busca símbolos del módulo `calc`. Si salen `main`, `suma` y `resta`, los símbolos están cargados (el binario se compiló con `-g`).

Si `x` no encuentra nada, hay que añadir la ruta de símbolos:

```text
.sympath srv*C:\symbols*https://msdl.microsoft.com/download/symbols
.reload
```

Esa carga de símbolos es la primera diferencia práctica con x64dbg: WinDbg depende de `.sympath` para saber dónde buscar los PDB, y sin esa ruta un binario propio de MinGW puede quedarse sin nombres.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué comando lista los módulos cargados y cuál busca símbolos de un módulo?</summary>

<code>lm</code> lista módulos; <code>x calc!*</code> busca símbolos.

</details>

Ese orden —símbolo primero, dirección después— es el que se recomienda en cualquier depurador: el nombre documenta la intención y la dirección sirve para comprobarla.

## Paso 2 — Breakpoint por símbolo

```text
0:000> bp calc!suma
0:000> g
```

**Antes de ejecutarlo.** `bp calc!suma` pone un breakpoint en la función por nombre. ¿Qué muestra WinDbg al parar?

**Qué deberías ver.** Plantilla:

```text
Breakpoint 0 hit
calc!suma:
00000001400014e7 55              push    rbp
0:000> r
rcx=000000000000000a rdx=0000000000000003
```

El breakpoint para antes de ejecutar la primera instrucción de `suma` (`push rbp`). `r` muestra los registros: `rcx` con `n` y `rdx` con 3, igual que en x64dbg.

Si el breakpoint no salta, el proceso puede haber terminado; se reinicia con `g` o se abre de nuevo.

Ese `bp calc!suma` es preferible a `bp 0x1400014e7` en un informe: el nombre sobrevive a un reanálisis y se lee mejor en el informe, y la dirección se puede comprobar con `nm` sin abrir el depurador.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué instrucción se ejecuta justo después de parar en <code>calc!suma</code> y qué registros llevan los argumentos?</summary>

<code>push rbp</code>; los argumentos van en <code>rcx</code> y <code>rdx</code>.

</details>

Esa combinación de `k` y `dq rsp` es la forma de ganar contexto cuando el fallo no está donde se para el depurador sino unas llamadas más arriba.

## Paso 3 — Pila y llamada

```text
0:000> k
0:000> dq rsp L4
```

**Antes de ejecutarlo.** `k` muestra la pila de llamadas y `dq rsp L4` las cuatro primeras qwords de la pila. ¿Qué debe aparecer?

**Qué deberías ver.** Plantilla:

```text
0:000> k
Child-SP          RetAddr           Call Site
000000...`...     0000000140001591 calc!suma
000000...`...     00000001400015... calc!main
0:000> dq rsp L4
000000...`...  0000000140001591  ...
```

La dirección de retorno `0x140001591` es la instrucción siguiente a aquel `call` de `main` y coincide con la que se anota en la página de x64dbg. `k` la muestra como `RetAddr`.

Esa coincidencia entre `k`, `dq rsp` y el desensamblado es la comprobación de que se está en el marco correcto.

Esa pila es la misma que se lee en x64dbg con la ventana Stack y en GDB con `bt`; aquí se ve en texto y se puede copiar tal cual al informe.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué comando muestra la pila de llamadas y qué dirección debe aparecer como retorno de <code>suma</code>?</summary>

<code>k</code>; como retorno de <code>suma</code> debe aparecer <code>0x140001591</code>.

</details>

Esa comprobación de la pila es la que confirma que el breakpoint está en la llamada correcta y no en otra función con el mismo nombre en otro módulo.

## Paso 4 — Un volcado y `!analyze -v`

```text
# con el proceso en marcha o tras un crash:
.dump /ma C:\temp\calc.dmp
# abrir el volcado:
windbg -z C:\temp\calc.dmp
0:000> !analyze -v
```

**Antes de ejecutarlo.** `!analyze -v` es el analizador automático de WinDbg. ¿Qué información da sobre un volcado?

**Qué deberías ver.** Plantilla:

```text
0:000> !analyze -v
*******************************************************************************
*                        Exception Analysis                                   *
*******************************************************************************
EXCEPTION_CODE: (NTSTATUS) 0xc0000005 - Access violation
...
MODULE_NAME: calc
IMAGE_NAME:  calc.exe
...
STACK_TEXT:
...
```

`!analyze -v` resume la excepción, el módulo culpable y la pila. Para un volcado de usuario es el primer comando; para un bugcheck de kernel, también.

En un binario propio sin fallo, el volcado se puede forzar con `.dump` y analizar igual: lo que se aprende es el formato de la salida.

Ese `!analyze -v` es el comando que se usa en soporte técnico y en análisis de crash dumps de cualquier producto; aprender a leerlo es trasladable a cualquier sistema Windows.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué dos datos da <code>!analyze -v</code> que no están en <code>lm</code>?</summary>

La excepción (código y descripción) y el módulo culpable con la pila.

</details>

Ese análisis de volcados es la aplicación más común de WinDbg en soporte: un cliente manda un `.dmp` y con `!analyze -v` se ve la excepción y el módulo.

## Paso 5 — Modificar memoria y registrar

```text
0:000> r eax=63
0:000> t
0:000> ? eax
```

**Antes de ejecutarlo.** `r eax=63` cambia el registro; `t` ejecuta una instrucción; `? eax` evalúa el valor. ¿Qué se anota?

**Qué deberías ver.** Plantilla:

```text
0:000> r eax=63
0:000> t
0:000> ? eax
Evaluate expression: 99 = 00000000`00000063
```

Ese cambio es en memoria y se pierde al cerrar, como en x64dbg. Lo que se anota es el registro, el valor original, el nuevo y el motivo, con la dirección de la instrucción.

WinDbg no tiene un botón de «exportar parche» como x64dbg; para conservar el cambio se usa un script o se edita el PE con otra herramienta.

Ese cambio de registro se pierde al salir, igual que en x64dbg; para conservarlo se edita el PE o se usa un script que lo aplique al arrancar.

<details class="checkpoint">
<summary>Checkpoint: ¿Cómo se cambia un registro en WinDbg y qué comando evalúa su valor?</summary>

<code>r eax=63</code>; <code>? eax</code> evalúa el valor.

</details>

Ese cambio en memoria es útil para probar una hipótesis en un volcado sin volver a ejecutar el programa, que es la mitad del trabajo con fallos intermitentes.

## Paso 6 — Automatizar con un script

```text
0:000> .scriptload C:\scripts\listar.js
0:000> !listar
```

**Antes de ejecutarlo.** WinDbg acepta scripts en JavaScript (`dx`/`host.namespace`) y en el lenguaje de comandos. ¿Qué ventaja tiene frente a escribir comandos a mano?

**Qué deberías ver.** Plantilla:

```text
0:000> .scriptload C:\scripts\listar.js
0:000> !listar
main 000000014000150d
suma 00000001400014e7
resta 00000001400014fb
```

Un script repite exactamente la misma secuencia sobre muchos procesos o volcados y deja una salida estable para poder comparar. Es el equivalente exacto de `analyzeHeadless` en Ghidra y de los scripts de x64dbg.

Para el análisis de volcados de kernel, el módulo 12 usa WinDbg con `!analyze -v`, `lm` y `k`; aquí solo se practica el modo usuario.

Ese script es lo que convierte WinDbg en herramienta de automatización: la misma secuencia sobre cien volcados y una salida comparable.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué hace <code>.scriptload</code> y para qué sirve un script en un análisis repetitivo?</summary>

Carga un script de WinDbg; sirve para repetir la misma secuencia con salida estable.

</details>

## Cómo se corrige

La página se da por verificada en tu VM cuando se anotan cinco cosas: `x calc!*` resuelve `main`, `suma` y `resta`; `bp calc!suma` para en `0x1400014e7`; `rcx` y `rdx` valen `n` y 3; `k` muestra `0x140001591` como retorno; y `!analyze -v` sobre un volcado da excepción, módulo y pila.

Si los símbolos no resuelven, falta `.sympath` o `.reload`; si el breakpoint no salta, el proceso ya terminó.

Esa forma de anotar los comandos y sus salidas hace que las tres páginas de herramientas de usuario (Ghidra, x64dbg y WinDbg) se puedan comparar lado a lado aunque cada una use ventanas o comandos distintos.

## Lo que acabas de aprender

WinDbg abre ejecutables y volcados, carga símbolos con `.sympath`/`.reload`, pone breakpoints por símbolo (`bp calc!suma`), muestra registros (`r`), pila (`k`, `dq rsp`) y analiza excepciones con `!analyze -v`.

Los comandos son distintos de x64dbg, pero el método es el mismo: parar, leer, comparar con el desensamblado y anotar.

## Ejercicios

1. Abre `calc.exe`, pon `bp calc!resta` y anota `rcx`/`rdx`.
2. Genera un volcado con `.dump /ma` y ejecuta `!analyze -v`.
3. Carga un script que liste los símbolos de `calc` y compáralo con `nm`.

## Para profundizar

- [x64dbg](03-x64dbg.md), [Ghidra](02-ghidra.md) y [el formato PE](../01-binarios/06-pe.md).
- Documentación de WinDbg y de `!analyze`.

## Fuentes

- Comandos de WinDbg de la documentación oficial; **pendiente de verificar en la VM del lector**.
- Direcciones de `suma`, `resta` y `main` leídas de `labs/calc/calc.exe` con `x86_64-w64-mingw32-nm` y `objdump` (binutils 2.44).
- Contenido original del curso bajo CC BY-NC-SA 4.0.
