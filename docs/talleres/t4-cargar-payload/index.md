# T4 — Cargar un payload: de bytes a ejecución

**Nivel:** intermedio · **Duración:** 8 h · **Prerrequisitos:** 02, 07, taller T0

Casi todos los exploit públicos terminan igual: un bloque de bytes que hay que colocar en memoria y ejecutar. Los writeups suelen saltar esa parte —«y aquí saltamos al shellcode»— y ahí es donde se pierde todo el mundo. Este taller la explica desde cero: qué son esos bytes, por qué no basta con copiarlos a la pila, cómo se reserva memoria ejecutable y qué falla cuando el programa muere con un `SIGSEGV` que no señala a ninguna línea de C.

## Qué vas a saber hacer

- Ensamblar un payload mínimo y extraer sus bytes.
- Explicar por qué ejecutar un buffer de pila falla en un sistema con NX.
- Reservar memoria, copiar el payload, cambiar permisos y llamarlo.
- Diagnosticar los cuatro fallos clásicos del cargador.

## El payload

`labs/payload/hello.S` escribe `hola` y vuelve. Tiene 36 bytes, no usa la libc y no contiene direcciones absolutas: todo es posición-independiente para que funcione en cualquier dirección.

```asm
_start:
    mov  $1, %rax
    mov  $1, %rdi
    lea  msg(%rip), %rsi
    mov  $5, %rdx
    syscall
    ret
msg:
    .ascii "hola\n"
```

## El cargador

`labs/payload/loader.c` hace cuatro cosas: reserva memoria con `mmap`, copia los bytes, la marca como ejecutable con `mprotect` y llama al puntero. Cuatro modos para comparar: `mmap` (RW y luego RX), `rwx` (todo a la vez), `rw` (sin ejecución) y `stack` (buffer en pila).

## Páginas

1. [El payload](01-shellcode.md): qué es, cómo se compila y qué bytes genera.
2. [El cargador](02-cargador.md): `mmap`, `mprotect`, el salto y su depuración.
3. [Errores clásicos](03-errores.md): los cuatro fallos que explican el 90 % de los `SIGSEGV`.

## Por qué importa

Entender el cargador es lo que separa «he copiado un exploit» de «sé qué hace». También es la base para leer malware: un *stager* hace exactamente esto, con más pasos. Y es la razón por la que existen W^X, DEP y las políticas de memoria ejecutable: si el cargador funciona con `mmap` + `mprotect`, el sistema no puede distinguir un payload legítimo de uno malicioso sin mirar el contenido.

## Legalidad

El payload del taller es benigno: escribe dos palabras y vuelve. No abre una shell, no conecta a ninguna parte y no toca nada fuera del proceso. Todo se ejecuta contra binarios propios, en la VM del curso.

## Para profundizar

- `man 2 mmap`, `man 2 mprotect`, `man 2 memcpy`.
- System V ABI, §3.2, para el estado de los registros al llamar.
- Taller T0, donde el control de flujo se desvía sin cargador.
