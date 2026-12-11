# R06 · Formato de un programa en ensamblador

> **Adaptación al castellano.** Original: «x86-64 Assembly Language Programming with Ubuntu», de **Ed Jorgensen**, secciones **4.1 a 4.6**. Obra completa en [LibreTexts Commons](https://commons.libretexts.org/book/eng-19854), bajo **CC BY-NC-SA 4.0**.
> Traducción y adaptación: curso de Reverse Engineering, 2026. Cambios: traducción, ejemplos comentados y notas del curso al final.
> Esta adaptación se distribuye bajo **CC BY-NC-SA 4.0**, con atribución al autor.

## 4.1 — Comentarios

Los comentarios empiezan por **punto y coma** (`;`) y llegan hasta el final de la línea:

```asm
; esto es un comentario
mov rax, 1    ; el resto de la línea también
```

## 4.2 — Valores numéricos

Se pueden escribir en decimal, hexadecimal u octal:

- **Decimal**: sin prefijo (`127`).
- **Hexadecimal**: prefijo `0x` (`0x7f`).
- **Octal**: sufijo `q` (`777q`).

## 4.3 — Definición de constantes

Las constantes se definen con **`equ`**:

```asm
<name> equ <value>
```

Ejemplo:

```asm
SIZE equ 10000
```

Propiedades que destaca el autor:

- Su valor **no cambia** durante la ejecución.
- Se sustituyen por su valor durante el ensamblado, así que **no ocupan una posición de memoria**.
- Al no tener tipo asignado, son flexibles: `SIZE` puede usarse como word o como double-word, pero no como byte si el valor no cabe.

## 4.4 — Sección de datos (`section .data`)

Los datos **inicializados** se declaran en `section .data`. Hay que dejar un espacio después de la palabra `section`.

Formato general:

```asm
<variableName> <dataType> <initialValue>
```

Los nombres de variable empiezan por letra y siguen con letras o números, incluido el guion bajo.

Tipos admitidos:

| Declaración | Tamaño |
|---|---|
| `db` | 8 bits (byte) |
| `dw` | 16 bits (word) |
| `dd` | 32 bits (double-word) |
| `dq` | 64 bits (quadword) |

Ejemplos:

```asm
section .data
bVar    db   0x55
wVar    dw   0x1234
dVar    dd   0x12345678
qVar    dq   0x123456789abcdef0
message db   "Hello World", 0
```

Una cadena se declara con comillas y su terminador nulo explícito.

## 4.5 — Sección BSS (`section .bss`)

Los datos **no inicializados** se declaran en `section .bss`. La definición incluye nombre, tipo de reserva y **cantidad**:

```asm
<variableName> <resType> <count>
```

| Declaración | Reserva |
|---|---|
| `resb` | variables de 8 bits |
| `resw` | variables de 16 bits |
| `resd` | variables de 32 bits |
| `resq` | variables de 64 bits |

Ejemplo:

```asm
section .bss
buffer  resb 64
counter resd 1
```

Reservar en `.bss` no guarda bytes en el fichero: el cargador pone esa memoria a cero al crear el proceso. Por eso un array grande sin inicializar no engorda el ejecutable.

## 4.6 — Sección de texto (`section .text`)

El código va en `section .text`. Las instrucciones se escriben **una por línea**, cada una válida y con sus operandos.

La sección incluye las cabeceras o etiquetas que definen el **punto de entrada**. Con el enlazador estándar del sistema:

```asm
global _start

section .text
_start:
    mov rax, 60      ; syscall exit
    mov rdi, 0       ; código de salida
    syscall
```

No hace falta ninguna directiva especial para terminar el programa, pero sí avisar al sistema operativo mediante una **llamada al sistema** (`exit`), no dejando que la ejecución «caiga» al final.

---

## Notas del curso (no forman parte del original)

- **Estas secciones no son las del ELF**: `section .data` del fuente se convierte en `.data`, `.rodata` o `.bss` del binario según el contenido y los flags. La correspondencia exacta se ve en el módulo 01 con `readelf -S`.
- **Cadenas en `.rodata`**: el compilador de C pone los literales en `.rodata` (solo lectura), no en `.data`. Si un crackme intenta modificar un literal, el fallo es de protección de página, no de lógica.
- **`.bss` y el tamaño del binario**: un `resb 1000000` no ocupa 1 MB en disco, pero sí en memoria al ejecutar. Es un detalle que se usa en retos de memoria.
- **`global _start` frente a `main`**: sin libc no hay `main`; el punto de entrada lo pone el enlazador. Si enlazas con `gcc`, el `_start` lo aporta `crt1.o` y llama a `main`.
- **Dónde se usa**: módulo 01 (secciones y mapa de memoria) y módulo 02 (primer programa).
