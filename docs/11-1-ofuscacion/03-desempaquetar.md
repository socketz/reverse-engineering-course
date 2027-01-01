# Desempaquetar: volcar el `memfd` y comparar con el original

**Nivel:** avanzado · **Duración:** 3 h · **Prerrequisitos:** 11.1/02, 04/06, 06/05

```text
$ P=$(pgrep -n -x "memfd:carga")
$ cat /proc/$P/comm
memfd:carga
$ ls -l /proc/$P/exe
lrwxrwxrwx 1 root root 0 ... /proc/175684/exe -> /memfd:carga
$ cp /proc/$P/exe /workspace/tmp/volcado
$ sha256sum /workspace/tmp/volcado victima_larga | cut -c1-64
f203e8d1b62381496eaa7e0ff82791f11a1c8dd5bb4a68cd8b65fd9e8f8f9267
f203e8d1b62381496eaa7e0ff82791f11a1c8dd5bb4a68cd8b65fd9e8f8f9267
$ cmp /workspace/tmp/volcado victima_larga && echo IGUALES
IGUALES
```

Desempaquetar es, en la práctica, recuperar el payload que el stub esconde detrás de su capa de cifrado y de ejecución en memoria que hay que volcar mientras el proceso sigue vivo en memoria y antes de que el proceso termine por sí solo o alguien lo mate antes de tiempo, con lo que el volcado se pierde del todo sin remedio alguno posible. Con este `packer` no hay que buscar un OEP ni reconstruir una IAT: el payload es un ELF completo que el kernel ya ha descifrado en un `memfd`. Basta con leer `/proc/<pid>/exe` del proceso en ejecución y compararlo con el original.

## Qué vas a saber hacer

- Encontrar el proceso de un payload ejecutado desde `memfd`.
- Volcar su ejecutable con `/proc/<pid>/exe`.
- Verificar el volcado con SHA-256 y `cmp`.
- Explicar por qué aquí no hace falta buscar el OEP.
- Contrastar con el flujo de UPX (concepto).

## Paso 1 — Encontrar el proceso

```bash
cd labs/packers
(./packer_largo >/dev/null 2>&1 &)
sleep 0.5
ps -eo pid,comm,args | grep -E "victima|memfd" | grep -v grep
```

**Antes de ejecutarlo.** `packer_largo` ejecuta `victima_larga` desde un `memfd`. ¿Qué nombre tiene el proceso?

**Qué deberías ver.**

```text
175684 memfd:carga     victima
```

El `comm` es `memfd:carga` (el nombre que se dio al `memfd`), no `victima_larga`. El `args` sí dice `victima`, porque es el `argv[0]` que se pasó a `fexecve`.

Ese detalle es útil: el nombre del proceso no coincide con el binario real. Un detector que busque por nombre no lo encuentra; uno que mire `/proc/<pid>/exe` sí.

Ese `comm` se fija al crear el `memfd` y el kernel lo trunca a 15 caracteres; por eso se ve `memfd:carga` y no el nombre del binario. `pgrep -x "memfd:carga"` lo encuentra por ese nombre exacto.

Ese `ps` muestra tres columnas: `pid`, `comm` (el nombre corto del kernel) y `args` (la línea de comandos). Mirar solo `args` daría `victima` y ocultaría que el proceso viene de un `memfd`; por eso se miran las dos.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué nombre tiene el proceso y por qué no es `victima_larga`?</summary>

<code>memfd:carga</code>; es el nombre del <code>memfd</code>, no el del binario.

</details>
## Paso 2 — Leer el enlace

```bash
P=$(pgrep -n -x "memfd:carga")
cat /proc/$P/comm
ls -l /proc/$P/exe
```

**Antes de ejecutarlo.** `/proc/<pid>/exe` es un enlace al ejecutable. ¿A dónde apunta?

**Qué deberías ver.**

```text
memfd:carga
lrwxrwxrwx 1 root root 0 ... /proc/175684/exe -> /memfd:carga
```

Apunta a `/memfd:carga`, el fichero anónimo en memoria. Ese enlace es la puerta para volcar el payload: leerlo da el contenido descifrado del `memfd`.

En un proceso normal el enlace apunta a la ruta del binario en disco; aquí apunta a un nombre que no existe en el sistema de ficheros, pero el kernel lo resuelve mientras el proceso vive.

Ese enlace es de solo lectura y sigue al proceso: si el proceso muere, el `memfd` desaparece y el enlace deja de ser válido. Por eso el volcado hay que hacerlo mientras el proceso vive.

Ese enlace también aparece en `/proc/<pid>/maps` como una región mapeada del `memfd`, lo que permite ver el tamaño del payload en memoria y compararlo con el del fichero.

Ese `pgrep -x` busca por `comm` exacto; si el nombre tuviera más de 15 caracteres, habría que usar `pgrep -f` sobre la línea de comandos o filtrar con `ps`.

<details class="checkpoint">
<summary>Checkpoint: ¿A dónde apunta `/proc/<pid>/exe` en un proceso `memfd`?</summary>

A &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;/memfd:carga&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;.

</details>
## Paso 3 — El volcado

```bash
cp /proc/$P/exe /workspace/tmp/volcado
file /workspace/tmp/volcado
strings -t x /workspace/tmp/volcado | grep REVERSING
```

**Antes de ejecutarlo.** Se copia el enlace a un fichero. ¿Qué contiene el volcado?

**Qué deberías ver.**

```text
/workspace/tmp/volcado: ELF 64-bit LSB pie executable, x86-64, version 1 (SYSV), dynamically linked, ...
2004 clave=REVERSING-2027
```

Un ELF completo, con la cadena `clave=REVERSING-2027` en el offset `0x2004`. El volcado es el payload descifrado: lo que en `packer` estaba cifrado con XOR ahora está en claro.

Ese es el momento en que el empaquetado deja de importar: una vez volcado, el binario se analiza como cualquier otro (secciones, `objdump`, `gdb`).

Ese `cp` sobre `/proc/<pid>/exe` funciona porque el kernel permite abrir el enlace como si fuera un fichero; es la misma vía que usa `gdb` para leer el ejecutable de un proceso.

Ese `strings -t x` da el offset en hexadecimal (`0x2004`) y la cadena; con `xxd -s 0x2004` se ve el contexto. El offset es el mismo que tendría en `victima_larga`, porque el volcado es idéntico.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué es el volcado y en qué offset está la cadena?</summary>

Un ELF completo; la cadena está en el offset &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;0x2004&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;.

</details>
## Paso 4 — La verificación

```bash
sha256sum /workspace/tmp/volcado victima_larga | cut -c1-64
cmp /workspace/tmp/volcado victima_larga && echo IGUALES
```

**Antes de ejecutarlo.** El volcado debería ser idéntico a `victima_larga`. ¿Coincide el hash?

**Qué deberías ver.**

```text
f203e8d1b62381496eaa7e0ff82791f11a1c8dd5bb4a68cd8b65fd9e8f8f9267
f203e8d1b62381496eaa7e0ff82791f11a1c8dd5bb4a68cd8b65fd9e8f8f9267
IGUALES
```

El hash coincide y `cmp` dice `IGUALES`: el volcado es byte a byte el original. Eso confirma que el `packer` no modifica el payload, solo lo envuelve.

En un análisis real esa comparación se hace contra el binario esperado o contra una base de hashes; si no se tiene el original, se compara el volcado consigo mismo en dos ejecuciones para comprobar que es estable.

Ese `cmp` compara byte a byte y no imprime nada si son iguales; el `echo IGUALES` es el que da la confirmación visible. El `sha256sum` es redundante con `cmp`, pero sirve para compartir el hash sin copiar el fichero.

Ese `cmp` devuelve 0 si los ficheros son iguales y 1 si difieren; en un script, `cmp -s` evita la salida. Es la comprobación más barata cuando se tiene el original a mano.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué dos comprobaciones confirman que el volcado es el original?</summary>

El SHA-256 y &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;cmp&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;.

</details>
## Paso 5 — Por qué aquí no hay OEP que buscar

```bash
python3 -c "
print('UPX: stub descomprime en UPX0, reconstruye IAT, salta al OEP')
print('este packer: el payload ya es un ELF completo; el kernel lo carga')"
```

**Antes de ejecutarlo.** En UPX hay que encontrar el OEP. ¿Por qué aquí no?

**Qué deberías ver.**

```text
UPX: stub descomprime en UPX0, reconstruye IAT, salta al OEP
este packer: el payload ya es un ELF completo; el kernel lo carga
```

Con UPX, el stub descomprime el payload en la sección `UPX0`, reconstruye la IAT y salta al OEP; hay que encontrar ese salto (breakpoint en `VirtualProtect`, seguir el `jmp`, ESP trick). Con este `packer`, el payload es un ELF completo que el kernel carga con `execveat`: no hay OEP que buscar porque el cargador hace su trabajo.

Esa diferencia es de diseño: un compresor como UPX envuelve secciones del mismo binario; un crypter como este envuelve un binario entero.

Ese contraste es también el de las herramientas: un desempaquetador de UPX conoce el formato del stub de UPX; un volcador de `memfd` no necesita conocer nada del packer, solo leer `/proc`.

Ese flujo de UPX se puede practicar con un binario propio empaquetado con `upx`, pero en este contenedor no está instalado; queda como concepto y como ejercicio para una VM con UPX.

Ese `execveat` con `AT_EMPTY_PATH` es también la razón por la que el volcado funciona: el kernel ya ha leído el ELF del `memfd` y lo tiene mapeado como ejecutable.

<details class="checkpoint">
<summary>Checkpoint: ¿Por qué este `packer` no necesita encontrar un OEP?</summary>

Porque el payload es un ELF completo que carga el kernel.

</details>
## Paso 6 — La defensa

```bash
python3 -c "
print('detectar execveat con AT_EMPTY_PATH sobre memfd')
print('marcar procesos con comm memfd:* y volcar /proc/<pid>/exe')"
```

**Antes de ejecutarlo.** ¿Cómo se detecta un proceso ejecutado desde `memfd`?

**Qué deberías ver.**

```text
detectar execveat con AT_EMPTY_PATH sobre memfd
marcar procesos con comm memfd:* y volcar /proc/<pid>/exe
```

Dos formas: en el momento de la ejecución, un EDR ve `execveat` con `AT_EMPTY_PATH` sobre un descriptor que no es un fichero; en el proceso vivo, se busca un `comm` que empiece por `memfd:` o un `/proc/<pid>/exe` que apunte a `/memfd:`.

Y una vez detectado, el volcado de `/proc/<pid>/exe` da el payload para analizarlo. Esa es la misma técnica que se ha usado en el paso 3, aplicada a la defensa.

Esa detección se puede implementar en el monitor de 10/01 con una línea: si `comm` empieza por `memfd:`, emitir alerta. Y en el servidor, con una regla sobre eventos de ejecución.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué dos señales delatan un proceso ejecutado desde `memfd`?</summary>

<code>execveat</code> con <code>AT_EMPTY_PATH</code> y un <code>comm</code> o <code>/proc/&lt;pid&gt;/exe</code> que empieza por <code>memfd:</code>.

</details>
## Lo que acabas de aprender

Un payload ejecutado desde `memfd` se recupera leyendo `/proc/<pid>/exe`: el kernel da el ELF descifrado. El volcado se verifica con SHA-256 y `cmp` contra el original, y se analiza como cualquier binario.

Con UPX habría que buscar el OEP; con este `packer` no hace falta, porque el payload es un ELF completo. La defensa correspondiente es detectar `execveat` con `AT_EMPTY_PATH` o el `comm` `memfd:` en el proceso vivo.

## Cómo se corrige

El volcado se corrige comprobando que el proceso sigue vivo antes de leer el enlace: si ha muerto, `cp` falla con «No such file or directory». Y se verifica con `cmp` contra el original; si no coincide, se ha leído un proceso distinto o un `memfd` que no era el payload.

La regla de detección se corrige probando siempre con un proceso `memfd` propio y con un proceso normal: la primera debe disparar, la segunda no. Y el ejercicio de `maps` se corrige leyendo `/proc/<pid>/maps` del proceso vivo.

## Ejercicios

1. Repite el volcado con `packer` (el de `victima`) y compara con `victima`.
2. Busca en `/proc/<pid>/maps` la región del `memfd` y anota su tamaño.
3. Escribe una regla que alerte de cualquier proceso cuyo `comm` empiece por `memfd:`.

## Para profundizar

- [Un packer casero](02-packer-casero.md) y [Taxonomía y huellas](01-taxonomia-y-huellas.md).
- [Evasiones y detección](../10-integridad/05-evasiones-y-deteccion.md).
- `proc(5)`, `execveat(2)` y documentación de UPX.

## Fuentes

- Salidas capturadas con GCC 14.2.0, binutils y Python 3.13 sobre `labs/packers/`.
- Contenido original del curso bajo CC BY-NC-SA 4.0.
