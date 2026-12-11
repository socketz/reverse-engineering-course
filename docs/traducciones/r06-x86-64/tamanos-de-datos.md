# R06 · Tamaños de almacenamiento y su equivalente en C

> **Adaptación al castellano.** Original: «x86-64 Assembly Language Programming with Ubuntu», de **Ed Jorgensen**, sección **2.2 Data Storage Sizes**. Obra completa en [LibreTexts Commons](https://commons.libretexts.org/book/eng-19854), publicada bajo licencia **CC BY-NC-SA 4.0** (https://creativecommons.org/licenses/by-nc-sa/4.0/).
> Traducción y adaptación: curso de Reverse Engineering, 2026. Cambios: traducción al castellano, tablas en Markdown y notas del curso al final, marcadas aparte.
> Esta adaptación se distribuye bajo **CC BY-NC-SA 4.0**, con atribución al autor.

## Tamaños de datos

La arquitectura x86-64 admite un conjunto específico de tamaños de almacenamiento, todos ellos potencias de dos:

| Tamaño | Bits | Bytes |
|---|---|---|
| Byte | 8 | 1 |
| Word (palabra) | 16 | 2 |
| Double-word (doble palabra) | 32 | 4 |
| Quadword (cuádruple palabra) | 64 | 8 |
| Double quadword | 128 | 16 |

Las listas o arrays (conjuntos de memoria) se pueden reservar con cualquiera de estos tipos.

## Correspondencia con C/C++

Estos tamaños tienen relación directa con las declaraciones de variables de los lenguajes de alto nivel:

| Declaración C/C++ | Tamaño | Bits | Bytes |
|---|---|---|---|
| `char` | byte | 8 | 1 |
| `short` | word | 16 | 2 |
| `int` | double-word | 32 | 4 |
| `unsigned int` | double-word | 32 | 4 |
| `long` | quadword | 64 | 8 |
| `long long` | quadword | 64 | 8 |
| `char *` | quadword | 64 | 8 |
| `int *` | quadword | 64 | 8 |
| `float` | double-word | 32 | 4 |
| `double` | quadword | 64 | 8 |

El asterisco indica una **variable de dirección**: `int *` significa «la dirección de un entero».

> El autor advierte que `long` depende del compilador; el valor de la tabla corresponde a `gcc` y `g++`. Otros lenguajes de alto nivel suelen tener correspondencias parecidas.

---

## Notas del curso (no forman parte del original)

- **Por qué importa en reversing**: cuando Ghidra marca `undefined4` o `undefined8`, está diciendo «no sé el tipo, pero ocupa 4 u 8 bytes». Esta tabla es la que permite traducir eso a `int` o a puntero con fundamento.
- **`long` en Windows**: con MSVC, `long` es de 32 bits aunque el sistema sea de 64. Si analizas un binario de Windows y ves `long`, no asumas 8 bytes.
- **Alineación**: el tamaño de la tabla no incluye el relleno de las estructuras; un `struct { char; int; }` ocupa 8 bytes, no 5. Eso se trabaja en el módulo 01.
- **Dónde se usa**: módulo 01 (mapa de memoria y tipos) y módulo 05 (STL y estructuras).
