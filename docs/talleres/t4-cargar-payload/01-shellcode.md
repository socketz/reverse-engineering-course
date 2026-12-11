# T4 — El payload: 36 bytes que se ejecutan solos

**Nivel:** intermedio · **Duración:** 3 h

Un payload es código máquina sin más: no hay un formato de fichero, ni cabecera, ni enlazador. Se ensambla, se extraen los bytes y se colocan donde el procesador pueda alcanzarlos. Todo lo demás —dónde, con qué permisos y cómo se salta— es el trabajo del cargador.

## Paso 1 — Ensamblar y ejecutar suelto

```bash
cd labs/payload
gcc -nostdlib -static -no-pie -o hello hello.S
./hello
```

**Antes de ejecutarlo.** El programa no tiene `main` ni libc. ¿Qué esperas que haga el `ret` final si nadie lo ha llamado?

**Qué deberías ver.**

```text
hola
Segmentation fault (core dumped)
```

Escribe el mensaje y después muere. El `ret` saca de la pila una dirección que no existe, porque no hay ningún `call` que haya empujado una. Ese detalle es la primera lección: **el payload no se ejecuta solo**, necesita un llamador que le dé una pila válida y una dirección de vuelta.

## Paso 2 — Leer el código generado

```bash
objdump -d -M intel ./hello | sed -n '/<_start>:/,/ret/p'
```

**Qué deberías ver.**

```text
0000000000401000 <_start>:
  401000: 48 c7 c0 01 00 00 00   mov    rax,0x1
  401007: 48 c7 c7 01 00 00 00   mov    rdi,0x1
  40100e: 48 8d 35 0a 00 00 00   lea    rsi,[rip+0xa]        # 40101f <msg>
  401015: 48 c7 c2 05 00 00 00   mov    rdx,0x5
  40101c: 0f 05                  syscall
  40101e: c3                     ret
```

Todo son instrucciones de x86-64, sin llamadas a libc: la escritura se hace con la llamada al sistema `write` (número 1 en `rax`). La dirección del mensaje se calcula con `lea rsi,[rip+0xa]`, relativa a la instrucción actual; por eso el bloque funciona en cualquier dirección donde se copie.

## Paso 3 — Extraer los bytes

```bash
objcopy -O binary --only-section=.text hello payload.bin
xxd payload.bin
```

**Qué deberías ver.**

```text
00000000: 48c7 c001 0000 0048 c7c7 0100 0000 488d  H......H......H.
00000010: 350a 0000 0048 c7c2 0500 0000 0f05 c3   5....H.........
```

Treinta y seis bytes. Los últimos cinco, `68 6f 6c 61 0a`, son el texto `hola\n`: el mensaje viaja **dentro** del payload, no en una sección aparte. Esa es la razón por la que `lea` calcula la dirección relativa: si el bloque se mueve, el mensaje se mueve con él.

> **Aviso — los ceros rompen el payload antes de ejecutarlo.** `mov rax,1` se codifica con cuatro bytes de inmediato y tres son `00`. Si el payload se copia con `strcpy` o se inyecta en una cadena, el primer cero lo trunca a 7 bytes. Se detecta buscando `00` en el binario; se evita con instrucciones alternativas (`xor eax,eax; inc eax`) o codificando el payload.

## Paso 4 — Comprobar que es posición-independiente

El payload no contiene ninguna dirección absoluta de 8 bytes. Se puede verificar de dos formas.

```bash
readelf -r hello
```

**Qué deberías ver.**

```text
There are no relocations in this file.
```

Sin reubicaciones: nada que el cargador tenga que parchear. Si el listado mostrara entradas `R_X86_64_*`, el bloque dependería de una dirección fija y fallaría al copiarlo en otro sitio.

La segunda forma es empírica: el cargador lo ejecuta en una dirección de `mmap` distinta en cada ejecución y funciona igual. Eso se comprueba en la página siguiente.

## Paso 5 — Por qué no vale cualquier byte

Un payload tiene tres restricciones que no aparecen en un programa normal:

- **Sin libc**: no hay `printf`, ni resolución de símbolos. Todo se hace con `syscall` o con código propio.
- **Sin reubicaciones**: las direcciones se calculan en tiempo de ejecución, con `rip` o con la pila.
- **Longitud y bytes**: los ceros pueden truncar; los saltos deben ser relativos.

Estas restricciones son las mismas que afronta un *stager* de malware, y por eso el análisis de malware y el exploit development comparten técnica.

## Checkpoint

1. ¿Por qué el programa imprime `hola` y después muere?
2. ¿Dónde está el mensaje dentro del payload?
3. ¿Qué instrucción habría que cambiar para evitar los ceros de `mov rax,1`?

## Respuestas

1. Porque el `ret` final intenta volver a una dirección que nadie empujó: sin `call` previo, la cima de la pila no es una dirección de retorno.
2. En los últimos cinco bytes, dentro del mismo bloque, referenciado con `lea ... [rip+0xa]`.
3. `xor eax,eax` seguido de `inc eax`, que ocupa menos y no contiene ceros.
