# Un packer casero: XOR, `memfd` y `fexecve`

**Nivel:** avanzado · **Duración:** 3 h · **Prerrequisitos:** 11.1/01, 04/06, 10/05

```text
$ strace -e trace=memfd_create,write,execveat ./packer 2>&1 | head -4
memfd_create("carga", 0)                = 3
write(3, "\177", 1)                     = 1
write(3, "E", 1)                        = 1
write(3, "L", 1)                        = 1
$ strace -e trace=execveat ./packer 2>&1 | grep execveat
execveat(3, "", ["victima"], 0x7fffe6f19b68 /* 33 vars */, AT_EMPTY_PATH) = 0
$ python3 verificar.py
payload_len=15952 descifrado=15952
sha256_descifrado=f2a26b13bb5ff526d9c10e6efac6ce346c8497f43ef9e7a282f87e8a047d2a9c
sha256_victima   =f2a26b13bb5ff526d9c10e6efac6ce346c8497f43ef9e7a282f87e8a047d2a9c
COINCIDE
```

El `packer` construido en 11.1/01 tiene tres piezas bien diferenciadas: un `memfd_create`, un bucle que descifra byte a byte con XOR `0x5a` y un `fexecve` que ejecuta el resultado. Esta página lo recorre con `strace`, verifica que el payload descifrado es idéntico al original y encuentra la clave en el desensamblado.

## Qué vas a saber hacer

- Explicar qué hace cada llamada del `packer`.
- Leer una traza de `memfd_create`, `write` y `execveat`.
- Verificar un payload descifrado con SHA-256.
- Encontrar la clave XOR en el desensamblado.
- Explicar por qué el stub es la parte analizable.

## Paso 1 — El código del stub

```bash
sed -n '1,22p' packer.c
```

**Antes de ejecutarlo.** El stub tiene tres llamadas al sistema. ¿Cuáles?

**Qué deberías ver.**

```text
int main(void) {
    int fd = syscall(SYS_memfd_create, "carga", 0);
    if (fd < 0) { perror("memfd_create"); return 1; }
    for (unsigned i = 0; i < payload_len; i++) {
        unsigned char b = payload[i] ^ 0x5a;
        if (write(fd, &b, 1) != 1) { perror("write"); return 1; }
    }
    lseek(fd, 0, SEEK_SET);
    char *args[] = { "victima", NULL };
    fexecve(fd, args, environ);
    perror("fexecve");
    return 1;
}
```

`memfd_create("carga", 0)` crea un fichero anónimo en memoria y devuelve un descriptor. El bucle descifra cada byte con XOR `0x5a` y lo escribe en el descriptor. `lseek` vuelve al principio y `fexecve` ejecuta el contenido del descriptor como si fuera un fichero.

Ese es el stub completo: lo único que está en claro en el binario. El payload cifrado está en `payload[]`, en `.rodata`.

Ese `syscall(SYS_memfd_create, ...)` se usa en lugar de la función de libc porque `memfd_create` es reciente y no está en todas las cabeceras; con el número de syscall se llama directamente.

Ese `payload[]` está declarado en `payload.h`, que se genera con Python a partir de `victima`; el stub no sabe qué contiene, solo que está cifrado con `0x5a` y cuánto mide.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué tres llamadas al sistema hace el stub y para qué sirve cada una?</summary>

<code>memfd_create</code> (fichero anónimo), <code>write</code> (escribir el payload) y <code>fexecve</code> (ejecutarlo).

</details>
## Paso 2 — La traza

```bash
strace -e trace=memfd_create,write,execveat ./packer 2>&1 | head -5
strace -e trace=write ./packer 2>&1 | grep -c "^write(3"
```

**Antes de ejecutarlo.** `strace` muestra cada llamada. ¿Cuántos `write` se hacen y de qué tamaño?

**Qué deberías ver.**

```text
memfd_create("carga", 0)                = 3
write(3, "\177", 1)                     = 1
write(3, "E", 1)                        = 1
write(3, "L", 1)                        = 1
15952
```

15.952 llamadas `write` de un byte cada una: una por byte del payload. El primer byte es `\177` (`0x7f`), que es la `E` de `ELF` descifrada: el byte cifrado era `0x25` y `0x25 ^ 0x5a = 0x7f`.

Ese detalle es visible en la traza: el payload descifrado empieza por `\177ELF`, que es la magia de un ELF. Un analista que vea `memfd_create` seguido de escrituras y un `execveat` ya sabe que hay un binario ejecutándose desde memoria.

Ese `15952` se puede contar con `grep -c` sobre la traza, pero es más rápido con `strace -c`, que resume por syscall. La diferencia entre contar y resumir es la misma que entre leer un log y leer un contador.

Ese `write` de un byte es además muy lento: 15.952 llamadas al sistema para 15 KB. Un packer real escribe en bloques de varios kilobytes, y por eso en su traza se ven pocas llamadas `write` de tamaño grande.

<details class="checkpoint">
<summary>Checkpoint: ¿Cuántas llamadas `write` se hacen y por qué tantas?</summary>

15.952, una por byte del payload.

</details>
## Paso 3 — El `execveat`

```bash
strace -e trace=execveat ./packer 2>&1 | grep execveat
```

**Antes de ejecutarlo.** `fexecve` se implementa con `execveat` sobre el descriptor. ¿Qué argumentos lleva?

**Qué deberías ver.**

```text
execveat(3, "", ["victima"], 0x7fffe6f19b68 /* 33 vars */, AT_EMPTY_PATH) = 0
```

`execveat(3, "", ["victima"], ..., AT_EMPTY_PATH)`: el descriptor 3 es el `memfd`, la ruta está vacía y `AT_EMPTY_PATH` indica que se ejecute el fichero del descriptor. El nombre del proceso será `victima`, pero no hay ningún fichero `victima` en disco.

Ese es el mecanismo de un dropper fileless: el binario existe solo como descriptor y como proceso. En `/proc` aparece como `/memfd:carga (deleted)`.

Ese `AT_EMPTY_PATH` es la bandera que permite ejecutar un fichero que no tiene nombre en el sistema de ficheros; sin ella, `execveat` necesitaría una ruta y el `memfd` no la tiene.

Ese `execveat` es también lo que se ve en un EDR cuando un proceso ejecuta algo desde un `memfd`: una llamada a `execveat` con `AT_EMPTY_PATH` sobre un descriptor que no es un fichero normal.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué significa `AT_EMPTY_PATH` en el `execveat`?</summary>

Que se ejecute el fichero del descriptor, sin ruta en disco.

</details>
## Paso 4 — Verificar el payload

```bash
python3 verificar.py
sha256sum victima
```

**Antes de ejecutarlo.** `verificar.py` lee `payload.h`, aplica XOR `0x5a` y compara el SHA-256 con `victima`. ¿Coincide?

**Qué deberías ver.**

```text
payload_len=15952 descifrado=15952
sha256_descifrado=f2a26b13bb5ff526d9c10e6efac6ce346c8497f43ef9e7a282f87e8a047d2a9c
sha256_victima   =f2a26b13bb5ff526d9c10e6efac6ce346c8497f43ef9e7a282f87e8a047d2a9c
COINCIDE
```

Coincide: el payload descifrado es exactamente `victima`. Esa verificación es la que confirma que el XOR es el correcto y que no falta ningún byte.

En un análisis real, esa comprobación se hace con el volcado de memoria del proceso en ejecución: se lee `/proc/<pid>/mem` o se dumpea el `memfd` y se compara con el payload esperado.

Ese `COINCIDE` es la prueba directa de que el packer no ha cambiado ni un solo byte del payload original que se compiló en su día para el laboratorio de este módulo práctico de ofuscación y packers del curso de reversing libre y gratuito en castellano de hoy en día: solo lo ha envuelto. Si el hash no coincidiera, habría que revisar el XOR, la longitud o el orden de los bytes.

Ese `verificar.py` lee el `payload.h` generado, no el binario `packer`; para verificar el binario habría que extraer los bytes de `.rodata` con `objcopy` o `dd`. Las dos vías dan el mismo resultado si el `payload.h` es el que se compiló.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué confirma que el SHA-256 del payload descifrado coincida con el de `victima`?</summary>

Que el XOR y la longitud son correctos y el payload es idéntico al original.

</details>
## Paso 5 — La clave en el desensamblado

```bash
objdump -d packer | grep -B4 -A4 "xor.*0x5a"
```

**Antes de ejecutarlo.** La clave `0x5a` está en el código del stub. ¿Dónde aparece?

**Qué deberías ver.**

```text
110d:	83 f0 5a            	xor    $0x5a,%eax
1110:	88 04 24            	mov    %al,(%rsp)
1113:	e8 18 ff ff ff      	call   1030 <write@plt>
```

`xor $0x5a,%eax` en `0x110d`, seguido de `mov %al,(%rsp)` y la llamada a `write`. Esa es la instrucción que descifra cada byte. Un `grep` de `0x5a` en el desensamblado la encuentra en segundos.

Ese es el punto débil de un XOR simple: la clave está en el código del stub, en claro. Un cifrado real usaría una clave derivada, un algoritmo por bloques y, a menudo, ofuscación del propio stub.

Ese `xor $0x5a,%eax` es una instrucción de tres bytes; buscarla en el desensamblado es trivial. En un binario real, el stub usaría una clave más larga, un algoritmo por bloques o una clave derivada del entorno.

Ese `grep` sobre `objdump -d` es la forma rápida de encontrar la clave; también se puede llegar por el flujo: `write@plt` se llama desde el bucle, y el bucle tiene el `xor` justo antes.

<details class="checkpoint">
<summary>Checkpoint: ¿En qué instrucción está la clave XOR y por qué es un punto débil?</summary>

En &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;0x110d&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt; (&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;xor $0x5a,%eax&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;); la clave está en claro en el código.

</details>
## Paso 6 — Por qué el stub es lo analizable

```bash
python3 -c "
print('payload cifrado: no analizable sin clave')
print('stub: 60 lineas de C, con memfd_create, xor y fexecve')"
```

**Antes de ejecutarlo.** ¿Qué parte del binario se puede analizar estáticamente?

**Qué deberías ver.**

```text
payload cifrado: no analizable sin clave
stub: 60 lineas de C, con memfd_create, xor y fexecve
```

El payload cifrado no dice nada sin la clave. El stub, en cambio, es código normal: se desensambla, se lee y se entiende. Por eso el análisis de un binario empaquetado empieza siempre por el stub: qué llama, qué descifra y adónde salta.

En un packer real como UPX o Themida, el stub es mucho más complejo —descomprime, reconstruye la IAT, tiene anti-debug— pero la idea es la misma: el stub es la parte que se lee, y el payload es lo que se obtiene después.

Ese orden —stub primero, payload después— es el que sigue cualquier herramienta de desempaquetado: localiza el stub, lo ejecuta en un entorno controlado hasta que el payload está en memoria, y entonces lo dumpea.

<details class="checkpoint">
<summary>Checkpoint: ¿Por qué el análisis empieza por el stub y no por el payload?</summary>

Porque el payload está cifrado y el stub es código legible.

</details>
## Lo que acabas de aprender

El `packer` son tres llamadas: `memfd_create`, `write` en bucle y `fexecve` (`execveat` con `AT_EMPTY_PATH`). El payload descifrado coincide byte a byte con `victima` (SHA-256 `f2a26b13…`), y la clave `0x5a` está en el stub, en `xor $0x5a,%eax`.

El stub es la parte analizable; el payload es lo que se obtiene al ejecutarlo o al deshacer el cifrado con la clave encontrada.

## Cómo se corrige

El stub se corrige comprobando cada paso con `strace`: que `memfd_create` devuelve un descriptor, que el número de `write` coincide con el tamaño del payload y que `execveat` devuelve 0. Si `fexecve` falla con `EINVAL`, suele ser el `argv` o el `environ` mal pasado, como ocurrió al escribir este laboratorio.

La verificación se corrige comparando el SHA-256 del payload descifrado con el del original; si no coincide, el XOR o la longitud están mal. Y la búsqueda de la clave se corrige con `grep` en el desensamblado, no con la memoria.

## Ejercicios

1. Cambia el XOR a `0x33`, regenera `payload.h` y comprueba que `verificar.py` falla con el `0x5a`.
2. Cambia el bucle para escribir en bloques de 4096 bytes y cuenta las llamadas `write` con `strace`.
3. Busca en `objdump -d packer` la llamada a `memfd_create` y anota su dirección.

## Para profundizar

- [Taxonomía y huellas](01-taxonomia-y-huellas.md) y [Desempaquetar](03-desempaquetar.md).
- [Evasiones y detección](../10-integridad/05-evasiones-y-deteccion.md).
- `memfd_create(2)`, `execveat(2)` y `strace(1)`.

## Fuentes

- Salidas capturadas con GCC 14.2.0, binutils, strace y Python 3.13 sobre `labs/packers/`.
- Contenido original del curso bajo CC BY-NC-SA 4.0.
