# Carga de binarios: el cargador, `LD_DEBUG` y `LD_PRELOAD`

**Nivel:** intermedio · **Duración:** 3 h · **Prerrequisitos:** 04/04, 01/05

```text
$ ldd ./calc
	linux-vdso.so.1 (0x00007ffce77f9000)
	libc.so.6 => /lib/x86_64-linux-gnu/libc.so.6 (0x00007066b1931000)
	/lib64/ld-linux-x86-64.so.2 (0x00007066b1b30000)
$ LD_PRELOAD=./hook.so ./calc 5
[hook] atoi("5")
8 -2
```

`calc` no incluye la libc: la pide por nombre. El cargador la busca, la mapea y rellena la GOT. Esta página sigue ese proceso con `LD_DEBUG`, lo intercepta con `LD_PRELOAD` y explica por qué la interposición funciona para `atoi` y no para el `write` que hace `printf` por dentro.

## Qué vas a saber hacer

- Leer las dependencias de un binario con `readelf -d` y `ldd`.
- Seguir la búsqueda y el enlazado de símbolos con `LD_DEBUG`.
- Escribir una biblioteca que intercepta una función con `LD_PRELOAD` y `RTLD_NEXT`.
- Explicar por qué algunas llamadas no se pueden interceptar.
- Reconocer `RELRO` parcial y total y su relación con el enlazado perezoso.

## El artefacto

`labs/calc/hook.c` intercepta `atoi` y se convierte en `hook.so`, que se carga antes que la libc.

```bash
cd labs/calc
./calc 5
gcc -shared -fPIC -O0 -g -Wall hook.c -o hook.so -ldl
LD_PRELOAD=./hook.so ./calc 5
```

Salida:

```text
8 -2
[hook] atoi("5")
8 -2
```

El fuente del hook está en [assets/codigo/hook.c](../assets/codigo/hook.c), y el del intento con `write` en [hook_write.c](../assets/codigo/hook_write.c).

## Paso 1 — De qué depende un binario

```bash
readelf -d ./calc | grep NEEDED
ldd ./calc
```

**Antes de ejecutarlo.** `calc` llama a `printf` y `atoi`. ¿Dónde está su código y qué nombre pide el ejecutable?

**Qué deberías ver.**

```text
0x0000000000000001 (NEEDED)             Shared library: [libc.so.6]
	linux-vdso.so.1 (0x00007ffce77f9000)
	libc.so.6 => /lib/x86_64-linux-gnu/libc.so.6 (0x00007066b1931000)
	/lib64/ld-linux-x86-64.so.2 (0x00007066b1b30000)
```

`NEEDED` solo dice `libc.so.6`: un nombre, no una ruta. `ldd` resuelve ese nombre en este sistema y muestra que aparece `linux-vdso.so.1` (la página que el kernel mapea para funciones como `clock_gettime`) y el propio cargador `ld-linux-x86-64.so.2`, que también es un binario ELF.

Ese `ld-linux` es quien hace el trabajo: el ejecutable tiene un `PT_INTERP` que apunta a él, y el kernel lo arranca primero. Por eso `ldd` puede ejecutarse sobre un binario que no es de este sistema y fallar; y por eso un ejecutable puede ser independiente de la versión de libc pero no del cargador.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué diferencia hay entre el `NEEDED` y lo que resuelve `ldd`?</summary>

<code>NEEDED</code> es el nombre que pide el binario; <code>ldd</code> es lo que ese nombre resuelve en el sistema concreto.

</details>

## Paso 2 — La búsqueda de la biblioteca

```bash
LD_DEBUG=libs ./calc 5 2>&1 | grep -E "find library|search cache|calling init|initialize program" | head -6
```

**Antes de ejecutarlo.** El fichero no está en el directorio actual. ¿Dónde se busca?

**Qué deberías ver.**

```text
   16327:	find library=libc.so.6 [0]; searching
   16327:	 search cache=/etc/ld.so.cache
   16327:	calling init: /lib64/ld-linux-x86-64.so.2
   16327:	calling init: /lib/x86_64-linux-gnu/libc.so.6
   16327:	initialize program: ./calc
```

El cargador busca `libc.so.6` en el caché `/etc/ld.so.cache`, que genera `ldconfig` con los directorios de `/etc/ld.so.conf`. Si no está, prueba `LD_LIBRARY_PATH`, después `DT_RPATH`, después `DT_RUNPATH` y por último `/lib` y `/usr/lib`. El orden importa y cambió entre versiones: `RPATH` se busca antes que `LD_LIBRARY_PATH` y `RUNPATH` después, y esa diferencia se usa para que un binario no sea secuestrado.

Después llama a los constructores de cada biblioteca (`calling init`) en orden de dependencias y por fin al programa. Ahí se ejecutan los `__attribute__((constructor))` y las asignaciones estáticas de C++.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué comando genera `/etc/ld.so.cache` y cuándo hace falta ejecutarlo?</summary>

<code>ldconfig</code>; hace falta ejecutarlo tras añadir una librería a los directorios de <code>ld.so.conf</code>.

</details>

## Paso 3 — El enlazado de símbolos

```bash
LD_DEBUG=bindings ./calc 5 2>&1 | grep -m1 atoi
LD_DEBUG=bindings ./calc 5 2>&1 | grep -c "binding file"
```

**Antes de ejecutarlo.** `calc` llama a `atoi` y `printf` por la PLT. ¿Quién decide a qué dirección van?

**Qué deberías ver.**

```text
   16419:	binding file ./calc [0] to /lib/x86_64-linux-gnu/libc.so.6 [0]: normal symbol `atoi' [GLIBC_2.2.5]
94
```

Noventa y cuatro enlaces en un programa de quince líneas: cada símbolo externo que use la libc también cuenta. La línea dice que el objeto `./calc` enlaza `atoi` con la libc, versión `GLIBC_2.2.5`. Esa versión no es un adorno: el símbolo está versionado para que una libc nueva no rompa binarios antiguos.

En un binario normal este enlace es **perezoso**: no se resuelve hasta la primera llamada, y por eso el primer `printf` es más lento. Con `LD_BIND_NOW=1` se resuelven todos al arrancar. Eso es exactamente lo que se vio al leer la GOT: al principio apunta a la PLT y se reescribe cuando se resuelve.

<details class="checkpoint">
<summary>Checkpoint: ¿Por qué el primer `printf` tarda más que el segundo?</summary>

Porque la primera llamada pasa por la PLT y resuelve el símbolo; las siguientes van directamente a la dirección ya guardada en la GOT.

</details>

## Paso 4 — Interceptar con `LD_PRELOAD`

```bash
LD_PRELOAD=./hook.so ./calc 5
```

**Antes de ejecutarlo.** `hook.so` define su propia `atoi`. ¿Cuál se llama: la suya o la de libc?

**Qué deberías ver.**

```text
[hook] atoi("5")
8 -2
```

La suya. `LD_PRELOAD` carga la biblioteca antes que las demás, y el cargador resuelve los símbolos en orden: el primero que encuentra gana. El hook llama a la función real con `dlsym(RTLD_NEXT, "atoi")`, que busca el siguiente símbolo en la cadena de búsqueda. Eso es la base de herramientas como `ltrace` y de los rootkits de usuario.

Sin `RTLD_NEXT`, un hook que llame a `atoi` se llamaría a sí mismo para siempre: la recursión infinita que termina en desborde de pila. Ese es el primer error al escribir una interposición.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué pasaría si `hook.so` no llamara a `dlsym(RTLD_NEXT, "atoi")`?</summary>

Entraría en recursión: &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;atoi&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt; llamaría a &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;atoi&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt; (él mismo) hasta desbordar la pila.

</details>

## Paso 5 — Lo que no se intercepta

```bash
gcc -shared -fPIC -O0 -g -Wall hook_write.c -o hook_write.so -ldl
LD_PRELOAD=./hook_write.so ./calc 5
```

**Antes de ejecutarlo.** `hook_write.so` define `write` y avisa por stderr cada vez que se llama. ¿Aparecerá el aviso en `./calc 5`?

**Qué deberías ver.**

```text
8 -2
```

No aparece. El `write` de `printf` es una llamada **interna** de libc: dentro de `printf`, el código llama a `__write` resolviéndolo contra la propia biblioteca, sin pasar por la PLT. El hook solo se aplica a las llamadas que el ejecutable hace como símbolo externo.

Es una limitación de diseño, no un fallo: el cargador solo interpone en las referencias que un objeto hace a otro. Para ver todo lo que entra o sale de un proceso, la herramienta es `strace`, no `LD_PRELOAD`.

<details class="checkpoint">
<summary>Checkpoint: ¿Por qué una llamada interna de libc no se interpone aunque haya un símbolo con el mismo nombre?</summary>

Porque la llamada se resolvió en tiempo de enlace contra la propia biblioteca, sin pasar por la tabla de símbolos externos.

</details>

## Paso 6 — RELRO y enlazado inmediato

```bash
readelf -l ./calc | grep -A1 GNU_RELRO | head -2
readelf -d ./calc | grep -cE "BIND_NOW|FLAGS"
```

**Antes de ejecutarlo.** Si la GOT se reescribe en caliente, es modificable. ¿Está protegida?

**Qué deberías ver.**

```text
GNU_RELRO      0x0000000000002df8 0x0000000000403df8 0x0000000000403df8
                 0x0000000000000208 0x0000000000000208  R      0x1
0
```

`GNU_RELRO` marca la zona `.got.plt` como de solo lectura **después** de resolver. Con 0 `BIND_NOW`, el binario usa RELRO parcial: la GOT de funciones sigue escribible hasta que se resuelven todas, y la GOT de datos queda protegida. Compilando con `-Wl,-z,now` aparecen `FLAGS BIND_NOW` y `FLAGS_1 NOW`, y entonces la GOT completa queda en solo lectura desde el arranque: es el RELRO total.

Para el análisis, un binario con RELRO total y `BIND_NOW` no admite la técnica clásica de reescribir la GOT para redirigir una llamada. Un binario con RELRO parcial sí, y esa es una de las cosas que un exploit mira.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué diferencia hay entre RELRO parcial y total?</summary>

La parcial protege solo la parte de datos de la GOT antes de que se resuelvan todas; la total la protege entera desde el arranque.

</details>

## El equivalente en Windows

En Windows el cargador no resuelve nombres de biblioteca del mismo modo. El PE importa funciones desde DLL por nombre, y la **IAT** (la tabla que se vio en 01/06) se rellena al cargar el proceso. La búsqueda de una DLL sigue un orden fijo: primero el directorio de la aplicación, después el de sistema, después el de Windows y por último el `PATH`. Ese orden es la base del **DLL hijacking**: si un programa carga `version.dll` sin ruta, y un atacante puede dejar un `version.dll` malicioso en el directorio del ejecutable, se carga el suyo.

La interposición tiene su paralelo en herramientas como Detours o en la inyección de una DLL que reescribe la IAT. También existen técnicas de *DLL proxying*, donde una DLL maliciosa exporta las mismas funciones que la original y reenvía las llamadas. La diferencia con Linux es que aquí se parchea una tabla de punteros ya cargada, no se reordena una cadena de búsqueda.

## Lo que acabas de aprender

El ejecutable no trae libc: pide un nombre y el cargador lo resuelve buscando en un orden fijo, inicializa los constructores y enlaza los símbolos, de forma perezosa salvo que se pida lo contrario. `LD_DEBUG` muestra cada paso y `LD_PRELOAD` permite colocar una biblioteca al principio de la cadena.

La interposición solo funciona en fronteras: las llamadas internas de libc no pasan por la PLT, y por eso `LD_PRELOAD` no sustituye a `strace` cuando lo que se quiere es ver todas las syscalls. Y la protección de la GOT depende de RELRO, una decisión de compilación que cambia lo que se puede hacer al binario en tiempo de ejecución.

## Ejercicios

1. Escribe un hook que intercepte `malloc` e imprima el tamaño pedido, y ejecútalo con `./calc 5`.
2. Compila `calc` con `-Wl,-z,now` y comprueba con `readelf -d` que aparece `BIND_NOW`.
3. Ejecuta `LD_DEBUG=libs true` y cuenta cuántas bibliotecas se cargan en un binario mínimo.

## Para profundizar

- `man 8 ld.so`, `man 1 ldconfig`, `man 3 dlopen`, `man 3 dlsym`.
- [PLT, GOT e IAT](../01-binarios/05-elf.md) para la tabla que el cargador rellena.
- `ld.so(8)` documenta el orden de búsqueda y `LD_DEBUG`.

## Fuentes

- `ld.so(8)`, `dlsym(3)`, `ldconfig(8)`.
- Documentación de `DT_RPATH` y `DT_RUNPATH` en el manual de GNU ld.
- Salidas capturadas con GCC 14.2.0 y glibc 2.41 sobre `labs/calc/calc` y `hook.so`.
