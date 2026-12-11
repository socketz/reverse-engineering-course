# R06 · La CPU y los registros de propósito general

> **Adaptación al castellano.** Original: «x86-64 Assembly Language Programming with Ubuntu», de **Ed Jorgensen**, sección **2.3 Central Processing Unit**. Obra completa en [LibreTexts Commons](https://commons.libretexts.org/book/eng-19854), bajo **CC BY-NC-SA 4.0**.
> Traducción y adaptación: curso de Reverse Engineering, 2026. Cambios: traducción, tablas en Markdown y notas del curso al final.
> Esta adaptación se distribuye bajo **CC BY-NC-SA 4.0**, con atribución al autor.

## La unidad central de proceso

La **CPU** (*Central Processing Unit*) es lo que coloquialmente se llama «el cerebro» del ordenador, porque es donde se hacen los cálculos. Va en un solo chip, al que a veces se llama procesador o *die*.

Dentro del chip hay varias unidades funcionales, entre ellas la **ALU** (*Arithmetic Logic Unit*), que es la parte que realiza las operaciones aritméticas y lógicas. Para alimentarla, el procesador incluye **registros** y **memoria caché** dentro del propio chip.

Conviene recordar que el diseño interno de un procesador moderno es muy complejo; esta sección ofrece una visión simplificada de alto nivel.

## Registros de propósito general (GPR)

Un registro de la CPU es un almacenamiento temporal o lugar de trabajo integrado en el propio procesador, separado de la memoria. Los cálculos se hacen normalmente usando registros.

Hay **dieciséis registros de propósito general de 64 bits**. Un mismo registro se puede acceder completo o por porciones:

| 64 bits | 32 bits bajos | 16 bits bajos | 8 bits bajos |
|---|---|---|---|
| `rax` | `eax` | `ax` | `al` |
| `rbx` | `ebx` | `bx` | `bl` |
| `rcx` | `ecx` | `cx` | `cl` |
| `rdx` | `edx` | `dx` | `dl` |
| `rsi` | `esi` | `si` | `sil` |
| `rdi` | `edi` | `di` | `dil` |
| `rbp` | `ebp` | `bp` | `bpl` |
| `rsp` | `esp` | `sp` | `spl` |
| `r8` | `r8d` | `r8w` | `r8b` |
| `r9` | `r9d` | `r9w` | `r9b` |
| `r10` | `r10d` | `r10w` | `r10b` |
| `r11` | `r11d` | `r11w` | `r11b` |
| `r12` | `r12d` | `r12w` | `r12b` |
| `r13` | `r13d` | `r13w` | `r13b` |
| `r14` | `r14d` | `r14w` | `r14b` |
| `r15` | `r15d` | `r15w` | `r15b` |

Además, algunos de estos registros tienen usos dedicados que se describen en secciones posteriores del libro.

## Registros XMM

Los registros **XMM** son de 128 bits y se usan para procesamiento vectorial (gráficos, procesamiento digital de señales) y para las extensiones **SSE**. Algunos procesadores x86-64 más recientes admiten XMM de 256 bits; para los programas del libro no es un problema.

## Memoria caché

La caché es un subconjunto pequeño de la memoria principal (RAM) situado en el chip. Cuando se accede a una posición de memoria, se copia el valor a la caché; los accesos siguientes a esa posición, si ocurren en rápida sucesión, se sirven desde ahí.

- **Acierto de caché** (*cache hit*): el dato estaba en caché.
- **Fallo de caché** (*cache miss*): hay que ir a memoria principal.

Los diseños actuales suelen tener **L1 por núcleo**, **L2 compartida** y, en muchos casos, **L3** adicional. Todas las lecturas pasan por cada nivel, así que puede haber varias copias del mismo valor (registro, L1, L2 y memoria). Eso lo gestiona la CPU; el programador no lo cambia.

---

## Notas del curso (no forman parte del original)

- **Cómo leerlo en un listado**: si ves `mov eax, 5`, se está escribiendo la mitad baja de `rax` y **el resto se pone a cero**. Eso no lo dice la tabla; lo explica el módulo 02.
- **Registros con dueño**: `rsp` es el puntero de pila, `rbp` el puntero de marco y `rax` el valor de retorno. La tabla del libro los presenta como GPR y avisa de que tienen usos dedicados; en la práctica, el compilador los usa así.
- **Caché y reversing**: los *cache timing* son la base de muchos canales laterales (módulo 11.3). Entender que hay copias en varios niveles explica por qué medir tiempos revela accesos.
- **Dónde se usa**: módulo 02 (registros y ABIs) y módulo 03 (comparación con AArch64).
